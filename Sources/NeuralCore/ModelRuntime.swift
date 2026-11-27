import Foundation
import CoreML
import Accelerate
import os

public enum ComputeMode: String, CaseIterable, Codable, Sendable {
    case cpuOnly, cpuAndGPU, cpuAndNeuralEngine, all
    public var units: MLComputeUnits {
        switch self { case .cpuOnly: return .cpuOnly; case .cpuAndGPU: return .cpuAndGPU; case .cpuAndNeuralEngine: return .cpuAndNeuralEngine; case .all: return .all }
    }
}
public enum ModelKind: String, CaseIterable, Sendable { case command, error, intent, risk, embedding }
public struct ModelMetric: Sendable {
    public var name: String
    public var size: Int
    public var loadMS: Double = 0
    public var latencies: [Double] = []
    public var failures = 0
    public var effectiveCompute: String = "Not loaded"
    public var devicePlan: String = "Unavailable"
    public var calls = 0
    public var firstInferenceMS: Double?
    public var confidenceBins: [Int] = [0,0,0,0,0]
    public var average: Double { latencies.isEmpty ? 0 : latencies.reduce(0,+)/Double(latencies.count) }
    public func percentile(_ q: Double) -> Double { guard !latencies.isEmpty else { return 0 }; return latencies.sorted()[min(latencies.count-1,Int(ceil(q*Double(latencies.count)))-1)] }
}
private struct ModelMetadata: Decodable {
    struct Info: Decodable { var labels: [String]; var threshold: Double; var dimension: Int }
    var vocabulary: [String]; var idf: [Float]; var embeddingDimension: Int
    var models: [String: Info]; var modelVersion: String
}
public protocol AIProvider: Sendable {
    func classify(_ text: String, kind: ModelKind) async throws -> Classification
    func embedding(_ text: String) async throws -> [Float]
}

