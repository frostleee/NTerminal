import Foundation
import NeuralCore
@main struct NeuralBenchmark {
    static func main() async throws {
        let rows = try await Benchmark.run()
        let encoder=JSONEncoder(); encoder.outputFormatting=[.prettyPrinted,.sortedKeys]
        let data=try encoder.encode(rows)
        if CommandLine.arguments.count>1 { try data.write(to:URL(fileURLWithPath:CommandLine.arguments[1])) }
        else { print(String(decoding:data,as:UTF8.self)) }
    }
}
