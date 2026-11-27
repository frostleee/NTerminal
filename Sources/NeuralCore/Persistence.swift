import Foundation
import CSQLite

public struct HistoryFilter: Sendable {
    public var directory: String?
    public var failuresOnly = false
    public var category: String?
    public var errorCategory: String?
    public var since: Date?
    public var until: Date?
    public var minimumDuration: Double?
    public init(directory: String? = nil, failuresOnly: Bool = false) { self.directory = directory; self.failuresOnly = failuresOnly }
}
public actor LocalStore {
    private var database: OpaquePointer?
    public let directory: URL
    public init(directory: URL) throws {
        self.directory = directory
        try FileManager.default.createDirectory(at:directory,withIntermediateDirectories:true,attributes:[.posixPermissions:0o700])
        let path = directory.appendingPathComponent("history.sqlite").path
        guard sqlite3_open(path,&database) == SQLITE_OK else { throw NeuralError.storage("Cannot open history database") }
        try FileManager.default.setAttributes([.posixPermissions:0o600],ofItemAtPath:path)
        guard sqlite3_exec(database,"PRAGMA journal_mode=WAL; CREATE TABLE IF NOT EXISTS history(id TEXT PRIMARY KEY, started REAL NOT NULL, record BLOB NOT NULL); CREATE INDEX IF NOT EXISTS history_date ON history(started); CREATE TABLE IF NOT EXISTS state(key TEXT PRIMARY KEY, value BLOB NOT NULL);",nil,nil,nil) == SQLITE_OK else { throw NeuralError.storage("Cannot create schema") }
    }
    deinit { sqlite3_close(database) }
    private func statement(_ sql: String) throws -> OpaquePointer {
        var s: OpaquePointer?
        guard sqlite3_prepare_v2(database,sql,-1,&s,nil)==SQLITE_OK, let s else { throw NeuralError.storage("Cannot prepare database operation") }
        return s
    }
    public func save(_ record: CommandRecord, privateSession: Bool = false, excludedDirectories: [String] = []) throws {
        guard !privateSession else { return }
        let path = URL(fileURLWithPath:record.directory).standardizedFileURL.resolvingSymlinksInPath().path
        guard !excludedDirectories.contains(where: { raw in let excluded = URL(fileURLWithPath:raw).standardizedFileURL.resolvingSymlinksInPath().path; return path == excluded || path.hasPrefix(excluded+"/") }) else { return }
        var r = SecretRedactor.record(record); r.output = ""
        // Re-redact at the storage boundary, never trust callers.
        let data = try JSONEncoder().encode(r)
        let s = try statement("INSERT OR REPLACE INTO history(id,started,record) VALUES(?,?,?)"); defer { sqlite3_finalize(s) }
        _ = r.id.uuidString.withCString { sqlite3_bind_text(s,1,$0,-1,unsafeBitCast(-1,to:sqlite3_destructor_type.self)) }
        sqlite3_bind_double(s,2,r.started.timeIntervalSince1970)
        _ = data.withUnsafeBytes { sqlite3_bind_blob(s,3,$0.baseAddress,Int32(data.count),unsafeBitCast(-1,to:sqlite3_destructor_type.self)) }
        guard sqlite3_step(s)==SQLITE_DONE else { throw NeuralError.storage("Cannot save history") }
        try execute("DELETE FROM history WHERE id IN (SELECT id FROM history ORDER BY started DESC LIMIT -1 OFFSET 10000)")
    }
    private func execute(_ sql: String) throws { guard sqlite3_exec(database,sql,nil,nil,nil)==SQLITE_OK else { throw NeuralError.storage("Database write failed") } }
    public func history(filter: HistoryFilter = .init(), limit: Int = 500) throws -> [CommandRecord] {
        let s = try statement("SELECT record FROM history ORDER BY started DESC LIMIT 10000"); defer { sqlite3_finalize(s) }
        var rows: [CommandRecord] = []
        while sqlite3_step(s)==SQLITE_ROW {
            guard let bytes = sqlite3_column_blob(s,0) else { continue }
            let data = Data(bytes:bytes,count:Int(sqlite3_column_bytes(s,0)))
            guard let r = try? JSONDecoder().decode(CommandRecord.self,from:data),
                  filter.directory == nil || r.directory == filter.directory,
                  !filter.failuresOnly || r.exitCode != 0,
                  filter.category == nil || r.category == filter.category,
                  filter.errorCategory == nil || r.errorCategory == filter.errorCategory,
                  filter.since == nil || r.started >= filter.since!,
                  filter.until == nil || r.started <= filter.until!,
                  filter.minimumDuration == nil || r.duration >= filter.minimumDuration! else { continue }
            rows.append(r); if rows.count >= max(1,min(limit,10000)) { break }
        }
        return rows
    }
    public func clearHistory() throws { try execute("PRAGMA secure_delete=ON; DELETE FROM history; PRAGMA wal_checkpoint(TRUNCATE); VACUUM;") }
    public func setState<T: Encodable>(_ value: T, key: String) throws {
        let data = try JSONEncoder().encode(value)
        let s = try statement("INSERT OR REPLACE INTO state(key,value) VALUES(?,?)"); defer { sqlite3_finalize(s) }
        _ = key.withCString { sqlite3_bind_text(s,1,$0,-1,unsafeBitCast(-1,to:sqlite3_destructor_type.self)) }
        _ = data.withUnsafeBytes { sqlite3_bind_blob(s,2,$0.baseAddress,Int32(data.count),unsafeBitCast(-1,to:sqlite3_destructor_type.self)) }
        guard sqlite3_step(s)==SQLITE_DONE else { throw NeuralError.storage("Cannot save settings") }
    }
    public func state<T: Decodable>(_ type: T.Type, key: String) throws -> T? {
        let s = try statement("SELECT value FROM state WHERE key=?"); defer { sqlite3_finalize(s) }
        _ = key.withCString { sqlite3_bind_text(s,1,$0,-1,unsafeBitCast(-1,to:sqlite3_destructor_type.self)) }
        guard sqlite3_step(s)==SQLITE_ROW, let ptr=sqlite3_column_blob(s,0) else { return nil }
        return try JSONDecoder().decode(type,from:Data(bytes:ptr,count:Int(sqlite3_column_bytes(s,0))))
    }
}
