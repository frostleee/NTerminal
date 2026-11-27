import XCTest
@testable import NeuralCore

final class GoDiagnosticTests: XCTestCase {
    func retrieve(_ output: String, command: String = "go run main.go", exitCode: Int = 1) async throws -> [KnowledgeEntry] {
        let record = CommandRecord(command: command, directory: "/tmp", exitCode: exitCode, output: output)
        return try await KnowledgeBase().retrieve(record, category: "unknown", context: ProjectContext(directory: "/tmp"), provider: nil)
    }

    func testStringAssignedToIntFromCompilerOutput() async throws {
        let entries = try await retrieve("# command-line-arguments\n/tmp/demo/main.go:2:31: cannot use \"hello\" (untyped string constant) as int value in variable declaration\n")
        let first = try XCTUnwrap(entries.first)
        XCTAssertEqual(first.id, "go-003")
        XCTAssertEqual(first.explanation, "Cannot use \"hello\": expected int, got string. Location: /tmp/demo/main.go:2:31.")
        XCTAssertTrue(first.fixes[0].contains("declared type to string"))
        XCTAssertTrue(first.diagnostics.isEmpty)
        XCTAssertFalse(first.explanation.contains("count"), "The compiler did not name the variable.")
        XCTAssertEqual(entries.filter { $0.id == "go-003" }.count, 1)
    }

    func testTypedValueAndArgumentContext() async throws {
        let entries = try await retrieve("main.go:8:10: cannot use value (variable of type string) as int value in argument to calculate")
        let first = try XCTUnwrap(entries.first)
        XCTAssertTrue(first.explanation.contains("expected int, got string"))
        XCTAssertTrue(first.fixes[0].contains("argument to calculate"))
        XCTAssertFalse(first.fixes[0].contains("variable's declared type"))
        let constants = try await retrieve("main.go:2:10: cannot use 42 (untyped int constant) as string value in variable declaration")
        XCTAssertTrue(constants.first?.explanation.contains("expected string, got int") == true)
        XCTAssertTrue(constants.first?.fixes.first?.contains("declared type to int") == true)
    }

    func testUndefinedUnusedAndSyntaxDiagnostics() async throws {
        let cases = [
            ("undefined: unknownValue", "go-003", "`unknownValue` is not defined", "spelling and scope"),
            ("declared and not used: count", "go-019", "`count` is declared but never used", "remove its declaration"),
            ("count declared and not used", "go-019", "`count` is declared but never used", "remove its declaration"),
            ("\"fmt\" imported and not used", "go-019", "import \"fmt\" is not used", "remove this import"),
            ("syntax error: unexpected }, expected expression", "go-004", "unexpected }, expected expression", "reported location")
        ]
        for (message, id, detail, fix) in cases {
            let entries = try await retrieve("main.go:4:7: " + message)
            let first = try XCTUnwrap(entries.first, message)
            XCTAssertEqual(first.id, id, message)
            XCTAssertTrue(first.explanation.contains(detail), first.explanation)
            XCTAssertTrue(first.explanation.contains("main.go:4:7"))
            XCTAssertTrue(first.fixes[0].contains(fix), first.fixes[0])
            XCTAssertTrue(first.diagnostics.isEmpty)
        }
    }

    func testFirstDiagnosticWinsAndColumnIsOptional() async throws {
        let entries = try await retrieve("main.go:3: undefined: firstName\nother.go:9:1: cannot use x (type string) as int value in assignment")
        XCTAssertTrue(entries.first?.explanation.contains("`firstName`") == true)
        XCTAssertTrue(entries.first?.explanation.contains("main.go:3.") == true)
        XCTAssertFalse(entries.first?.explanation.contains("other.go") == true)
    }

    func testUnrecognizedOutputKeepsFallbackAndOtherToolsAreNotRewritten() async throws {
        let knowledge = try await KnowledgeBase().all()
        for (command, output, exitCode) in [
            ("python3 main.py", "main.go:2:3: undefined: x", 1),
            ("ssh host go build", "main.go:2:3: undefined: x", 1),
            ("go run main.go", "main.go:2:3: undefined: x", 0),
            ("go run main.go", "undefined: x", 1),
            ("go run main.go", "main.go:2:3: unsupported error\nmain.go:3:3: undefined: x", 1)
        ] {
            let record = CommandRecord(command: command, directory: "/tmp", exitCode: exitCode, output: output)
            XCTAssertNil(GoCompilerDiagnostic.refine(record, entries: knowledge), command + " " + output)
        }
        let entries = try await retrieve("main.go:2:3: cannot use an unfamiliar diagnostic format")
        XCTAssertEqual(entries.first?.explanation, knowledge.first { $0.id == "go-003" }?.explanation)
    }

    func testGoVersionRiskDoesNotAllowProjectExecutionOrShellOperators() {
        for command in ["go version", "/usr/local/go/bin/go version"] {
            XCTAssertEqual(SecurityEngine.assess(command).level, .readOnly, command)
        }
        for command in ["go run main.go", "go test ./...", "go generate ./...", "go version -m ./program", "go version && rm file", "go version $(touch marker)", "go version\nrm file"] {
            XCTAssertNotEqual(SecurityEngine.assess(command).level, .readOnly, command)
        }
        XCTAssertEqual(SecurityEngine.assess("go version > version.txt").level, .modification)
    }
}
