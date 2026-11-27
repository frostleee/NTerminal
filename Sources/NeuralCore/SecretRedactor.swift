import Foundation

/// Defense in depth, not a guarantee of detecting every credential format.
public struct SecretRedactor: Sendable {
    private static let rules: [(String, String)] = [
        (#"(?s)-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)"#, "[REDACTED PRIVATE KEY]"),
        (#"(?i)(authorization\s*[:=]\s*(?:bearer|basic)\s+)[^\s'\"]+"#, "$1[REDACTED]"),
        (#"(?i)\b([a-z][a-z0-9+.-]*://)[^\s/@:]+:[^\s/@]+@"#, "$1[REDACTED]@"),
        (#"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b"#, "[REDACTED JWT]"),
        (#"\b(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9_]{12,}|github_pat_[A-Za-z0-9_]+|AKIA[A-Z0-9]{16})\b"#, "[REDACTED KEY]"),
        (#"(?i)\b((?:[A-Z0-9_]*(?:TOKEN|PASSWORD|PASSWD|SECRET|API_KEY|ACCESS_KEY|PRIVATE_KEY|DATABASE_URL|CONNECTION_STRING)[A-Z0-9_]*|pwd)\s*[:=]\s*)(?:\"[^\"]*\"|'[^']*'|[^\s;]+)"#, "$1[REDACTED]"),
        (#"(?i)((?:--(?:password|token|secret|api-key|access-key)|-p)\s+)(?:\"[^\"]*\"|'[^']*'|[^\s;]+)"#, "$1[REDACTED]"),
        (#"(?i)(--(?:password|token|secret|api-key)=)[^\s;]+"#, "$1[REDACTED]"),
        (#"(?i)(\b(?:mysql|redis-cli)\b[^\r\n]*?\s-p)[^\s]+"#, "$1[REDACTED]")
    ]
    public static func redact(_ text: String) -> String {
        rules.reduce(String(text.prefix(131_072))) { value, rule in
            value.replacingOccurrences(of: rule.0, with: rule.1, options: .regularExpression)
        }
    }
    public static func record(_ record: CommandRecord) -> CommandRecord {
        var r = record
        r.command = redact(r.command); r.output = redact(r.output); r.directory = redact(r.directory)
        return r
    }
}
