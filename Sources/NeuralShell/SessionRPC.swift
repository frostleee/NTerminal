import Foundation
import Darwin

public struct SessionRequest: Codable, Sendable {
    public var token: String
    public var action: String
    public var sequence: Int?
    public var index: Int?
    public var columns: Int
    public var color: ColorMode
    public var query: String?
    public var directory: String?
    public init(token: String, action: String, sequence: Int? = nil, index: Int? = nil, columns: Int = 90, color: ColorMode = .auto, query: String? = nil, directory: String? = nil) {
        self.token=token; self.action=action; self.sequence=sequence; self.index=index; self.columns=columns; self.color=color; self.query=query; self.directory=directory
    }
}
extension ColorMode: Codable {}
public struct SessionReply: Codable, Sendable {
    public var text: String
    public var clipboard: String?
    public var error: String?
    public init(text: String = "", clipboard: String? = nil, error: String? = nil) { self.text=text; self.clipboard=clipboard; self.error=error }
}
public enum SessionRPCError: Error, LocalizedError {
    case socket, invalidPath, disconnected, oversized, timeout
    public var errorDescription: String? {
        switch self { case .socket: return "Could not open the local socket."; case .invalidPath: return "The socket path is too long."; case .disconnected: return "The assistant session is unavailable. Run neural shell."; case .oversized: return "The local message exceeds the size limit."; case .timeout: return "The assistant timed out; the shell will continue." }
    }
}
public enum SessionRPC {
    static let limit=128*1024
    static func address(_ path: String) throws -> sockaddr_un {
        var address=sockaddr_un(); address.sun_family=sa_family_t(AF_UNIX)
        let bytes=Array(path.utf8)+[0]
        guard bytes.count<=MemoryLayout.size(ofValue:address.sun_path) else { throw SessionRPCError.invalidPath }
        withUnsafeMutableBytes(of:&address.sun_path) { target in target.copyBytes(from:bytes) }
        address.sun_len=UInt8(MemoryLayout<sockaddr_un>.size)
        return address
    }
    static func descriptor() throws -> Int32 {
        let fd=Darwin.socket(AF_UNIX,SOCK_STREAM,0)
        guard fd>=0 else { throw SessionRPCError.socket }
        _=fcntl(fd,F_SETFD,FD_CLOEXEC)
        var yes:Int32=1
        _=setsockopt(fd,SOL_SOCKET,SO_NOSIGPIPE,&yes,socklen_t(MemoryLayout.size(ofValue:yes)))
        var timeout=timeval(tv_sec:8,tv_usec:0)
        _=setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&timeout,socklen_t(MemoryLayout.size(ofValue:timeout)))
        _=setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&timeout,socklen_t(MemoryLayout.size(ofValue:timeout)))
        return fd
    }
    static func send(_ data: Data, to fd: Int32) throws {
        guard data.count<=limit else { throw SessionRPCError.oversized }
        try data.withUnsafeBytes { raw in
            var offset=0
            while offset<raw.count {
                let n=Darwin.write(fd,raw.baseAddress!.advanced(by:offset),raw.count-offset)
                if n<0 && errno==EINTR { continue }
                guard n>0 else { throw SessionRPCError.disconnected }; offset+=n
            }
        }
    }
    static func receive(from fd: Int32) throws -> Data {
        var result=Data(), buffer=[UInt8](repeating:0,count:4096)
        while true {
            let n=Darwin.read(fd,&buffer,buffer.count)
            if n<0 && errno==EINTR { continue }
            guard n>=0 else { throw SessionRPCError.timeout }
            if n==0 { break }
            guard result.count+n<=limit else { throw SessionRPCError.oversized }
            result.append(contentsOf:buffer.prefix(n))
        }
        return result
    }
    public static func call(path: String, request: SessionRequest) throws -> SessionReply {
        let fd=try descriptor(); defer { Darwin.close(fd) }
        var addr=try address(path)
        let connected=withUnsafePointer(to:&addr) { pointer in pointer.withMemoryRebound(to:sockaddr.self,capacity:1) { Darwin.connect(fd,$0,socklen_t(MemoryLayout<sockaddr_un>.size)) } }
        guard connected==0 else { throw SessionRPCError.disconnected }
        try send(JSONEncoder().encode(request),to:fd); Darwin.shutdown(fd,SHUT_WR)
        let reply=try receive(from:fd)
        guard !reply.isEmpty else { throw SessionRPCError.disconnected }
        return try JSONDecoder().decode(SessionReply.self,from:reply)
    }
}

