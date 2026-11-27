# Apple Neural Engine

Core ML configurations `.cpuOnly`, `.cpuAndGPU`, `.cpuAndNeuralEngine` and `.all` are selectable with `neural shell --compute …` and exercised by `neural benchmark`. A non-CPU load failure retries CPU. Core ML is free to partition operations or choose CPU even when ANE is allowed.

The CLI monitor queries the public `MLComputePlan.load(contentsOf:configuration:)` API for loaded models. For each neural-network layer `neural monitor` displays supported devices and the preferred device. Missing/failed plans explicitly display Unavailable. This is planning information, not a trace of every executed operation or a utilization measurement.

The benchmark JSON below predates the Go/PHP/SQL/Bash/SH retraining and describes the previous model weights. New-model quality is recorded separately in [ML_MODELS.md](ML_MODELS.md); no new hardware timing or utilization claim is made.

On the tested M1 Pro, the plan reported CPU/GPU/ANE support for the compact network layers. The classifiers preferred CPU in all four tested configurations. The embedding projection preferred ANE in `.cpuAndNeuralEngine` and `.all`, and CPU in CPU-only/CPU+GPU configurations. See raw [benchmark results](Tools/benchmark-results.json).

**ANE utilization is Unavailable.** No percentage, throughput attribution or claim of complete ANE execution is made. No private APIs, root access or power-counter tools are used. MLX is not used and would not itself provide direct ANE execution.

For this model size, the measured CPU embedding prediction was faster than the configuration permitting ANE, so CPU-only is the shipped default. Users can select another configuration or run `neural benchmark`. Re-evaluate with larger models and representative workloads before changing the default.

Load time includes Core ML compilation/loading. Prediction samples exclude text normalization, feature extraction, knowledge retrieval and UI rendering. The former GUI process-memory/thermal dashboard was removed; `neural monitor` reports session model metrics and device plans. Terminal.app has its own independent process; its memory is not included in the CLI model timings.

Profile the `local.NeuralTerminal` / `Inference` signpost category in Instruments to inspect application-level inference intervals. Device-plan results still require independent profiling to establish actual hardware execution over time.

References: [Apple MLComputePlan](https://developer.apple.com/documentation/coreml/mlcomputeplan-85vdw), [Apple model performance analysis](https://developer.apple.com/documentation/coreml/analyzing-a-core-ml-model-s-performance-in-xcode).
