import Foundation

enum CommandTechnology {
    static func primary(_ command: String) -> String {
        let executable = SecurityEngine.tokens(command)?.first.map { URL(fileURLWithPath:$0).lastPathComponent } ?? ""
        let aliases = ["npm":"node","pnpm":"node","yarn":"node","bun":"node","node":"node","npx":"node",
                       "python":"python","python3":"python","pip":"python","pip3":"python","cargo":"rust","rustc":"rust",
                       "kubectl":"kubernetes","helm":"kubernetes","composer":"php","php":"php","git":"git","docker":"docker","go":"go",
                       "psql":"sql","mysql":"sql","mariadb":"sql","sqlite3":"sql","sqlcmd":"sql",
                       "bash":"bash","sh":"sh","dash":"sh"]
        return aliases[executable] ?? "system"
    }
}

/// Exact diagnostic facts supplement the learned classifier; output is never executed.
enum LanguageDiagnostic {
    static func refine(_ record: CommandRecord, entries: [KnowledgeEntry]) -> KnowledgeEntry? {
        guard record.exitCode != 0, !record.isRemote else { return nil }
        let tech = CommandTechnology.primary(record.command)
        let output = String(record.output.prefix(LifecycleParser.outputLimit))
        func entry(_ title: String, detail: String? = nil) -> KnowledgeEntry? {
            guard var result = entries.first(where: { $0.title == title }) else { return nil }
            if let detail { result.explanation = detail }
            return result
        }
        if tech == "sql" || (tech == "php" && output.contains("SQLSTATE[")) {
            let code = captures(#"SQLSTATE\[([0-9A-Z]{5})\]|\bERROR:\s+([0-9A-Z]{5}):"#, output)?.first(where: { !$0.isEmpty })
            let titles = ["23505":"SQL unique constraint violation","23503":"SQL foreign key violation",
                          "23502":"SQL NOT NULL violation","23514":"SQL CHECK constraint violation",
                          "23P01":"SQL exclusion constraint violation","40P01":"SQL deadlock",
                          "40001":"SQL serialization failure","25P02":"SQL aborted transaction",
                          "42601":"SQL syntax error","42P01":"SQL table or relation missing","42703":"SQL column missing"]
            if let code, let title = titles[code], var result = entry(title) {
                result.explanation = "SQLSTATE \(code): " + result.explanation
                return result
            }
            if let missing = captures(#"relation "([^"]+)" does not exist|no such table: ([^\s]+)"#, output),
               let name = missing.first(where: { !$0.isEmpty }) {
                return entry("SQL table or relation missing", detail:"The table or relation `\(name)` does not exist in the selected database/schema.")
            }
            if let constraint = captures(#"violates unique constraint "([^"]+)"|UNIQUE constraint failed: ([^\r\n]+)"#, output),
               let name = constraint.first(where: { !$0.isEmpty }) {
                return entry("SQL unique constraint violation", detail:"The value conflicts with the unique key `\(name)`. Check the existing key and the intended insert/update behavior.")
            }
        }
        if tech == "php" {
            if let type = captures(#"([\w\\:]+)\(\): Argument #(\d+) \((\$\w+)\) must be of type ([^,\r\n]+), ([\w\\]+) given"#, output) {
                return entry("PHP type mismatch", detail:"\(type[0])() argument #\(type[1]) (\(type[2])): expected \(type[3]), got \(type[4]).")
            }
            if let undefined = captures(#"Call to undefined function ([\w\\]+)\(\)"#, output) {
                return entry("PHP undefined function", detail:"The function `\(undefined[0])()` is not defined in the active namespace/runtime.")
            }
            if let variable = captures(#"Undefined variable \$(\w+)"#, output) {
                return entry("PHP undefined variable or key", detail:"The variable $\(variable[0]) is not initialized in this scope.")
            }
            if let syntax = captures(#"(?:(?:PHP )?Parse error:|ParseError:)\s*([^\r\n]+)"#, output), var result = entry("PHP syntax failure") {
                result.explanation = "PHP parser: " + syntax[0]
                result.diagnostics = []
                return result
            }
        }
        if tech == "bash" || tech == "sh" {
            let prefix = tech == "bash" ? "Bash" : "POSIX sh"
            if tech == "sh", captures(#"(?:\[\[|source|declare|typeset|shopt): (?:command )?not found|Bad substitution|Illegal option -o pipefail"#, output) != nil {
                return entry("Bash-specific syntax under sh")
            }
            if let variable = captures(#"([^\r\n]+?):\s*(?:line\s+)?(\d+):\s*([A-Za-z_][A-Za-z0-9_]*):\s*(?:unbound variable|parameter null or not set|parameter not set)"#, output) {
                return entry(prefix + " required variable unset", detail:"The required variable `\(variable[2])` is unset or empty at \(variable[0]):\(variable[1]). Initialize it or provide a deliberate default when absence is valid.")
            }
            if let syntax = captures(#"([^\r\n]+?):\s*(?:line\s+)?(\d+):\s*((?:[Ss]yntax error|unexpected EOF)[^\r\n]*)"#, output), var result = entry(prefix + " syntax error") {
                result.explanation = "\(syntax[0]):\(syntax[1]): \(syntax[2])"
                return result
            }
        }
        return nil
    }

    private static func captures(_ pattern: String, _ text: String) -> [String]? {
        guard let regex = try? NSRegularExpression(pattern:pattern),
              let match = regex.firstMatch(in:text,range:NSRange(text.startIndex...,in:text)) else { return nil }
        return (1..<match.numberOfRanges).map { i in Range(match.range(at:i),in:text).map { String(text[$0]) } ?? "" }
    }
}
