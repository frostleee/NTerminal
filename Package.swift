// swift-tools-version: 6.2
import PackageDescription
let package = Package(name: "NeuralTerminal", platforms: [.macOS(.v15)], products: [
    .executable(name: "neural", targets: ["NeuralCLI"]),
    .library(name: "NeuralCore", targets: ["NeuralCore"]),
    .executable(name: "NeuralBenchmark", targets: ["NeuralBenchmark"])
], dependencies: [.package(url: "https://github.com/migueldeicaza/SwiftTerm.git", revision: "a480ce66166c9d23798580c1d4d845434b97d24a")], targets: [
    .systemLibrary(name: "CSQLite"),
    .target(name: "NeuralCore", dependencies: ["CSQLite"], resources: [.copy("Resources")]),
    .target(name: "NeuralShell", dependencies: ["NeuralCore", "SwiftTerm"]),
    .executableTarget(name: "NeuralCLI", dependencies: ["NeuralShell", "NeuralCore"]),
    .executableTarget(name: "NeuralBenchmark", dependencies: ["NeuralCore"]),
    .testTarget(name: "NeuralCoreTests", dependencies: ["NeuralCore", "SwiftTerm"]),
    .testTarget(name: "NeuralShellTests", dependencies: ["NeuralShell", "NeuralCore", "SwiftTerm", "NeuralCLI"])
], swiftLanguageModes: [.v5])
