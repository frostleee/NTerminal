import Foundation

public actor KnowledgeBase {
    private var entries: [KnowledgeEntry] = []
    private var vectors: [String:[Float]] = [:]
    public init() {}
    public func load() throws {
        guard entries.isEmpty else { return }
        entries = try JSONDecoder().decode([KnowledgeEntry].self,from:Data(contentsOf:Resources.file("knowledge.json")))
    }
    public func all() throws -> [KnowledgeEntry] { try load(); return entries }
    public func importEntries(_ data: Data) throws {
        guard data.count <= 2_000_000 else { throw NeuralError.invalidImport("Maximum size is 2 MB") }
        let imported = try JSONDecoder().decode([KnowledgeEntry].self,from:data)
        guard !imported.isEmpty, imported.count<=500, Set(imported.map(\.id)).count==imported.count else { throw NeuralError.invalidImport("Duplicate IDs or too many entries") }
        for e in imported {
            guard e.id.count<=128, e.title.count<=256, e.explanation.count<=8192, e.patterns.count<=20, e.patterns.allSatisfy({ !$0.isEmpty && $0.count<=256 }), e.diagnostics.count<=10, e.diagnostics.allSatisfy({ SecurityEngine.safeInsertion($0) != nil }), e.source.hasPrefix("https://") else { throw NeuralError.invalidImport("Invalid fields or unsafe control characters") }
        }
        try load()
        for e in imported { entries.removeAll { $0.id == e.id }; entries.append(e); vectors[e.id]=nil }
    }
    public func retrieve(_ record: CommandRecord, category: String, context: ProjectContext, provider: CoreMLProvider?) async throws -> [KnowledgeEntry] {
        try load()
        let query = record.command+" "+record.output
        let lower=query.lowercased()
        let vector = try? await provider?.embedding(query)
        var ranked: [(Double,KnowledgeEntry)] = []
        let commandTech = CommandTechnology.primary(record.command)
        let sqlException = commandTech == "php" && record.output.contains("SQLSTATE[")
        for e in entries {
            guard e.technology=="system" || e.technology==commandTech || (sqlException && e.technology=="sql") else { continue }
            try Task.checkCancellation()
            let matches = e.patterns.filter { lower.contains($0.lowercased()) }.count
            let allocatedPort = e.technology == "system" && e.category == "port-in-use" && lower.contains("port is already allocated")
            // Retrieve only evidence-backed entries. Similarity alone never implies an error diagnosis.
            guard matches>0 || allocatedPort else { continue }
            var score = Double(matches)*3 + (e.category==category && category != "unknown" ? 2 : 0)
            if e.technology==commandTech { score+=3 }
            if context.technologies.contains(e.technology) { score+=0.5 }
            if let vector, let provider {
                if vectors[e.id]==nil { vectors[e.id] = try? await provider.embedding(e.title+" "+e.explanation+" "+e.patterns.joined(separator:" ")) }
                if let embedding=vectors[e.id] { score += Double(CoreMLProvider.cosine(vector,embedding)) }
            }
            ranked.append((score,e))
        }
        let matches = ranked.sorted { $0.0 == $1.0 ? $0.1.id<$1.1.id : $0.0>$1.0 }.map(\.1)
        if let specific = GoCompilerDiagnostic.refine(record, entries: entries) {
            return [specific] + matches.filter { $0.id != specific.id }.prefix(2)
        }
        if let specific = LanguageDiagnostic.refine(record, entries: entries) {
            return [specific] + matches.filter { $0.id != specific.id }.prefix(2)
        }
        return Array(matches.prefix(3))
    }
}

