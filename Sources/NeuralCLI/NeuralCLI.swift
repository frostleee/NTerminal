import Foundation
import Darwin
import NeuralCore
import NeuralShell

private struct Arguments {
    var values:[String]
    mutating func flag(_ name:String) -> Bool { if let i=values.firstIndex(of:name) { values.remove(at:i); return true }; return false }
    mutating func option(_ name:String) throws -> String? {
        guard let i=values.firstIndex(of:name) else { return nil }
        guard i+1<values.count, !values[i+1].hasPrefix("--") else { throw CLIError.usage("Provide a value for \(name).") }
        let value=values.remove(at:i+1); values.remove(at:i); return value
    }
    func finished() throws { guard values.isEmpty else { throw CLIError.usage("Unknown arguments: "+values.map(TerminalText.safe).joined(separator:" ")) } }
}
private enum CLIError:Error,LocalizedError {
    case usage(String)
    var errorDescription:String? { switch self { case .usage(let s): return s } }
}
@main struct NeuralCLI {
    static let help="""
    Neural — local assistant for Terminal.app

      neural shell [--shell /bin/zsh] [--private] [--no-ai] [--no-history]
                   [--compute cpuOnly|cpuAndGPU|cpuAndNeuralEngine|all]
                   [--color auto|always|never] [--quiet]
      neural last                 Show the last card in this session
      neural copy [1..3]           Copy a recommendation without executing it
      neural explain [1..3]        Explain a command and its risk
      neural ask "query"          Suggest commands for a task
      neural monitor              Show session Core ML metrics
      neural history [query] [--failures] [--project]
      neural inspect --command "command" --exit-code 1 < error.log
      neural benchmark            Benchmark all compute configurations (JSON)

    Failed commands receive a card before the next prompt. Successful commands
    stay silent. Recommendations are never executed automatically.
    Type exit to return to the original shell. Manual attachment does not edit dotfiles.
    NO_COLOR disables card colors. Terminal.app retains its current profile.
    """
    static func main() async {
        setlocale(LC_CTYPE,"")
        do { Darwin.exit(try await run(Array(CommandLine.arguments.dropFirst()))) }
        catch {
            ShellSession.write(Data(("neural: "+TerminalText.safe(error.localizedDescription)+"\n").utf8),to:STDERR_FILENO)
            Darwin.exit(1)
        }
    }
    static func run(_ input:[String]) async throws -> Int32 {
        var args=Arguments(values:input)
        let command=args.values.isEmpty ? "help" : args.values.removeFirst()
        let env=ProcessInfo.processInfo.environment
        let colorText=try args.option("--color") ?? "auto"
        guard let color=ColorMode(rawValue:colorText) else { throw CLIError.usage("--color must be auto, always, or never.") }
        switch command {
        case "help", "--help", "-h": print(help); return 0
        case "--version", "version": print("Neural 0.0.1 · Terminal.app companion · Core ML"); return 0
        case "shell":
            guard env["NT_SESSION"]==nil else { throw ShellSessionError.nestedSession }
            guard isatty(STDIN_FILENO)==1 && isatty(STDOUT_FILENO)==1 else { throw ShellSessionError.requiresTTY }
            let shell=try args.option("--shell") ?? env["SHELL"] ?? "/bin/zsh"
            guard shell.hasPrefix("/"), FileManager.default.isExecutableFile(atPath:shell) else { throw CLIError.usage("Provide an absolute path to an executable shell.") }
            let modeText=try args.option("--compute") ?? "cpuOnly"
            guard let mode=ComputeMode(rawValue:modeText) else { throw CLIError.usage("Unknown compute configuration.") }
            let privateSession=args.flag("--private"), enabled = !args.flag("--no-ai"), persist = !args.flag("--no-history")
            let quiet=args.flag("--quiet")
            try args.finished()
            let server=try SessionServer(); defer { server.stop() }
            let token=UUID().uuidString
            var environment=env
            // Honor the caller's color decision in completion-helper subprocesses too.
            if color == .never { environment["NO_COLOR"]="1" }
            if color == .always { environment["NT_COLOR"]="always" }
            let executable=(Bundle.main.executableURL ?? URL(fileURLWithPath:CommandLine.arguments[0])).standardizedFileURL.resolvingSymlinksInPath().path
            environment["PATH"]=URL(fileURLWithPath:executable).deletingLastPathComponent().path+":"+(environment["PATH"] ?? "/usr/bin:/bin")
            let launch=try ShellIntegration.prepare(shell:shell,nonce:token,environment:environment,inlineExecutable:executable,socketPath:server.path)
            defer { if let dir=launch.temporaryDirectory { try? FileManager.default.removeItem(at:dir) } }
            let store:LocalStore?
            if persist && !privateSession {
                do { store=try LocalStore(directory:storageDirectory) }
                catch { store=nil; ShellSession.write(Data("neural: history is unavailable; the shell will continue.\r\n".utf8),to:STDERR_FILENO) }
            } else { store=nil }
            let excluded=(try? await store?.state([String].self,key:"excludedDirectories")) ?? []
            let provider=CoreMLProvider(mode:mode)
            let assistant=InlineAssistant(token:token,provider:provider,store:store,enabled:enabled,privateSession:privateSession,excludedDirectories:excluded,environment:environment)
            server.start { request in await assistant.respond(request) }
            let session=ShellSession(launch:launch,nonce:token,directory:FileManager.default.currentDirectoryPath)
            let consumer=Task { for await record in session.events { await assistant.submit(record) } }
            let renderer=CardRenderer(columns:ShellSession.columns(),color:color)
            if !quiet { ShellSession.write(Data(renderer.banner().utf8)) }
            if !launch.integrationAvailable { ShellSession.write(Data("Lifecycle hooks are unavailable for this shell; inline analysis is disabled.\r\n".utf8)) }
            let code=try await session.run()
            await consumer.value
            return code
        case "__assist":
            // Internal shell hook: errors are silent, never replace the command's status or print late.
            guard args.values.count==3, let sequence=Int(args.values[2]) else { return 0 }
            let request=SessionRequest(token:args.values[1],action:"complete",sequence:sequence,columns:ShellSession.columns(),color:env["NT_COLOR"]=="always" ? .always : env["NO_COLOR"] != nil && color == .auto ? .never : color)
            if let reply=try? SessionRPC.call(path:args.values[0],request:request) { ShellSession.write(Data(reply.text.utf8)) }
            return 0
        case "last", "copy", "explain", "monitor", "ask":
            guard let path=env["NT_SOCKET"], let token=env["NT_SESSION"] else { throw SessionRPCError.disconnected }
            var index:Int?; var query:String?
            if command=="copy" || command=="explain" {
                if !args.values.isEmpty { guard let value=Int(args.values.removeFirst()), (1...3).contains(value) else { throw CLIError.usage("Recommendation index must be 1, 2, or 3.") }; index=value }
                try args.finished()
            } else if command=="ask" { query=args.values.joined(separator:" "); guard !(query?.isEmpty ?? true) else { throw CLIError.usage("Provide a query.") } }
            else { try args.finished() }
            let reply=try SessionRPC.call(path:path,request:SessionRequest(token:token,action:command,index:index,columns:ShellSession.columns(),color:env["NO_COLOR"] != nil && color == .auto ? .never : color,query:query,directory:FileManager.default.currentDirectoryPath))
            if let error=reply.error { throw CLIError.usage(error) }
            if let copy=reply.clipboard {
                // Fixed executable, no shell interpolation. Only this explicit user subcommand writes clipboard.
                let process=Process(), pipe=Pipe(); process.executableURL=URL(fileURLWithPath:"/usr/bin/pbcopy")
                process.standardInput=pipe; try process.run()
                pipe.fileHandleForWriting.write(Data(copy.utf8)); try pipe.fileHandleForWriting.close(); process.waitUntilExit()
                guard process.terminationStatus==0 else { throw CLIError.usage("Could not write to the clipboard.") }
                print("Command copied. Nothing was executed.")
            } else { ShellSession.write(Data(reply.text.utf8)) }
            return 0
        case "inspect":
            guard let source=try args.option("--command"), let codeText=try args.option("--exit-code"), let code=Int(codeText), (1...255).contains(code) else { throw CLIError.usage("neural inspect --command \"command\" --exit-code 1 < error.log") }
            try args.finished()
            guard isatty(STDIN_FILENO)==0 else { throw CLIError.usage("Pass the error log through stdin.") }
            let data=FileHandle.standardInput.readData(ofLength:LifecycleParser.outputLimit)
            let record=CommandRecord(command:source,directory:FileManager.default.currentDirectoryPath,exitCode:code,output:String(decoding:data,as:UTF8.self))
            if let result=try await AnalysisEngine(context:ContextEngine()).analyze(record) { ShellSession.write(Data(CardRenderer(columns:ShellSession.columns(),color:color).render(result).utf8)) }
            return 0
        case "history":
            let failed=args.flag("--failures"), project=args.flag("--project")
            let query=args.values.joined(separator:" ")
            guard FileManager.default.fileExists(atPath:storageDirectory.appendingPathComponent("history.sqlite").path) else { print("History is empty."); return 0 }
            let store=try LocalStore(directory:storageDirectory)
            var records=try await store.history(filter:HistoryFilter(directory:project ? FileManager.default.currentDirectoryPath : nil,failuresOnly:failed),limit:1000)
            if !query.isEmpty { records=try await SemanticHistory.search(query:query,records:records,provider:CoreMLProvider()) }
            for r in records.prefix(100) { print("\(r.started.ISO8601Format())  exit \(r.exitCode)  \(TerminalText.safe(r.command))") }
            return 0
        case "benchmark":
            try args.finished(); let encoder=JSONEncoder(); encoder.outputFormatting=[.prettyPrinted,.sortedKeys]
            let rows=try await Benchmark.run(); print(String(decoding:try encoder.encode(rows),as:UTF8.self)); return 0
        default: throw CLIError.usage("Unknown command. Run neural --help.")
        }
    }
    static var storageDirectory:URL { URL(fileURLWithPath:NSHomeDirectory()).appendingPathComponent("Library/Application Support/NeuralTerminal") }
}
