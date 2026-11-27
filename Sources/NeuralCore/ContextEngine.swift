import Foundation

public actor ContextEngine {
    private var cache: [String:(Date,ProjectContext)] = [:]
    public init() {}
    public func context(directory: String, remote: Bool = false) async -> ProjectContext {
        if remote { return ProjectContext(directory:directory,remote:true) }
        if let (time,c) = cache[directory], Date().timeIntervalSince(time)<5 { return c }
        var c = ProjectContext(directory:directory)
        // List one directory only. No project file contents, .env, keys or credential stores are read.
        let files = Set((try? FileManager.default.contentsOfDirectory(atPath:directory)) ?? [])
        for (file,tech) in [("package.json","node"),("Cargo.toml","rust"),("go.mod","go"),("composer.json","php"),("pyproject.toml","python"),("requirements.txt","python"),("Dockerfile","docker"),("compose.yaml","docker"),("docker-compose.yml","docker"),("Makefile","make"),("Package.swift","swift")] {
            if files.contains(file) && !c.technologies.contains(tech) { c.technologies.append(tech) }
        }
        if files.contains("pnpm-lock.yaml") { c.packageManager="pnpm" }
        else if files.contains("yarn.lock") { c.packageManager="yarn" }
        else if files.contains("bun.lock") || files.contains("bun.lockb") { c.packageManager="bun" }
        else if files.contains("package.json") { c.packageManager="npm" }
        // HEAD only: no subprocess, hooks, network access, recursive scanning or secret config reads.
        let git = URL(fileURLWithPath:directory).appendingPathComponent(".git")
        let head = git.appendingPathComponent("HEAD")
        if let values=try? head.resourceValues(forKeys:[.isSymbolicLinkKey,.fileSizeKey]), values.isSymbolicLink != true, (values.fileSize ?? 0)<1024,
           let value=try? String(contentsOf:head,encoding:.utf8), value.hasPrefix("ref: refs/heads/") {
            c.gitBranch=String(value.dropFirst(16)).trimmingCharacters(in:.whitespacesAndNewlines)
        }
        if cache.count >= 32 { cache.removeAll() }; cache[directory]=(Date(),c)
        return c
    }
}
