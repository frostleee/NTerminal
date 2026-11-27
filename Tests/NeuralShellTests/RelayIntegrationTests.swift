import Foundation
import XCTest
import Darwin
import SwiftTerm
@testable import NeuralCore
@testable import NeuralShell

private final class RelayProbe:LocalProcessDelegate,@unchecked Sendable {
    var process:LocalProcess!
    private let lock=NSLock()
    private var bytes=Data()
    var onChange:((String)->Void)?
    var onExit:((Int32?)->Void)?
    init() { process=LocalProcess(delegate:self,dispatchQueue:DispatchQueue(label:"NeuralCLI.TestPTY"),directDelivery:true) }
    func getWindowSize()->winsize { winsize(ws_row:40,ws_col:100,ws_xpixel:0,ws_ypixel:0) }
    func dataReceived(slice:ArraySlice<UInt8>) {
        lock.lock(); bytes.append(contentsOf:slice); let text=String(decoding:bytes,as:UTF8.self); lock.unlock()
        onChange?(text)
    }
    func processTerminated(_ source:LocalProcess,exitCode:Int32?) { onExit?(exitCode) }
    func text()->String { lock.lock(); defer { lock.unlock() }; return String(decoding:bytes,as:UTF8.self) }
    func send(_ text:String) { process.send(data:Array(text.utf8)[...]) }
}
final class RelayIntegrationTests:XCTestCase {
    var executable:String {
        // SwiftPM builds the declared CLI dependency beside the XCTest bundle.
        Bundle(for:Self.self).bundleURL.deletingLastPathComponent().appendingPathComponent("neural").path
    }
    func testZshCardsBeforePromptAndNoAutomaticExecution() async throws { try await exercise(shell:"/bin/zsh") }
    func testBashCardsBeforePromptAndExitCodePreserved() async throws { try await exercise(shell:"/bin/bash") }
    func exercise(shell:String) async throws {
        XCTAssertTrue(FileManager.default.isExecutableFile(atPath:executable),executable)
        let dir=FileManager.default.temporaryDirectory.appendingPathComponent("NeuralCLI-Test-"+UUID().uuidString)
        try FileManager.default.createDirectory(at:dir,withIntermediateDirectories:true)
        defer { try? FileManager.default.removeItem(at:dir) }
        let rc=URL(fileURLWithPath:shell).lastPathComponent=="zsh" ? ".zshrc" : ".bashrc"
        try "PS1='PROMPT_READY> '\n".write(to:dir.appendingPathComponent(rc),atomically:true,encoding:.utf8)
        let sentinel=dir.appendingPathComponent("suggestion-executed")
        let fakeLsof=dir.appendingPathComponent("lsof")
        try "#!/bin/sh\ntouch '\(sentinel.path)'\n".write(to:fakeLsof,atomically:true,encoding:.utf8)
        try FileManager.default.setAttributes([.posixPermissions:0o700],ofItemAtPath:fakeLsof.path)
        let probe=RelayProbe(), prompt=expectation(description:"Initial prompt"), card=expectation(description:"Failure card followed by prompt"), status=expectation(description:"Exit status preserved"), ended=expectation(description:"Relay exited")
        var didPrompt=false, didCard=false, didStatus=false
        probe.onChange={ text in
            if !didPrompt && text.contains("PROMPT_READY> ") { didPrompt=true; prompt.fulfill() }
            if !didCard, let bottom=text.range(of:"╰"), text[bottom.upperBound...].contains("PROMPT_READY> ") { didCard=true; card.fulfill() }
            if !didStatus && text.contains("LAST_STATUS=1\r\n") { didStatus=true; status.fulfill() }
        }
        probe.onExit={ code in XCTAssertEqual(code,0); ended.fulfill() }
        let result=probe.process.startProcessChecked(executable:executable,args:["shell","--shell",shell,"--private","--color","always"],environment:["HOME=\(dir.path)","PATH=\(dir.path):/usr/bin:/bin:/usr/sbin:/sbin","TERM=xterm-256color","LANG=en_US.UTF-8"],currentDirectory:dir.path)
        if case .failure(let error)=result { XCTFail("Could not launch \(error)"); return }
        defer { probe.process.terminate() }
        await fulfillment(of:[prompt],timeout:10)
        probe.send("printf 'Bind for 0.0.0.0:5432 failed: port is already allocated\\n' >&2; false\r")
        await fulfillment(of:[card],timeout:12)
        probe.send("printf 'LAST_STATUS=%s\\n' $?\r")
        await fulfillment(of:[status],timeout:5)
        var size=winsize(ws_row:30,ws_col:72,ws_xpixel:0,ws_ypixel:0)
        XCTAssertTrue(probe.process.updateWindowSize(&size))
        probe.send("exit\r")
        await fulfillment(of:[ended],timeout:8)
        let output=probe.text()
        XCTAssertTrue(output.contains("\u{1b}[38;5;")); XCTAssertTrue(output.contains("lsof -nP -iTCP:5432"))
        XCTAssertEqual(output.components(separatedBy:"✦ Neural Assistant").count-1,1,output)
        XCTAssertFalse(FileManager.default.fileExists(atPath:sentinel.path),"A recommendation was executed")
    }
    func testTerminalAutostartNewSessionsAndOtherTerminalIsolation() async throws {
        let dir=FileManager.default.temporaryDirectory.appendingPathComponent("Neural-Autostart-"+UUID().uuidString)
        try FileManager.default.createDirectory(at:dir,withIntermediateDirectories:true)
        defer { try? FileManager.default.removeItem(at:dir) }
        let rc=dir.appendingPathComponent(".zshrc")
        try "PS1='AUTO_READY> '\n".write(to:rc,atomically:true,encoding:.utf8)
        let installer=URL(fileURLWithPath:#filePath).deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent().appendingPathComponent("Tools/terminal-autostart.py")
        let install=Process(); install.executableURL=URL(fileURLWithPath:"/usr/bin/python3")
        install.arguments=[installer.path,"install","--home",dir.path,"--source",URL(fileURLWithPath:executable).deletingLastPathComponent().path]
        install.standardOutput=FileHandle.nullDevice; install.standardError=FileHandle.nullDevice
        try install.run(); install.waitUntilExit(); XCTAssertEqual(install.terminationStatus,0)
        let tail="\nprintf 'OUTER_RESUMED=%s\\n' \"${NT_SESSION:-none}\"\n"
        let handle=try FileHandle(forWritingTo:rc); try handle.seekToEnd(); try handle.write(contentsOf:Data(tail.utf8)); try handle.close()
        // Two independent Apple Terminal logins simulate a new window and a new tab.
        for program in ["Apple_Terminal","Apple_Terminal","iTerm.app"] {
            let apple=program=="Apple_Terminal"
            let probe=RelayProbe(), ready=expectation(description:"Startup prompt"), attached=expectation(description:"Attachment state"), parent=expectation(description:"Original shell resumes"), ended=expectation(description:"Login exits")
            var sawReady=false,sawAttached=false,sawParent=false
            probe.onChange={ text in
                if !sawReady && text.contains("AUTO_READY> ") { sawReady=true; ready.fulfill() }
                if !sawAttached && text.contains(apple ? "SESSION_ATTACHED=yes\r\n" : "SESSION_ATTACHED=\r\n") { sawAttached=true; attached.fulfill() }
                if !sawParent && text.contains("OUTER_RESUMED=none\r\n") { sawParent=true; parent.fulfill() }
            }
            probe.onExit={ code in XCTAssertEqual(code,0); ended.fulfill() }
            probe.process.startProcess(executable:"/bin/zsh",args:["-il"],environment:["HOME=\(dir.path)","PATH=/usr/bin:/bin:/usr/sbin:/sbin","TERM=xterm-256color","TERM_PROGRAM=\(program)"],currentDirectory:dir.path)
            await fulfillment(of:[ready],timeout:10)
            probe.send("printf 'SESSION_ATTACHED=%s\\n' \"${NT_SESSION:+yes}\"\r")
            await fulfillment(of:[attached],timeout:5)
            if apple { probe.send("exit\r") }
            await fulfillment(of:[parent],timeout:5)
            probe.send("exit\r"); await fulfillment(of:[ended],timeout:8)
            XCTAssertEqual(probe.text().components(separatedBy:"Neural · local Core ML").count-1,apple ? 1 : 0,"Autostart shows the compact banner once")
            probe.process.terminate()
        }
    }
    func testWrappedVimAndResize() async throws {
        guard FileManager.default.isExecutableFile(atPath:"/usr/bin/vim") else { throw XCTSkip("Vim unavailable") }
        let dir=FileManager.default.temporaryDirectory.appendingPathComponent("NeuralCLI-Vim-"+UUID().uuidString)
        try FileManager.default.createDirectory(at:dir,withIntermediateDirectories:true)
        defer { try? FileManager.default.removeItem(at:dir) }
        try "PS1='VIM_READY> '\n".write(to:dir.appendingPathComponent(".zshrc"),atomically:true,encoding:.utf8)
        let probe=RelayProbe(), ready=expectation(description:"Shell ready"), resized=expectation(description:"Child received resize"), alternate=expectation(description:"Vim alternate screen"), returned=expectation(description:"Vim returned to shell"), ended=expectation(description:"Clean exit")
        var sawReady=false,sawResize=false,sawAlternate=false,sawReturn=false
        probe.onChange={ text in
            if !sawReady && text.contains("VIM_READY> ") { sawReady=true; ready.fulfill() }
            if !sawResize && text.contains("WIN=30 72\r\n") { sawResize=true; resized.fulfill() }
            if !sawAlternate && text.contains("\u{1b}[?1049h") { sawAlternate=true; alternate.fulfill() }
            if !sawReturn, let finish=text.range(of:"\u{1b}[?1049l"), text[finish.upperBound...].contains("VIM_READY> ") { sawReturn=true; returned.fulfill() }
        }
        probe.onExit={ code in XCTAssertEqual(code,0); ended.fulfill() }
        probe.process.startProcess(executable:executable,args:["shell","--shell","/bin/zsh","--private","--no-ai"],environment:["HOME=\(dir.path)","PATH=/usr/bin:/bin","TERM=xterm-256color"],currentDirectory:dir.path)
        defer { probe.process.terminate() }
        await fulfillment(of:[ready],timeout:8)
        var size=winsize(ws_row:30,ws_col:72,ws_xpixel:0,ws_ypixel:0)
        XCTAssertTrue(probe.process.updateWindowSize(&size))
        try await Task.sleep(for:.milliseconds(50))
        probe.send("printf 'WIN=%s\\n' \"$(stty size)\"\r")
        await fulfillment(of:[resized],timeout:5)
        probe.send("vim -Nu NONE -n\r")
        await fulfillment(of:[alternate],timeout:8)
        probe.send("\u{1b}:q!\r")
        await fulfillment(of:[returned],timeout:8)
        probe.send("exit\r"); await fulfillment(of:[ended],timeout:8)
    }
    func testNoAIAndCtrlCAndTermiosRestoration() async throws {
        let dir=FileManager.default.temporaryDirectory.appendingPathComponent("NeuralCLI-Test-"+UUID().uuidString)
        try FileManager.default.createDirectory(at:dir,withIntermediateDirectories:true)
        defer { try? FileManager.default.removeItem(at:dir) }
        try "PS1='NOAI_READY> '\n".write(to:dir.appendingPathComponent(".zshrc"),atomically:true,encoding:.utf8)
        let probe=RelayProbe(), ready=expectation(description:"Ready"), survived=expectation(description:"Ctrl C returned to prompt"), ended=expectation(description:"Exit code propagated")
        var sawReady=false,sawSurvival=false
        probe.onChange={ text in
            if !sawReady && text.contains("NOAI_READY> ") { sawReady=true; ready.fulfill() }
            if !sawSurvival && text.contains("AFTER_INTERRUPT_OK\r\n") { sawSurvival=true; survived.fulfill() }
        }
        probe.onExit={ code in XCTAssertEqual(code,42); ended.fulfill() }
        let quoted="'"+executable.replacingOccurrences(of:"'",with:"'\\''")+"'"
        let script="/bin/stty -g > before-mode; "+quoted+" shell --shell /bin/zsh --no-ai --private; result=$?; /bin/stty -g > after-mode; exit \"$result\""
        probe.process.startProcess(executable:"/bin/sh",args:["-c",script],environment:["HOME=\(dir.path)","PATH=/usr/bin:/bin","TERM=xterm-256color"],currentDirectory:dir.path)
        defer { probe.process.terminate() }
        await fulfillment(of:[ready],timeout:8)
        probe.send("false\rsleep 10\r")
        try await Task.sleep(for:.milliseconds(300))
        probe.send("\u{3}")
        try await Task.sleep(for:.milliseconds(100))
        probe.send("printf 'AFTER_INTERRUPT_OK\\n'\rexit 42\r")
        await fulfillment(of:[survived,ended],timeout:8)
        XCTAssertFalse(probe.text().contains("Neural Assistant"))
        func configuration(_ file:String) throws -> String {
            // Darwin marks PENDIN as transient "retype pending input (state)", not a mode setting.
            try String(contentsOf:dir.appendingPathComponent(file),encoding:.utf8).components(separatedBy:":").map { field in
                guard field.hasPrefix("lflag="), let flags=UInt64(field.dropFirst(6),radix:16) else { return field }
                return "lflag="+String(flags & ~UInt64(PENDIN),radix:16)
            }.joined(separator:":")
        }
        XCTAssertEqual(try configuration("before-mode"),try configuration("after-mode"))
    }
}