public final class SessionServer: @unchecked Sendable {
    public let directory: URL
    public var path: String { directory.appendingPathComponent("s").path }
    private let fd:Int32
    private let lock=NSLock()
    private var active=true
    private let acceptQueue=DispatchQueue(label:"local.NeuralTerminal.socket.accept")
    private var source:DispatchSourceRead?
    private let clients=DispatchQueue(label:"local.NeuralTerminal.socket.clients",attributes:.concurrent)
    private let slots=DispatchSemaphore(value:4)
    public init() throws {
        directory=URL(fileURLWithPath:"/private/tmp/nt-"+String(UUID().uuidString.prefix(12)))
        try FileManager.default.createDirectory(at:directory,withIntermediateDirectories:false,attributes:[.posixPermissions:0o700])
        do {
            fd=try SessionRPC.descriptor()
            var addr=try SessionRPC.address(directory.appendingPathComponent("s").path)
            let result=withUnsafePointer(to:&addr) { pointer in pointer.withMemoryRebound(to:sockaddr.self,capacity:1) { Darwin.bind(fd,$0,socklen_t(MemoryLayout<sockaddr_un>.size)) } }
            guard result==0, Darwin.listen(fd,4)==0 else { Darwin.close(fd); throw SessionRPCError.socket }
            _=fcntl(fd,F_SETFL,fcntl(fd,F_GETFL,0) | O_NONBLOCK)
            try FileManager.default.setAttributes([.posixPermissions:0o600],ofItemAtPath:path)
        } catch { try? FileManager.default.removeItem(at:directory); throw error }
    }
    private var running: Bool { lock.lock(); defer { lock.unlock() }; return active }
    public func start(handler: @escaping @Sendable (SessionRequest) async -> SessionReply) {
        let source=DispatchSource.makeReadSource(fileDescriptor:fd,queue:acceptQueue)
        self.source=source
        source.setEventHandler { [self] in
            while running {
                let client=Darwin.accept(fd,nil,nil)
                if client<0 { if errno==EINTR { continue }; break }
                guard running, slots.wait(timeout:.now()) == .success else { Darwin.close(client); continue }
                clients.async { [self] in
                    defer { Darwin.close(client); slots.signal() }
                    do {
                        // Apply the same timeouts/close-on-exec policy to the accepted descriptor.
                        _=fcntl(client,F_SETFD,FD_CLOEXEC)
                        _=fcntl(client,F_SETFL,fcntl(client,F_GETFL,0) & ~O_NONBLOCK)
                        var timeout=timeval(tv_sec:8,tv_usec:0), yes:Int32=1
                        _=setsockopt(client,SOL_SOCKET,SO_RCVTIMEO,&timeout,socklen_t(MemoryLayout.size(ofValue:timeout)))
                        _=setsockopt(client,SOL_SOCKET,SO_SNDTIMEO,&timeout,socklen_t(MemoryLayout.size(ofValue:timeout)))
                        _=setsockopt(client,SOL_SOCKET,SO_NOSIGPIPE,&yes,socklen_t(MemoryLayout.size(ofValue:yes)))
                        let request=try JSONDecoder().decode(SessionRequest.self,from:SessionRPC.receive(from:client))
                        let result=ReplyBox(), ready=DispatchSemaphore(value:0)
                        let task=Task { let reply=await handler(request); result.set(reply); ready.signal() }
                        let completed=ready.wait(timeout:.now()+7) == .success
                        if !completed { task.cancel() }
                        let reply=completed ? result.get() : SessionReply(error:SessionRPCError.timeout.localizedDescription)
                        try SessionRPC.send(JSONEncoder().encode(reply),to:client)
                    } catch { /* Session failure never changes shell output or executes a fallback command. */ }
                }
            }
        }
        source.resume()
    }
    public func stop() {
        lock.lock(); let wasActive=active; active=false; lock.unlock()
        guard wasActive else { return }
        // Nonblocking accept + a read source avoids Darwin's blocking-accept shutdown deadlock.
        acceptQueue.sync { source?.cancel(); source=nil; Darwin.close(fd); try? FileManager.default.removeItem(at:directory) }
    }
    private final class ReplyBox: @unchecked Sendable {
        private let lock=NSLock(); private var value=SessionReply()
        func set(_ value: SessionReply) { lock.lock(); defer { lock.unlock() }; self.value=value }
        func get() -> SessionReply { lock.lock(); defer { lock.unlock() }; return value }
    }
}
