import Foundation

public enum NeuralError: Error, LocalizedError {
    case modelUnavailable(String), invalidModel(String), storage(String), invalidImport(String)
    public var errorDescription: String? {
        switch self {
        case .modelUnavailable(let s): return "Model unavailable: \(s)"
        case .invalidModel(let s): return "Invalid model: \(s)"
        case .storage(let s): return "Storage: \(s)"
        case .invalidImport(let s): return "Invalid knowledge import: \(s)"
        }
    }
}
public struct CommandRecord: Identifiable, Codable, Sendable, Equatable {
    public var id = UUID()
    public var sequence: Int?
    public var command: String
    public var directory: String
    public var shell: String
    public var started: Date
    public var duration: Double
    public var exitCode: Int
    public var output: String
    public var category = "unknown"
    public var errorCategory = "unknown"
    public var embedding: [Float] = []
    public var embeddingVersion: String?
    public var isRemote: Bool { command.range(of: #"(^|[;&|]\s*)\s*(ssh|mosh)\s"#, options: .regularExpression) != nil }
    public init(command: String, directory: String, shell: String = "zsh", started: Date = Date(), duration: Double = 0, exitCode: Int = 0, output: String = "") {
        self.command = command; self.directory = directory; self.shell = shell
        self.started = started; self.duration = duration; self.exitCode = exitCode; self.output = output
    }
}
public struct Classification: Codable, Sendable {
    public var label: String
    public var confidence: Double
    public var backend: String
    public init(label: String = "unknown", confidence: Double = 0, backend: String = "Unavailable") {
        self.label = label; self.confidence = confidence; self.backend = backend
    }
}
public struct ProjectContext: Sendable {
    public var directory: String
    public var technologies: [String] = []
    public var packageManager: String?
    public var gitBranch: String?
    public var remote = false
    public init(directory: String, remote: Bool = false) { self.directory = directory; self.remote = remote }
}
public enum RiskLevel: String, Codable, Sendable, CaseIterable {
    case informational, readOnly = "read-only", modification, destructive, elevated, unknown
    public var needsWarning: Bool { self != .readOnly && self != .informational }
}
public struct RiskAssessment: Sendable {
    public var level: RiskLevel
    public var reasons: [String]
}
public struct SuggestedCommand: Identifiable, Sendable {
    public var id: String { command }
    public var command: String
    public var explanation: String
    public var risk: RiskAssessment
    public init(_ command: String, _ explanation: String) {
        self.command = command; self.explanation = explanation; risk = SecurityEngine.assess(command)
    }
}
public struct KnowledgeEntry: Codable, Identifiable, Sendable {
    public var id: String
    public var category: String
    public var technology: String
    public var patterns: [String]
    public var title: String
    public var explanation: String
    public var causes: [String]
    public var diagnostics: [String]
    public var fixes: [String]
    public var risk: RiskLevel
    public var applicability: String
    public var source: String
    public var version: Int
}
public struct AnalysisResult: Sendable {
    public var record: CommandRecord
    public var classification: Classification
    public var context: ProjectContext
    public var entries: [KnowledgeEntry]
    public var commands: [SuggestedCommand]
    public var latencyMS: Double
    public init(record: CommandRecord, classification: Classification, context: ProjectContext, entries: [KnowledgeEntry], commands: [SuggestedCommand], latencyMS: Double) {
        self.record=record; self.classification=classification; self.context=context; self.entries=entries; self.commands=commands; self.latencyMS=latencyMS
    }
}
public enum Resources {
    public static var root: URL { directory(in: Bundle.module.resourceURL!) }
    // Native SwiftPM treats the copied Resources folder as the bundle resource URL;
    // the Swift Build backend preserves it below Contents/Resources instead.
    static func directory(in resourceURL: URL) -> URL {
        let nested = resourceURL.appendingPathComponent("Resources")
        if FileManager.default.fileExists(atPath: nested.appendingPathComponent("knowledge.json").path) {
            return nested
        }
        return resourceURL
    }
    public static func file(_ name: String) -> URL { root.appendingPathComponent(name) }
}