/// All synchronous Core ML work stays on this actor. One inference at a time; no background polling.
public actor CoreMLProvider: AIProvider {
    private let modelDirectory: URL
    private var metadata: ModelMetadata?
    private var vocabulary: [String:Int] = [:]
    private var cache: [ModelKind: MLModel] = [:]
    private var metrics: [ModelKind: ModelMetric] = [:]
    private var disabled: Set<ModelKind> = []
    private var mode: ComputeMode
    private let signposter = OSSignposter(subsystem: "local.NeuralTerminal", category: "Inference")
    public init(directory: URL = Resources.file("Models"), mode: ComputeMode = .cpuOnly) { modelDirectory = directory; self.mode = mode }
    public func configure(_ mode: ComputeMode) { self.mode = mode; cache.removeAll() }
    public func setEnabled(_ enabled: Bool, kind: ModelKind) { if enabled { disabled.remove(kind) } else { disabled.insert(kind); cache[kind] = nil } }
    private static func deviceName(_ device: MLComputeDevice) -> String {
        switch device { case .cpu: return "CPU"; case .gpu: return "GPU"; case .neuralEngine: return "ANE"; @unknown default: return "Unknown" }
    }
    public func unload() { cache.removeAll() }
    public func inspectComputePlans() async {
        let selectedMode = mode
        for kind in ModelKind.allCases where cache[kind] != nil {
            do {
                let compiled = try await MLModel.compileModel(at:modelDirectory.appendingPathComponent(kind.rawValue+".mlmodel"))
                defer { try? FileManager.default.removeItem(at:compiled) }
                let config=MLModelConfiguration(); config.computeUnits=selectedMode.units
                let plan=try await MLComputePlan.load(contentsOf:compiled,configuration:config)
                var descriptions: [String] = []
                if case .neuralNetwork(let network)=plan.modelStructure {
                    for layer in network.layers {
                        if let usage=plan.deviceUsage(for:layer) {
                            descriptions.append("\(layer.name): preferred \(Self.deviceName(usage.preferred)), supported \(usage.supported.map { Self.deviceName($0) }.joined(separator:", "))")
                        }
                    }
                }
                if mode==selectedMode { metrics[kind]?.devicePlan=descriptions.isEmpty ? "Unavailable: Core ML returned no per-layer device usage" : descriptions.joined(separator:"; ") }
            } catch { if mode==selectedMode { metrics[kind]?.devicePlan="Unavailable: MLComputePlan could not inspect this model" } }
        }
    }

    public func snapshot() -> [ModelMetric] { ModelKind.allCases.map { metrics[$0] ?? ModelMetric(name: $0.rawValue, size: modelSize($0)) } }
    public func version() throws -> String { try loadMetadata(); return metadata!.modelVersion }
    private func modelSize(_ kind: ModelKind) -> Int { (try? modelDirectory.appendingPathComponent(kind.rawValue+".mlmodel").resourceValues(forKeys: [.fileSizeKey]).fileSize) ?? 0 }
    private func loadMetadata() throws {
        guard metadata == nil else { return }
        let value = try JSONDecoder().decode(ModelMetadata.self, from: Data(contentsOf: modelDirectory.appendingPathComponent("metadata.json")))
        guard !value.vocabulary.isEmpty, value.vocabulary.count == value.idf.count, value.vocabulary.count < 100_000 else { throw NeuralError.invalidModel("vocabulary shape") }
        metadata = value; vocabulary = Dictionary(uniqueKeysWithValues: value.vocabulary.enumerated().map { ($0.element, $0.offset) })
    }
    private func features(_ text: String) throws -> MLMultiArray {
        try loadMetadata()
        let metadata = metadata!
        var values = [Float](repeating: 0, count: metadata.vocabulary.count)
        // Unicode letter/number tokenizer matches the training tokenizer.
        let regex = try NSRegularExpression(pattern: #"[\p{L}\p{N}_-]+"#)
        let text = SecretRedactor.redact(String(text.prefix(32_768))).lowercased()
        for match in regex.matches(in: text, range: NSRange(text.startIndex..., in: text)).prefix(4096) {
            if let range = Range(match.range, in: text), let index = vocabulary[String(text[range])] { values[index] = metadata.idf[index] }
        }
        var norm: Float = 0
        vDSP_svesq(values, 1, &norm, vDSP_Length(values.count)); norm = sqrt(norm)
        if norm > 0 { vDSP_vsdiv(values, 1, &norm, &values, 1, vDSP_Length(values.count)) }
        let array = try MLMultiArray(shape: [NSNumber(value: values.count)], dataType: .float32)
        for (i,v) in values.enumerated() { array[i] = NSNumber(value:v) }
        return array
    }
    private func model(_ kind: ModelKind) throws -> MLModel {
        guard !disabled.contains(kind) else { throw NeuralError.modelUnavailable("\(kind.rawValue) disabled") }
        if let m = cache[kind] { return m }
        let start = ContinuousClock.now
        let source = modelDirectory.appendingPathComponent(kind.rawValue+".mlmodel")
        guard FileManager.default.fileExists(atPath: source.path) else { throw NeuralError.modelUnavailable(kind.rawValue) }
        let compiled = try MLModel.compileModel(at: source)
        defer { try? FileManager.default.removeItem(at: compiled) }
        let config = MLModelConfiguration(); config.computeUnits = mode.units
        var effective = mode.rawValue
        let loaded: MLModel
        do { loaded = try MLModel(contentsOf: compiled, configuration: config) }
        catch {
            guard mode != .cpuOnly else { throw error }
            config.computeUnits = .cpuOnly; effective = "cpuOnly (fallback)"
            loaded = try MLModel(contentsOf: compiled, configuration: config)
        }
        cache[kind] = loaded
        var m = metrics[kind] ?? ModelMetric(name:kind.rawValue,size:modelSize(kind))
        m.loadMS = Self.milliseconds(start.duration(to:.now)); m.effectiveCompute = effective
        m.devicePlan = "Not inspected; open Neural Monitor to inspect MLComputePlan"
        metrics[kind] = m
        return loaded
    }
    private func predict(_ text: String, kind: ModelKind) throws -> [Float] {
        try Task.checkCancellation()
        let state = signposter.beginInterval("Core ML inference"); defer { signposter.endInterval("Core ML inference", state) }
        do {
            let input = try features(text)
            let model = try model(kind)
            let start = ContinuousClock.now
            let prediction = try model.prediction(from: MLDictionaryFeatureProvider(dictionary: ["features": input]))
            let elapsed = Self.milliseconds(start.duration(to:.now))
            guard let scores = prediction.featureValue(for: "scores")?.multiArrayValue else { throw NeuralError.invalidModel("scores missing") }
            var m = metrics[kind]!
            if m.firstInferenceMS == nil { m.firstInferenceMS = elapsed }
            m.calls += 1; m.latencies.append(elapsed)
            if m.latencies.count > 1024 { m.latencies.removeFirst(m.latencies.count-1024) }
            metrics[kind] = m
            try Task.checkCancellation()
            return (0..<scores.count).map { scores[$0].floatValue }
        } catch { metrics[kind, default: ModelMetric(name:kind.rawValue,size:modelSize(kind))].failures += 1; throw error }
    }
    public func classify(_ text: String, kind: ModelKind) async throws -> Classification {
        guard kind != .embedding else { throw NeuralError.invalidModel("embedding is not classifier") }
        let p = try predict(text,kind:kind)
        guard let best = p.enumerated().max(by: { $0.element < $1.element }), let info = metadata?.models[kind.rawValue], best.offset < info.labels.count else { throw NeuralError.invalidModel("labels mismatch") }
        let confidence = Double(best.element)
        metrics[kind]?.confidenceBins[min(4,Int(confidence*5))] += 1
        return .init(label: confidence >= info.threshold ? info.labels[best.offset] : "unknown", confidence: confidence, backend:"Core ML · \(kind.rawValue)")
    }
    public func embedding(_ text: String) async throws -> [Float] {
        var vector = try predict(text,kind:.embedding)
        var norm: Float = 0; vDSP_svesq(vector,1,&norm,vDSP_Length(vector.count)); norm = sqrt(norm)
        if norm > 1e-9 { vDSP_vsdiv(vector,1,&norm,&vector,1,vDSP_Length(vector.count)) }
        return vector
    }
    public static func cosine(_ a: [Float], _ b: [Float]) -> Float {
        guard a.count == b.count, !a.isEmpty else { return 0 }
        var value: Float = 0; vDSP_dotpr(a,1,b,1,&value,vDSP_Length(a.count)); return value
    }
    public static func milliseconds(_ d: Duration) -> Double { let c=d.components; return Double(c.seconds)*1000+Double(c.attoseconds)/1e15 }
}

public struct BenchmarkRow: Codable, Sendable {
    public var mode: String; public var model: String; public var count: Int
    public var loadMS: Double; public var coldInferenceMS: Double; public var averageMS: Double
    public var p95MS: Double; public var p99MS: Double; public var effectiveCompute: String; public var devicePlan: String
}
public enum Benchmark {
    public static func run(iterations: Int = 50) async throws -> [BenchmarkRow] {
        var rows: [BenchmarkRow] = []
        let fixtures = ["docker compose up port is already allocated 5432", "git merge conflict in main.go", "npm ERESOLVE dependency conflict", "найди процессы которые слушают порты", "permission denied opening file"]
        for mode in ComputeMode.allCases {
            let provider = CoreMLProvider(mode:mode)
            for kind in ModelKind.allCases {
                for i in 0..<(5+iterations) {
                    try Task.checkCancellation()
                    if kind == .embedding { _ = try await provider.embedding(fixtures[i%fixtures.count]) }
                    else { _ = try await provider.classify(fixtures[i%fixtures.count], kind:kind) }
                }
                await provider.inspectComputePlans()
                let m = await provider.snapshot().first { $0.name == kind.rawValue }!
                let samples = Array(m.latencies.suffix(iterations)).sorted()
                let average = samples.reduce(0, +) / Double(samples.count)
                let p95Index = min(samples.count - 1, Int(ceil(Double(samples.count) * 0.95)) - 1)
                let p99Index = min(samples.count - 1, Int(ceil(Double(samples.count) * 0.99)) - 1)
                let row = BenchmarkRow(
                    mode: mode.rawValue, model: kind.rawValue, count: samples.count,
                    loadMS: m.loadMS, coldInferenceMS: m.firstInferenceMS ?? 0,
                    averageMS: average, p95MS: samples[p95Index], p99MS: samples[p99Index],
                    effectiveCompute: m.effectiveCompute, devicePlan: m.devicePlan
                )
                rows.append(row)
            }
            await provider.unload()
        }
        return rows
    }
}
