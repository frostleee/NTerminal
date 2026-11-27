import Foundation
import Darwin
import NeuralCore

public enum ColorMode: String, CaseIterable, Sendable { case auto, always, never }
public enum TerminalText {
    /// Untrusted strings are plain cell content, never terminal instructions or bidi overrides.
    public static func safe(_ text: String) -> String {
        String(text.replacingOccurrences(of:"\n",with:" ↵ ").replacingOccurrences(of:"\r",with:" ").replacingOccurrences(of:"\t",with:" ").unicodeScalars.filter { scalar in
            let v=scalar.value
            return v>=32 && !(127...159).contains(v) && !(0x202a...0x202e).contains(v) && !(0x2066...0x2069).contains(v) && v != 0x2028 && v != 0x2029
        })
    }
    public static func width(_ text: String) -> Int {
        text.reduce(0) { result, character in
            let widths=character.unicodeScalars.map { max(0,Int(wcwidth(wchar_t($0.value)))) }
            return result + (character.unicodeScalars.contains(where: { $0.value==0x200d }) ? widths.max() ?? 0 : widths.reduce(0,+))
        }
    }
    public static func wrap(_ text: String, columns: Int) -> [String] {
        let text=safe(text); let limit=max(1,columns)
        var lines:[String]=[], line="", count=0
        for char in text {
            let w=width(String(char))
            if count+w>limit && !line.isEmpty { lines.append(line); line=""; count=0 }
            line.append(char); count+=w
        }
        if !line.isEmpty || lines.isEmpty { lines.append(line) }
        return lines
    }
}
public struct CardRenderer: Sendable {
    public let columns: Int
    public let colored: Bool
    public init(columns: Int = 90, color: ColorMode = .auto, environment: [String:String] = ProcessInfo.processInfo.environment, isTTY: Bool = Darwin.isatty(STDOUT_FILENO)==1) {
        self.columns=max(24,min(120,columns))
        colored=color == .always || (color == .auto && isTTY && environment["NO_COLOR"] == nil && environment["TERM"] != "dumb")
    }
    private func paint(_ text: String, _ code: String) -> String { colored ? "\u{1b}[\(code)m\(text)\u{1b}[0m" : text }
    public func render(_ result: AnalysisResult) -> String {
        let width=columns-4
        var rows:[String]=[]
        func row(_ text: String, color: String = "37", background: Bool = false) {
            for line in TerminalText.wrap(String(text.prefix(2048)),columns:width) {
                let padding=String(repeating:" ",count:max(0,width-TerminalText.width(line)))
                rows.append(paint("│","38;5;240")+" "+paint(line+padding,background ? "48;5;236;97" : color)+" "+paint("│","38;5;240"))
            }
        }
        let title=result.record.exitCode==0 ? "Suggested commands" : result.entries.first?.title ?? "Cause not identified"
        rows.append(paint("╭"+String(repeating:"─",count:columns-2)+"╮","38;5;240"))
        row("✦ Neural Assistant · \(title)",color:"1;38;5;141")
        row("Command: \(result.record.command)",color:"38;5;250")
        row((result.record.exitCode==0 ? "Intent: \(result.classification.label)" : "Exit \(result.record.exitCode)")+" · \(result.classification.backend) · confidence \(Int(result.classification.confidence*100))%",color:"38;5;244")
        row("")
        if result.record.exitCode==0 {
            row(result.commands.isEmpty ? "No reliable command suggestions. Please refine your query." : "Review these commands before use.")
        } else if result.context.remote {
            row("Remote session: local context and diagnostics are withheld.",color:"33")
        } else if result.entries.contains(where: { $0.category=="port-in-use" }), let port=AnalysisEngine.port(result.record.output) {
            row("Port \(port) is already in use. Identify the process listening on it.")
        } else {
            row(result.entries.first?.explanation ?? "Inspect the original output and project documentation. No reliable recommendation is available yet.")
        }
        for (index,command) in result.commands.prefix(3).enumerated() {
            row("")
            row("Diagnostic \(index+1) · \(command.risk.level.rawValue)",color:command.risk.level.needsWarning ? "33" : "38;5;78")
            row(command.command,background:true)
            row("neural copy \(index+1)  ·  neural explain \(index+1)",color:"38;5;244")
        }
        if let fix=result.entries.first?.fixes.first { row(""); row(fix,color:"38;5;250") }
        if let source=result.entries.first?.source { row(""); row("Source: \(source)",color:"38;5;244") }
        row(""); row("Local · recommendations are never run automatically",color:"38;5;78")
        rows.append(paint("╰"+String(repeating:"─",count:columns-2)+"╯","38;5;240"))
        // Emit logical newlines; the child PTY or host terminal owns ONLCR translation.
        return "\n"+rows.joined(separator:"\n")+"\n"
    }
    public func banner() -> String {
        paint("Neural · local Core ML","38;5;78")+"\n"
    }
}
