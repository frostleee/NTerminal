import Foundation

public enum SecurityEngine {
    /// Tokenizes shell operators and quotes. Unsupported syntax stays Unknown; never a shell executor.
    public static func tokens(_ text: String) -> [String]? {
        guard text.utf8.count <= 8192 else { return nil }
        var result: [String] = [], word = "", quote: Character?, escaped = false
        func flush() { if !word.isEmpty { result.append(word); word = "" } }
        for c in text {
            if escaped { word.append(c); escaped = false; continue }
            if c == "\\" && quote != "'" { escaped = true; continue }
            if let q = quote { if c == q { quote = nil } else { word.append(c) }; continue }
            if c == "'" || c == "\"" { quote = c; continue }
            if c.isWhitespace { flush(); continue }
            if "|&;<>`(){}".contains(c) { flush(); result.append(String(c)); continue }
            word.append(c)
        }
        guard quote == nil && !escaped else { return nil }; flush(); return result
    }
    public static func assess(_ text: String) -> RiskAssessment {
        func risk(_ level: RiskLevel, _ reason: String) -> RiskAssessment { .init(level: level, reasons: [reason]) }
        guard let t = tokens(text), let first = t.first else { return risk(.unknown, "Cannot parse this shell expression.") }
        let executable = URL(fileURLWithPath: first).lastPathComponent
        let joined = t.joined(separator: " ")
        if t.contains("sudo") || executable == "su" { return risk(.elevated, "Requests elevated privileges; inspect every argument.") }
        if ["rm", "rmdir", "mkfs", "dd", "shred", "diskutil"].contains(executable) || executable.hasPrefix("mkfs.") {
            return risk(.destructive, "May permanently remove files or rewrite a disk.")
        }
        if executable == "git" && ((t.contains("push") && t.contains(where: { $0.hasPrefix("--force") || $0 == "-f" })) || (t.contains("reset") && t.contains("--hard")) || t.contains("clean")) {
            return risk(.destructive, "Can discard work or rewrite shared Git history.")
        }
        if executable == "docker" && (t.contains("prune") || t.contains("rm") || t.contains("down")) { return risk(.destructive, "May remove containers, networks, images or volumes.") }
        if executable == "kubectl" && t.contains("delete") { return risk(.destructive, "Deletes resources in the currently selected cluster.") }
        if text.contains("$(") || text.contains("`") || t.contains(where: { [";", "&", "|", "(", ")", "{", "}"].contains($0) }) {
            return risk(.unknown, "Compound expression, pipeline or substitution requires manual review.")
        }
        if t.contains(">") { return risk(.modification, "Redirects output; may overwrite a file.") }
        if t.contains("<") || text.contains("$") || t.contains(where: { $0.contains("*") || $0.contains("?") || $0.hasPrefix("~") }) {
            return risk(.unknown, "Shell expansion or redirection changes the effective arguments.")
        }
        if ["curl", "wget", "ssh", "scp", "sftp", "nc"].contains(executable) { return risk(.unknown, "Network request may transmit local data or execute remotely.") }
        if executable == "git" {
            if let sub = t.dropFirst().first, ["status", "diff", "log", "show", "ls-files", "rev-parse", "remote"].contains(sub), !t.contains("--output"), !t.contains(where: { $0.hasPrefix("--output=") }), !(sub == "remote" && t.count > 3) {
                return risk(.readOnly, "Inspects local Git state. Local configuration and external helpers still apply.")
            }
            return risk(.modification, "Git operation may modify the repository.")
        }
        if ["docker", "kubectl"].contains(executable) {
            if let sub = t.dropFirst().first, ["ps", "images", "version", "info", "get", "describe", "logs"].contains(sub) { return risk(.readOnly, "Inspects resources using the current context; output may contain secrets.") }
            return risk(.modification, "May modify containers or cluster resources.")
        }
        if executable == "go", Array(t.dropFirst()) == ["version"] {
            return risk(.readOnly, "Displays Go version metadata; toolchain selection and local configuration still apply.")
        }
        if ["npm", "pnpm", "yarn", "bun", "pip", "pip3", "cargo", "go", "make", "composer", "python", "python3", "bash", "zsh", "sh", "fish", "node", "env", "eval", "exec", "xargs", "find"].contains(executable) {
            return risk(.unknown, "Can execute project code, helper programs or scripts.")
        }
        if ["chmod", "chown", "mv", "cp", "mkdir", "touch", "kill", "killall", "launchctl"].contains(executable) { return risk(.modification, "Changes files, permissions or running processes.") }
        if ["lsof", "pwd", "ls", "du", "df", "ps", "stat", "file", "which", "uname", "sw_vers", "vm_stat", "head", "tail", "cat", "wc", "printenv", "id", "uptime"].contains(executable) {
            if joined.contains("/dev/") || ["cat", "head", "tail", "printenv"].contains(executable) { return risk(.unknown, "May expose credentials, device data or unbounded input.") }
            return risk(.readOnly, "Reads local state without a planned mutation.")
        }
        return risk(.unknown, "Executable or flags are outside the conservative allowlist.")
    }
    public static func safeInsertion(_ command: String) -> String? {
        // One logical command only. Terminal controls must never become injected input.
        guard !command.unicodeScalars.contains(where: { $0.value < 32 || $0.value == 127 || (0x80...0x9f).contains($0.value) }), command.utf8.count <= 8192 else { return nil }
        return command
    }
}
