import XCTest
@testable import NeuralCore

final class LanguageRecommendationTests: XCTestCase {
    func testEvidenceBasedRecommendationsForRequestedLanguages() async throws {
        let fixtures = [
            ("go run main.go", "panic: runtime error: index out of range [4] with length 2", "Go bounds panic", "boundary"),
            ("go test -race ./...", "WARNING: DATA RACE", "Go data race", "synchronize"),
            ("php worker.php", "PHP Fatal error: Uncaught TypeError: save(): Argument #1 ($count) must be of type int, string given", "PHP type mismatch", "expected int, got string"),
            ("php worker.php", "PHP Fatal error: Uncaught Error: Call to undefined function send_invoice()", "PHP undefined function", "send_invoice"),
            ("php -l worker.php", "Parse error: Unclosed '{' in Command line code on line 1", "PHP syntax failure", "Unclosed"),
            ("psql -d app", "ERROR: duplicate key value violates unique constraint \"orders_number_key\"", "SQL unique constraint violation", "orders_number_key"),
            ("mysql app", "ERROR 1146 (42S02): Table app.orders doesn't exist", "SQL table or relation missing", "absent"),
            ("sqlite3 app.db", "Parse error: no such table: invoices", "SQL table or relation missing", "invoices"),
            ("php worker.php", "SQLSTATE[23503]: Foreign key violation", "SQL foreign key violation", "23503"),
            ("bash deploy.sh", "deploy.sh: line 4: REGION: unbound variable", "Bash required variable unset", "REGION"),
            ("sh deploy.sh", "deploy.sh: 4: REGION: parameter not set", "POSIX sh required variable unset", "REGION"),
            ("sh check.sh", "check.sh: 2: [[: not found", "Bash-specific syntax under sh", "Bash"),
            ("bash build.sh", "build.sh: line 2: syntax error near unexpected token `fi'", "Bash syntax error", "build.sh:2"),
            ("/bin/sh run.sh", "run.sh: 9: Syntax error: end of file unexpected (expecting fi)", "POSIX sh syntax error", "run.sh:9")
        ]
        let knowledge = KnowledgeBase()
        for (command, output, title, detail) in fixtures {
            let record = CommandRecord(command:command,directory:"/tmp",exitCode:1,output:output)
            let entries = try await knowledge.retrieve(record,category:"unknown",context:ProjectContext(directory:"/tmp"),provider:nil)
            let first = try XCTUnwrap(entries.first, command + " " + output)
            XCTAssertEqual(first.title, title, output)
            XCTAssertTrue(first.explanation.contains(detail) || first.fixes.joined().contains(detail), first.explanation)
            XCTAssertTrue(first.diagnostics.isEmpty, "Do not invent executable fixes for source, SQL or shell errors.")
        }
    }

    func testModelCategoryAloneDoesNotInventARecommendation() async throws {
        for command in ["go build", "php main.php", "psql app", "bash run.sh", "sh run.sh"] {
            let record = CommandRecord(command:command,directory:"/tmp",exitCode:1,output:"unfamiliar opaque failure ZX81")
            let entries = try await KnowledgeBase().retrieve(record,category:"syntax",context:ProjectContext(directory:"/tmp"),provider:nil)
            XCTAssertTrue(entries.isEmpty,command)
        }
    }

    func testNativeCoreMLExpandedLabels() async throws {
        let provider = CoreMLProvider()
        let fixtures = [
            ("cannot use \"hello\" (untyped string constant) as int value in variable declaration", "type-mismatch"),
            ("PHP Fatal error: Uncaught TypeError: save(): Argument #1 ($count) must be of type int, string given", "type-mismatch"),
            ("ERROR: duplicate key value violates unique constraint \"users_email_key\"", "constraint-violation"),
            ("deploy.sh: line 4: REGION: unbound variable", "environment"),
            ("run.sh: 2: Bad substitution", "shell-portability"),
            ("WARNING: DATA RACE", "data-race")
        ]
        for (text, expected) in fixtures {
            let result = try await provider.classify(text,kind:.error)
            XCTAssertEqual(result.label,expected,text)
            XCTAssertTrue(result.backend.contains("Core ML"))
        }
    }

    func testCoreMLMatchesFrozenPythonTestPredictions() async throws {
        struct Prediction: Decodable { let text: String; let predicted: String; let confidence: Double }
        struct Split: Decodable { let predictions: [Prediction] }
        struct Report: Decodable { let test: Split }
        let root = URL(fileURLWithPath:#filePath).deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
        let reportURL = root.appendingPathComponent("Tools/ModelTraining/evaluation.json")
        let reports = try JSONDecoder().decode([String:Report].self,from:Data(contentsOf:reportURL))
        let provider = CoreMLProvider()
        for kind in [ModelKind.command, .error, .intent, .risk] {
            for fixture in try XCTUnwrap(reports[kind.rawValue]).test.predictions {
                let result = try await provider.classify(fixture.text,kind:kind)
                XCTAssertEqual(result.label,fixture.predicted,kind.rawValue + ": " + fixture.text)
                XCTAssertEqual(result.confidence,fixture.confidence,accuracy:0.0001,fixture.text)
            }
        }
    }

    func testOldHistoryEmbeddingsAreRecomputedWithoutDeletingRecords() async throws {
        let provider = CoreMLProvider()
        var old = CommandRecord(command:"docker compose up",directory:"/tmp")
        old.embedding = Array(repeating:0.1,count:64)
        old.embeddingVersion = "older-model"
        let data = try JSONEncoder().encode(old)
        var legacy = try XCTUnwrap(JSONSerialization.jsonObject(with:data) as? [String:Any])
        legacy.removeValue(forKey:"embeddingVersion")
        let decoded = try JSONDecoder().decode(CommandRecord.self,from:JSONSerialization.data(withJSONObject:legacy))
        XCTAssertNil(decoded.embeddingVersion, "Existing history JSON must remain readable.")
        let expected = try await provider.embedding(old.command)
        for record in [old, decoded] {
            let results = try await SemanticHistory.search(query:"docker compose up",records:[record],provider:provider)
            let result = try XCTUnwrap(results.first)
            XCTAssertEqual(result.id, record.id)
            let version = try await provider.version()
            XCTAssertEqual(result.embeddingVersion,version)
            XCTAssertEqual(result.embedding,expected)
        }
    }
}
