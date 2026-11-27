# ML models

Packaged model version: `167306dc2af0ac62`. Vocabulary: 832 binary TF-IDF features; L2 normalization uses Accelerate at runtime.

Four L2-regularized learned softmax classifiers and a 64-dimensional corpus-trained LSA embedding projection execute through real Core ML. Total raw protobuf weights are under 400 KB. No regex is presented as machine learning. Regex/literal evidence and deterministic security rules are documented separately.

## Classifier evaluation

Authored synthetic data only. Each class has eight training, one validation and one test example. Threshold selection uses validation; the following is the untouched test split. “Accepted accuracy” excludes abstentions, while “raw accuracy” is argmax accuracy before abstention. Confidence is a softmax score, not a calibrated probability.

| Model | Train | Test | Threshold | Raw accuracy | Coverage | Accepted accuracy |
|---|---:|---:|---:|---:|---:|---:|
| command | 88 | 11 | 0.35 | 72.7% | 72.7% | 87.5% |
| error | 120 | 15 | 0.35 | 86.7% | 66.7% | 100.0% |
| intent | 88 | 11 | 0.35 | 81.8% | 90.9% | 80.0% |
| risk | 40 | 5 | 0.45 | 80.0% | 60.0% | 100.0% |

The datasets are small, synthetic and strongly correlated by class. These percentages do not establish production readiness or open-world accuracy. Per-example predictions and validation data are in [evaluation.json](Tools/ModelTraining/evaluation.json). The risk classifier is supplementary; deterministic assessment remains authoritative.

## Embedding evaluation

[Eight retrieval fixtures](Tools/ModelTraining/embedding-evaluation.json) against eight candidate commands give top-1 7/8 (87.5%) and MRR 0.890625. The “disk usage folder” query ranks its relevant command last: this is a known limitation, not hidden behind the aggregate score. This small fixture is illustrative, not an external benchmark. Russian coverage is narrow and task-specific.

## Loading and failure behavior

Models are compiled and loaded lazily in a serial actor. Disabled/missing/invalid models return typed failures; the analysis pipeline still allows the terminal to run and uses evidence-based knowledge retrieval where possible. Classifier uncertainty yields Unknown. Embedding failure yields no fabricated vector. A CPU retry is attempted after a non-CPU load failure. Four requested configurations are tested; lack of forced CPU fallback on this machine is not proof that every future device will support ANE.

## Reproduction and licensing

See [training instructions](Tools/ModelTraining/README.md). The original synthetic data, knowledge text and learned weights are dedicated under CC0-1.0; source documentation links are references, not scraped training text. SwiftTerm is MIT. No external pretrained model or third-party dataset is redistributed.

Adding a model requires maintaining feature/tokenizer equivalence, labels/dimensions, confidence behavior, license provenance, Core ML validation and native tests. Re-evaluate semantic history after retraining; automatic embedding-version migration remains future work.
