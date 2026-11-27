import Foundation

/// Incremental parser for our OSC envelope only; The host terminal handles all VT rendering.
public struct LifecycleParser: Sendable {
    public let nonce: String
    public let shell: String
    private var candidate: [UInt8] = []
    private var inOSC = false
    private var pendingEscape = false
    private var current: CommandRecord?
    private var output: [UInt8] = []
    public static let outputLimit = 65_536
    public init(nonce: String, shell: String = "zsh") { self.nonce = nonce; self.shell = shell }
    public mutating func feed(_ data: [UInt8], now: Date = Date()) -> [CommandRecord] {
        var records: [CommandRecord] = []
        for byte in data {
            if inOSC {
                if byte == 7 || (byte == 92 && candidate.last == 27) {
                    if candidate.last == 27 { candidate.removeLast() }
                    let envelope = String(decoding: candidate, as: UTF8.self)
                    if let record = handle(envelope, now: now) { records.append(record) }
                    candidate.removeAll(keepingCapacity: true); inOSC = false
                } else if candidate.count < 24_576 { candidate.append(byte) }
                else { candidate.removeAll(keepingCapacity: true); inOSC = false }
            } else if pendingEscape {
                pendingEscape = false
                if byte == 93 { inOSC = true; candidate.removeAll(keepingCapacity: true) }
                else { append(27); append(byte) }
            } else if byte == 27 { pendingEscape = true }
            else { append(byte) }
        }
        return records
    }
    private mutating func append(_ byte: UInt8) {
        guard current != nil else { return }
        if output.count >= Self.outputLimit { output.removeFirst(16_384) }
        output.append(byte)
    }
    private mutating func handle(_ text: String, now: Date) -> CommandRecord? {
        let p = text.components(separatedBy: ";")
        guard p.count >= 5, p[0] == "777", p[1] == "NT", p[2] == nonce else { return nil }
        if p[3] == "S", p.count == 6, let cmd = Data(base64Encoded: p[4]), let cwd = Data(base64Encoded: p[5]), cmd.count <= 8192, cwd.count <= 8192 {
            current = CommandRecord(command: String(decoding: cmd, as: UTF8.self), directory: String(decoding: cwd, as: UTF8.self), shell: shell, started: now)
            output.removeAll(keepingCapacity: true)
        } else if p[3] == "E", (p.count == 5 || p.count == 6), let code = Int(p[4]), (0...255).contains(code), var r = current {
            r.sequence = p.count == 6 ? Int(p[5]) : nil
            r.exitCode = code; r.duration = max(0, now.timeIntervalSince(r.started))
            r.output = String(decoding: output, as: UTF8.self).replacingOccurrences(of: #"\x1b\[[0-?]*[ -/]*[@-~]"#, with: "", options: .regularExpression)
            current = nil; output.removeAll(keepingCapacity: true)
            return SecretRedactor.record(r)
        }
        return nil
    }
}

public struct ShellLaunch: Sendable {
    public var executable: String
    public var arguments: [String]
    public var environment: [String]
    public var temporaryDirectory: URL?
    public var integrationAvailable: Bool
}
public enum ShellIntegration {
    public static func prepare(shell: String, nonce: String, environment: [String: String] = ProcessInfo.processInfo.environment, inlineExecutable: String? = nil, socketPath: String? = nil) throws -> ShellLaunch {
        var env = environment
        env["TERM"] = env["TERM"] ?? "xterm-256color"; env["NT_NONCE"] = nonce
        if let inlineExecutable, let socketPath {
            env["NT_CLI"] = inlineExecutable; env["NT_SOCKET"] = socketPath
            env["NT_SESSION"] = nonce
        }
        let kind = URL(fileURLWithPath: shell).lastPathComponent
        guard ["zsh", "bash", "fish"].contains(kind) else {
            return .init(executable: shell, arguments: ["-i"], environment: env.map { "\($0)=\($1)" }, integrationAvailable: false)
        }
        let dir = FileManager.default.temporaryDirectory.appendingPathComponent("NeuralTerminal-\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true, attributes: [.posixPermissions: 0o700])
        var args = ["-i"]
        if kind == "zsh" {
            env["NT_ORIGINAL_ZDOTDIR"] = env["ZDOTDIR"] ?? env["HOME"] ?? NSHomeDirectory()
            env["ZDOTDIR"] = dir.path
            try "[[ -r \"$NT_ORIGINAL_ZDOTDIR/.zshenv\" ]] && source \"$NT_ORIGINAL_ZDOTDIR/.zshenv\"\n".write(to: dir.appendingPathComponent(".zshenv"), atomically: true, encoding: .utf8)
            let rc = "[[ -r \"$NT_ORIGINAL_ZDOTDIR/.zshrc\" ]] && source \"$NT_ORIGINAL_ZDOTDIR/.zshrc\"\nexport ZDOTDIR=\"$NT_ORIGINAL_ZDOTDIR\"\n"
            let hooks = try String(contentsOf: Resources.file("Shell/zsh.sh"), encoding: .utf8)
            try (rc + hooks).write(to: dir.appendingPathComponent(".zshrc"), atomically: true, encoding: .utf8)
        } else if kind == "bash" {
            let rc = "[[ -r \"$HOME/.bashrc\" ]] && source \"$HOME/.bashrc\"\n" + (try String(contentsOf: Resources.file("Shell/bash.sh"), encoding: .utf8))
            let file = dir.appendingPathComponent("bashrc")
            try rc.write(to: file, atomically: true, encoding: .utf8)
            args = ["--rcfile", file.path, "-i"]
        } else {
            let file = dir.appendingPathComponent("hooks.fish")
            try FileManager.default.copyItem(at: Resources.file("Shell/fish.fish"), to: file)
            args = ["-i", "-C", "source '" + file.path.replacingOccurrences(of: "'", with: "\\'") + "'"]
        }
        return .init(executable: shell, arguments: args, environment: env.map { "\($0)=\($1)" }, temporaryDirectory: dir, integrationAvailable: true)
    }
}
