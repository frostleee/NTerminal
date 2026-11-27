import Foundation
import NeuralCore

public actor InlineAssistant {
    public let provider: CoreMLProvider
    private let engine: AnalysisEngine
    private let store: LocalStore?
    private let token: String
    private let enabled: Bool
    private let privateSession: Bool
    private let excludedDirectories: [String]
    private let environment: [String:String]
    private var pending:[Int:CommandRecord]=[:]
    private var last:AnalysisResult?
    private var lastSequence:Int?
    private var completing=false
    public init(token: String, provider: CoreMLProvider = CoreMLProvider(), store: LocalStore? = nil, enabled: Bool = true, privateSession: Bool = false, excludedDirectories: [String] = [], environment: [String:String] = ProcessInfo.processInfo.environment) {
        self.token=token; self.provider=provider; self.store=store; self.enabled=enabled; self.privateSession=privateSession
        self.excludedDirectories=excludedDirectories; self.environment=environment
        engine=AnalysisEngine(provider:provider,context:ContextEngine())
    }
    public func submit(_ raw: CommandRecord) async {
        let record=SecretRedactor.record(raw)
        if enabled && record.exitCode != 0, let sequence=record.sequence {
            if pending.count>=16, let oldest=pending.keys.min() { pending[oldest]=nil }
            pending[sequence]=record
        } else {
            // Successes are silent; preserve bounded, redacted history without unnecessary error inference.
            try? await store?.save(record,privateSession:privateSession,excludedDirectories:excludedDirectories)
        }
    }
    private func save(_ record: CommandRecord) async {
        try? await store?.save(record,privateSession:privateSession,excludedDirectories:excludedDirectories)
    }
    public func respond(_ request: SessionRequest) async -> SessionReply {
        guard request.token==token else { return SessionReply(error:"Invalid session token.") }
        let renderer=CardRenderer(columns:request.columns,color:request.color,environment:environment,isTTY:true)
        do {
            switch request.action {
            case "complete":
                guard let sequence=request.sequence else { return SessionReply() }
                guard enabled else {
                    if let record=pending.removeValue(forKey:sequence) { await save(record) }
                    return SessionReply()
                }
                if lastSequence==sequence, let last { return SessionReply(text:renderer.render(last)) }
                // The socket connection may arrive before the PTY's final output batch.
                for _ in 0..<100 {
                    if pending[sequence] != nil { break }
                    try await Task.sleep(for:.milliseconds(10))
                }
                guard let record=pending.removeValue(forKey:sequence), !completing else { return SessionReply() }
                completing=true; defer { completing=false }
                guard let result=try await engine.analyze(record) else { await save(record); return SessionReply() }
                try Task.checkCancellation()
                last=result; lastSequence=sequence; await save(result.record)
                return SessionReply(text:renderer.render(result))
            case "last": return SessionReply(text:last.map(renderer.render) ?? "No errors have been analyzed in this session.\n")
            case "copy", "explain":
                let index=(request.index ?? 1)-1
                guard let last, last.commands.indices.contains(index), index<3 else { return SessionReply(error:"No recommendation exists at this index.") }
                let command=last.commands[index]
                guard SecurityEngine.safeInsertion(command.command) != nil else { return SessionReply(error:"The command contains terminal control characters.") }
                if request.action=="copy" { return SessionReply(clipboard:command.command) }
                return SessionReply(text:TerminalText.safe(command.command)+"\n"+TerminalText.safe(command.explanation)+"\nRisk: "+command.risk.level.rawValue+"\n"+command.risk.reasons.map(TerminalText.safe).joined(separator:"\n")+"\n")
            case "ask":
                guard enabled else { return SessionReply(error:"AI is disabled (--no-ai).") }
                let query=SecretRedactor.redact(String((request.query ?? "").prefix(4096)))
                let classification=try await provider.classify(query,kind:.intent)
                let context=await engine.context.context(directory:request.directory ?? FileManager.default.currentDirectoryPath)
                let commands=TemplateProvider().commands(intent:classification.label,query:query,context:context)
                let result=AnalysisResult(record:CommandRecord(command:query,directory:context.directory),classification:classification,context:context,entries:[],commands:commands,latencyMS:0)
                last=result; lastSequence=nil
                return SessionReply(text:renderer.render(result))
            case "monitor":
                await provider.inspectComputePlans()
                let metrics=await provider.snapshot()
                let lines=metrics.map { m in
                    "\(m.name): \(m.effectiveCompute) · \(m.calls) calls · mean \(String(format:"%.3f",m.average)) ms · p95 \(String(format:"%.3f",m.percentile(0.95))) ms\n  \(m.devicePlan)"
                }
                return SessionReply(text:lines.joined(separator:"\n")+"\nANE utilization: Unavailable\n")
            default: return SessionReply(error:"Unknown assistant action.")
            }
        } catch is CancellationError { return SessionReply() }
        catch { return SessionReply(error:"Local analysis is unavailable. The terminal session will continue.") }
    }
}
