import Foundation
import Darwin
import SwiftTerm
import NeuralCore

public enum ShellSessionError: Error, LocalizedError {
    case requiresTTY, nestedSession, terminalMode, launch(String)
    public var errorDescription: String? {
        switch self {
        case .requiresTTY: return "Open Terminal.app and run neural shell in an interactive terminal. Use neural inspect for logs."
        case .nestedSession: return "Neural is already attached to this session. Type exit to detach."
        case .terminalMode: return "Could not configure terminal input mode."
        case .launch(let message): return "Could not start the shell: \(message)"
        }
    }
}

/// Byte-transparent PTY relay. Terminal.app owns rendering, scrolling, selection and clipboard shortcuts.
public final class ShellSession: LocalProcessDelegate, @unchecked Sendable {
    private let nonce:String
    private let launch:ShellLaunch
    private let directory:String
    private let outputFD:Int32
    private var parser:LifecycleParser
    public private(set) var process:LocalProcess!
    public let events:AsyncStream<CommandRecord>
    private let eventsContinuation:AsyncStream<CommandRecord>.Continuation
    private let ioQueue=DispatchQueue(label:"local.NeuralTerminal.relay")
    private let inputQueue=DispatchQueue(label:"local.NeuralTerminal.input")
    private let signalQueue=DispatchQueue(label:"local.NeuralTerminal.signals")
    private var inputSource:DispatchSourceRead?
    private var signals:[DispatchSourceSignal]=[]
    private let lock=NSLock()
    private var exitContinuation:CheckedContinuation<Int32,Never>?
    private var didExit=false
    private var code:Int32=0
    private var original=termios()
    private var hasRawMode=false
    private var oldSignals:[(Int32,sigaction)]=[]
    public init(launch:ShellLaunch, nonce:String, directory:String, outputFD:Int32=STDOUT_FILENO) {
        self.launch=launch; self.nonce=nonce; self.directory=directory; self.outputFD=outputFD
        parser=LifecycleParser(nonce:nonce,shell:URL(fileURLWithPath:launch.executable).lastPathComponent)
        var c:AsyncStream<CommandRecord>.Continuation!
        events=AsyncStream(bufferingPolicy:.bufferingNewest(32)) { c=$0 }; eventsContinuation=c
        process=LocalProcess(delegate:self,dispatchQueue:ioQueue,directDelivery:true)
    }
    public func getWindowSize() -> winsize {
        var size=winsize()
        if ioctl(STDIN_FILENO,TIOCGWINSZ,&size) != 0 || size.ws_col==0 { size=winsize(ws_row:24,ws_col:80,ws_xpixel:0,ws_ypixel:0) }
        return size
    }
    public func dataReceived(slice:ArraySlice<UInt8>) {
        Self.write(Data(slice),to:outputFD)
        for record in parser.feed(Array(slice)) { eventsContinuation.yield(record) }
    }
    public func processTerminated(_ source:LocalProcess,exitCode:Int32?) { finish(exitCode ?? 128) }
    public func processFailedToStart(_ source:LocalProcess,error:LocalProcessError) { finish(127) }
    private func finish(_ code:Int32) {
        lock.lock()
        guard !didExit else { lock.unlock(); return }
        didExit=true; self.code=code
        let continuation=exitContinuation; exitContinuation=nil
        lock.unlock()
        eventsContinuation.finish(); continuation?.resume(returning:code)
    }
    public func terminate() { process.terminate() }
    private func resize() { var size=getWindowSize(); _=process.updateWindowSize(&size) }
    public func run() async throws -> Int32 {
        guard isatty(STDIN_FILENO)==1 && isatty(outputFD)==1 else { throw ShellSessionError.requiresTTY }
        guard tcgetattr(STDIN_FILENO,&original)==0 else { throw ShellSessionError.terminalMode }
        // forkpty must inherit the original cooked settings, not the relay's raw input mode.
        let launched=process.startProcessChecked(executable:launch.executable,args:launch.arguments,environment:launch.environment,currentDirectory:directory)
        if case .failure(let error)=launched { throw ShellSessionError.launch(String(describing:error)) }
        var raw=original; cfmakeraw(&raw)
        guard tcsetattr(STDIN_FILENO,TCSANOW,&raw)==0 else { process.terminate(); throw ShellSessionError.terminalMode }
        hasRawMode=true
        defer { restore() }
        let source=DispatchSource.makeReadSource(fileDescriptor:STDIN_FILENO,queue:inputQueue)
        source.setEventHandler { [weak self] in
            guard let self else { return }
            var buffer=[UInt8](repeating:0,count:4096)
            let count=Darwin.read(STDIN_FILENO,&buffer,buffer.count)
            if count>0 { self.process.send(data:buffer.prefix(count)) }
            else if count==0 { self.process.terminate(); source.cancel() }
        }
        inputSource=source; source.resume()
        for number in [SIGWINCH,SIGTERM,SIGHUP,SIGINT] {
            var previous=sigaction(); _=sigaction(number,nil,&previous); oldSignals.append((number,previous))
            _=Darwin.signal(number,SIG_IGN)
            let signal=DispatchSource.makeSignalSource(signal:number,queue:signalQueue)
            signal.setEventHandler { [weak self] in if number==SIGWINCH { self?.resize() } else { self?.process.terminate() } }
            signals.append(signal); signal.resume()
        }
        return await withTaskCancellationHandler(operation: {
            await withCheckedContinuation { continuation in
                lock.lock()
                if didExit { let code=self.code; lock.unlock(); continuation.resume(returning:code) }
                else { exitContinuation=continuation; lock.unlock() }
            }
        },onCancel:{ [weak self] in self?.terminate() })
    }
    private func restore() {
        inputSource?.cancel(); inputQueue.sync {}; inputSource=nil
        for source in signals { source.cancel() }; signals.removeAll()
        if hasRawMode { var saved=original; _=tcsetattr(STDIN_FILENO,TCSANOW,&saved); hasRawMode=false }
        for (number,handler) in oldSignals { var saved=handler; _=sigaction(number,&saved,nil) }; oldSignals.removeAll()
    }
    public static func write(_ data:Data,to fd:Int32=STDOUT_FILENO) {
        data.withUnsafeBytes { raw in
            var offset=0
            while offset<raw.count {
                let n=Darwin.write(fd,raw.baseAddress!.advanced(by:offset),raw.count-offset)
                if n<0 && errno==EINTR { continue }
                if n<=0 { break }; offset+=n
            }
        }
    }
    public static func columns() -> Int { var size=winsize(); return ioctl(STDOUT_FILENO,TIOCGWINSZ,&size)==0 && size.ws_col>0 ? Int(size.ws_col) : 90 }
}
