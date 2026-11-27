import Foundation

/// Enriches known cases using compiler output only; never reads or edits source files.
enum GoCompilerDiagnostic {
    static func refine(_ record: CommandRecord, entries: [KnowledgeEntry]) -> KnowledgeEntry? {
        guard record.exitCode != 0, !record.isRemote,
              let executable = SecurityEngine.tokens(record.command)?.first,
              URL(fileURLWithPath: executable).lastPathComponent == "go" else { return nil }

        // Use the first source diagnostic, rather than guessing from later cascading errors.
        for line in record.output.prefix(LifecycleParser.outputLimit).components(separatedBy: .newlines) {
            guard let source = captures(#"^(.+\.go):([0-9]+):(?:([0-9]+):)?\s+(.+)$"#, line) else { continue }
            let message = source[3]
            guard message.count <= 1024 else { return nil }
            let location = source[0] + ":" + source[1] + (source[2].isEmpty ? "" : ":" + source[2])
            let id: String
            let explanation: String
            let fix: String
            if let mismatch = captures(#"^cannot use (.+) \((.+)\) as (.+) value in (.+)$"#, message) {
                let value = mismatch[0], actual = typeName(mismatch[1]), expected = mismatch[2]
                let context = mismatch[3]
                id = "go-003"
                explanation = "Cannot use \(value): expected \(expected), got \(actual)."
                if context == "variable declaration" || context == "assignment" {
                    fix = "Use a value of type \(expected), or change the variable's declared type to \(actual) if that matches the intended value."
                } else if context.hasPrefix("argument to ") {
                    fix = "Pass a value of type \(expected) as this \(context); check the function's parameter types."
                } else {
                    fix = "Provide a value of type \(expected) in this \(context); check the declared types before adding a conversion."
                }
            } else if let undefined = captures(#"^undefined: ([\p{L}_][\p{L}\p{N}_]*(?:\.[\p{L}_][\p{L}\p{N}_]*)*)$"#, message) {
                id = "go-003"
                explanation = "The name `\(undefined[0])` is not defined in this scope."
                fix = "Check the spelling and scope of `\(undefined[0])`; declare it or use the correct existing name. If it is a package member, check the import and exported name."
            } else if let unused = captures(#"^declared and not used: (.+)$"#, message) {
                id = entries.first(where: { $0.technology == "go" && $0.category == "unused-code" })?.id ?? "go-003"
                explanation = "Variable `\(unused[0])` is declared but never used."
                fix = "Use `\(unused[0])`, or remove its declaration if it is unnecessary."
            } else if let unused = captures(#"^(.+) declared and not used$"#, message) {
                id = entries.first(where: { $0.technology == "go" && $0.category == "unused-code" })?.id ?? "go-003"
                explanation = "Variable `\(unused[0])` is declared but never used."
                fix = "Use `\(unused[0])`, or remove its declaration if it is unnecessary."
            } else if let unused = captures(#"^(.+) imported and not used$"#, message) {
                id = entries.first(where: { $0.technology == "go" && $0.category == "unused-code" })?.id ?? "go-003"
                explanation = "The import \(unused[0]) is not used in this file."
                fix = "Use the imported package, or remove this import if it is unnecessary."
            } else if message.hasPrefix("syntax error:") {
                id = "go-004"
                explanation = "Go syntax error: " + message.dropFirst("syntax error:".count).trimmingCharacters(in: .whitespaces)
                fix = "Correct the syntax at the reported location before rebuilding; check the indicated token and the preceding expression or declaration."
            } else {
                return nil
            }
            guard var entry = entries.first(where: { $0.id == id && $0.technology == "go" }) else { return nil }
            entry.explanation = explanation + " Location: " + location + "."
            entry.fixes = [fix]
            // Toolchain version does not diagnose a concrete source-level compiler error.
            entry.diagnostics = []
            return entry
        }
        return nil
    }

    private static func captures(_ pattern: String, _ text: String) -> [String]? {
        guard let regex = try? NSRegularExpression(pattern: pattern),
              let match = regex.firstMatch(in: text, range: NSRange(text.startIndex..., in: text)) else { return nil }
        return (1..<match.numberOfRanges).map { index in
            Range(match.range(at: index), in: text).map { String(text[$0]) } ?? ""
        }
    }

    private static func typeName(_ text: String) -> String {
        let defaults = ["untyped string constant": "string", "untyped bool constant": "bool",
                        "untyped int constant": "int", "untyped rune constant": "rune",
                        "untyped float constant": "float64", "untyped complex constant": "complex128"]
        if let type = defaults[text] { return type }
        for prefix in ["variable of type ", "value of type ", "type "] where text.hasPrefix(prefix) {
            return String(text.dropFirst(prefix.count))
        }
        if let constant = captures(#"^constant .+ of type (.+)$"#, text) { return constant[0] }
        return text
    }
}