public actor AnalysisEngine {
    public let provider: CoreMLProvider
    public let knowledge: KnowledgeBase
    public let context: ContextEngine
    private var busy = false
    public init(provider: CoreMLProvider = CoreMLProvider(), knowledge: KnowledgeBase = KnowledgeBase(), context: ContextEngine = ContextEngine()) { self.provider=provider; self.knowledge=knowledge; self.context=context }
    /// Drop excess analysis, never queue terminal output indefinitely. The terminal itself keeps running.
    public func analyze(_ input: CommandRecord, enabled: Bool = true) async throws -> AnalysisResult? {
        guard !busy else { return nil }; busy=true; defer { busy=false }
        try Task.checkCancellation()
        let start = ContinuousClock.now
        var record = SecretRedactor.record(input)
        let c = await context.context(directory:record.directory,remote:record.isRemote)
        let commandClass = enabled ? try? await provider.classify(record.command,kind:.command) : nil
        record.category=commandClass?.label ?? "unknown"
        let classification = enabled && record.exitCode != 0 ? (try? await provider.classify(record.output,kind:.error)) ?? Classification() : Classification(backend:enabled ? "No error" : "AI disabled")
        record.errorCategory=classification.label
        if enabled {
            record.embedding = (try? await provider.embedding(record.command)) ?? []
            if !record.embedding.isEmpty { record.embeddingVersion = try? await provider.version() }
        }
        let entries = record.exitCode != 0 && enabled ? try await knowledge.retrieve(record,category:classification.label,context:c,provider:provider) : []
        var commands: [SuggestedCommand] = []
        if !c.remote {
            for e in entries.prefix(1) {
                for raw in e.diagnostics {
                    let command=raw.replacingOccurrences(of:"{pm}",with:c.packageManager ?? "npm")
                    if !commands.contains(where: { $0.command==command }) { commands.append(.init(command,e.title)) }
                }
            }
            if entries.contains(where: { $0.category=="port-in-use" }), let port=Self.port(record.output) {
                commands.insert(.init("lsof -nP -iTCP:\(port) -sTCP:LISTEN","Identify the local listener without stopping it."),at:0)
            }
        }
        try Task.checkCancellation()
        return .init(record:record,classification:classification,context:c,entries:entries,commands:Array(commands.prefix(5)),latencyMS:CoreMLProvider.milliseconds(start.duration(to:.now)))
    }
    public static func port(_ output: String) -> Int? {
        let patterns=[#"(?:0\.0\.0\.0|127\.0\.0\.1|localhost|\[::\]):([0-9]{1,5})\b"#,#"(?i)\bport[ :=]+([0-9]{1,5})\b"#,#"(?i)listen tcp :([0-9]{1,5})\b"#]
        for pattern in patterns {
            if let regex=try? NSRegularExpression(pattern:pattern), let m=regex.firstMatch(in:output,range:NSRange(output.startIndex...,in:output)), let range=Range(m.range(at:1),in:output), let port=Int(output[range]), (1...65535).contains(port) { return port }
        }
        return nil
    }
}

public struct TemplateProvider: AIProvider {
    public init() {}
    public func classify(_ text: String, kind: ModelKind) async throws -> Classification { Classification(backend:"Templates · no ML inference") }
    public func embedding(_ text: String) async throws -> [Float] { throw NeuralError.modelUnavailable("Templates have no embeddings") }
    public func commands(intent: String, query: String, context: ProjectContext) -> [SuggestedCommand] {
        guard !context.remote else { return [] }
        switch intent {
        case "ports":
            let port=AnalysisEngine.port(query)
            return [.init(port.map { "lsof -nP -iTCP:\($0) -sTCP:LISTEN" } ?? "lsof -nP -iTCP -sTCP:LISTEN","Identify listening processes. No process is stopped.")]
        case "large-files": return [.init("du -hd 1 .","Show directory sizes; this may take time in a large project."),.init("df -h","Inspect free filesystem capacity.")]
        case "git": return [.init("git status --short","Show changed files."),.init("git diff --stat","Summarize unstaged changes.")]
        case "docker": return [.init("docker ps -a","Show running and stopped containers.")]
        case "kubernetes": return [.init("kubectl get events --sort-by=.lastTimestamp","Inspect events in the active context and namespace.")]
        case "find-file": return [.init("find . -type f -maxdepth 3","List filenames up to three levels deep; inspect before using in a large tree.")]
        case "system": return [.init("vm_stat","Inspect virtual-memory counters."),.init("df -h","Inspect filesystem capacity.")]
        case "run-app":
            if let pm=context.packageManager { return [.init("\(pm) run","List the project's available scripts before choosing one.")] }
            return [.init("ls -la","Inspect project files to find the documented entry point.")]
        case "install": return [.init("ls -la","Inspect the dependency manifest before selecting a package or install command.")]
        case "fix-error": return [.init("lsof -nP -iTCP -sTCP:LISTEN","Check for missing listeners and port collisions; also inspect the latest error in the assistant.")]
        default: return []
        }
    }
}
public enum SemanticHistory {
    public static func search(query: String, records: [CommandRecord], provider: CoreMLProvider) async throws -> [CommandRecord] {
        let vector=try await provider.embedding(SecretRedactor.redact(query))
        let version = try await provider.version()
        guard vector.contains(where: { abs($0)>1e-6 }) else { return [] }
        var scored: [(Float,CommandRecord)] = []
        for var r in records.prefix(10000) {
            try Task.checkCancellation()
            if r.embeddingVersion != version || r.embedding.count != vector.count || r.embedding.isEmpty {
                r.embedding=try await provider.embedding(r.command)
                r.embeddingVersion=version
            }
            let score=CoreMLProvider.cosine(vector,r.embedding)
            if score>0.1 { scored.append((score,r)) }
        }
        return scored.sorted { $0.0>$1.0 }.prefix(100).map(\.1)
    }
}
