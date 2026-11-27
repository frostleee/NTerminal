import Foundation
import XCTest
import SwiftTerm
@testable import NeuralCore

private final class PTYProbe: LocalProcessDelegate, @unchecked Sendable {
    let processQueue=DispatchQueue(label:"NeuralTerminal.PTYTests")
    var process: LocalProcess!
    var parser: LifecycleParser
    var onRecord: ((CommandRecord)->Void)?
    var onOutput: ((String)->Void)?
    init(nonce: String, shell: String) {
        parser=LifecycleParser(nonce:nonce,shell:shell)
        process=LocalProcess(delegate:self,dispatchQueue:processQueue,directDelivery:true)
    }
    func dataReceived(slice: ArraySlice<UInt8>) {
        onOutput?(String(decoding:slice,as:UTF8.self))
        for r in parser.feed(Array(slice)) { onRecord?(r) }
    }
    func getWindowSize() -> winsize { winsize(ws_row:30,ws_col:100,ws_xpixel:0,ws_ypixel:0) }
    func processTerminated(_ source: LocalProcess, exitCode: Int32?) {}
}
final class PTYIntegrationTests: XCTestCase {
    func runShell(_ shell: String) async throws {
        let dir=FileManager.default.temporaryDirectory.appendingPathComponent("NeuralTerminalPTY-\(UUID().uuidString)")
        try FileManager.default.createDirectory(at:dir,withIntermediateDirectories:true)
        defer { try? FileManager.default.removeItem(at:dir) }
        let launch=try ShellIntegration.prepare(shell:shell,nonce:"integration",environment:["HOME":dir.path,"PATH":"/usr/bin:/bin:/usr/sbin:/sbin","LANG":"en_US.UTF-8"])
        defer { if let temp=launch.temporaryDirectory { try? FileManager.default.removeItem(at:temp) } }
        let probe=PTYProbe(nonce:"integration",shell:shell)
        let failed=expectation(description:"Structured exit one"), success=expectation(description:"Structured exit zero")
        probe.onRecord={ r in
            if r.output.contains("PTY_FAILURE_MARKER") && r.exitCode==1 { failed.fulfill() }
            if r.output.contains("PTY_SUCCESS_MARKER") && r.exitCode==0 { success.fulfill() }
        }
        let result=probe.process.startProcessChecked(executable:shell,args:launch.arguments,environment:launch.environment,currentDirectory:dir.path)
        if case .failure(let error)=result { XCTFail("PTY failed to launch: \(error)"); return }
        defer { probe.process.terminate() }
        probe.process.send(data:Array("printf 'PTY_FAILURE_MARKER\\n'; false\rprintf 'PTY_SUCCESS_MARKER\\n'; true\r".utf8)[...])
        await fulfillment(of:[failed,success],timeout:12)
        var size=winsize(ws_row:50,ws_col:140,ws_xpixel:0,ws_ypixel:0)
        XCTAssertTrue(probe.process.updateWindowSize(&size))
    }
    func testZshPTYStructuredLifecycle() async throws { try await runShell("/bin/zsh") }
    func testBashPTYStructuredLifecycle() async throws { try await runShell("/bin/bash") }
    func testInteractiveVimThroughPTY() async throws {
        guard FileManager.default.isExecutableFile(atPath:"/usr/bin/vim") else { throw XCTSkip("Vim unavailable") }
        let probe=PTYProbe(nonce:"vim",shell:"vim")
        let exited=expectation(description:"Vim returned to shell")
        probe.onOutput={ s in if s.contains("VIM_EXIT_STATUS=0") { exited.fulfill() } }
        let result=probe.process.startProcessChecked(executable:"/bin/sh",args:["-c","/usr/bin/vim -Nu NONE -n; printf '\\nVIM_EXIT_STATUS=%s\\n' \"$?\""],environment:["TERM=xterm-256color","PATH=/usr/bin:/bin"],currentDirectory:"/tmp")
        if case .failure(let error)=result { XCTFail("PTY failure \(error)"); return }
        defer { probe.process.terminate() }
        // Let Vim enter alternate screen before typing its explicit quit command.
        try await Task.sleep(for:.milliseconds(400))
        probe.process.send(data:Array("\u{1b}:q!\r".utf8)[...])
        await fulfillment(of:[exited],timeout:10)
    }
    func testCustomShellHasExplicitFallback() throws {
        let launch=try ShellIntegration.prepare(shell:"/bin/sh",nonce:"test")
        XCTAssertFalse(launch.integrationAvailable); XCTAssertNil(launch.temporaryDirectory)
    }
}
