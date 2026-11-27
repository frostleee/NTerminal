# ML models

Packaged model version: `0a591b5313fcddb3`. Vocabulary: 1244 binary TF-IDF features, normalized with Accelerate at runtime. Four L2-regularized softmax classifiers and a 64-dimensional learned LSA projection run through real Core ML. The five raw model files total 588,937 bytes.

## Current evaluation

Original authored CC0-1.0 synthetic data only. No pretrained model, collected user history or external training dataset is included. The error classifier has 24 classes, including type mismatch, undefined symbols, unused code, runtime panic, data races, failed tests, SQL constraints/transactions and shell portability. Command recognition includes Go, PHP, database clients and shell invocations.

Thresholds are selected using validation only, with a 90% accepted-accuracy target where achievable. Test text never fits vocabulary, IDF, weights or thresholds. Coverage counts predictions other than Unknown; accepted accuracy excludes those abstentions. Raw accuracy uses argmax before abstention. Softmax scores are not calibrated probabilities.

| Model | Train | Validation | Test | Threshold | Raw accuracy | Coverage | Accepted accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| command | 117 | 20 | 21 | 0.25 | 85.7% | 85.7% | 94.4% |
| error | 327 | 60 | 60 | 0.25 | 91.7% | 78.3% | 95.7% |
| intent | 88 | 11 | 11 | 0.65 | 90.9% | 63.6% | 100.0% |
| risk | 40 | 5 | 5 | 0.45 | 80.0% | 60.0% | 100.0% |

On the same expanded error test set, the previous model gives 66.7% coarse-category accuracy and the new model gives 91.7%. This maps new classes to their old parent categories; raw baseline accuracy is lower partly because the old model cannot output new labels. See the full [quality report](Tools/ModelTraining/QUALITY.md), [per-example predictions](Tools/ModelTraining/evaluation.json) and [baseline comparison](Tools/ModelTraining/language-evaluation.json).

These estimates are small, synthetic, closed-knowledge-base measurements. SH has only two held-out examples; unused-code has no independently held-out template after duplicate grouping. Intent coverage is lower than the baseline under the stricter abstention target. Do not interpret successful smoke tests as unseen-error accuracy.

## Learned and deterministic components

The classifiers learn error/command categories; LSA learns retrieval features. Literal evidence selects authored recommendations. Deterministic Go/PHP/SQL/Bash/SH parsers add names, types, SQLSTATE or source locations when actually present. Model category alone does not invent a recommendation. No regex is presented as a learned model, no source file is read to generate a fix, and suggestions are never executed automatically.

## Embeddings and history

The existing eight-query retrieval fixture remains 7/8 top-1 (87.5%); its known disk-usage failure remains visible in [embedding-evaluation.json](Tools/ModelTraining/embedding-evaluation.json). It is an illustrative regression fixture, not a new external benchmark.

History records now include an optional embedding model version. Old JSON remains readable. Semantic search recomputes vectors from redacted command text when their version differs or is missing; it does not delete history. Recomputed search results are not automatically persisted, so old stored vectors can add work to subsequent searches.

## Runtime verification and limitations

Native Swift tests load the exported Core ML files and compare every frozen test prediction/confidence to Python, within 0.0001. They also exercise Unknown, missing/disabled models, all four compute configurations, PTY behavior and old-history compatibility. Real Go, SQLite, Bash, SH and containerized PHP fixtures are recorded separately in [runtime-evaluation.json](Tools/ModelTraining/runtime-evaluation.json).

Existing benchmark JSON predates this retraining. It is historical evidence for the previous weights, not fresh latency or ANE evidence for the new model. Models load lazily; a non-CPU load failure retries CPU, and unavailable measurements remain Unavailable.

See [reproduction instructions](Tools/ModelTraining/README.md). Data/knowledge/weights are CC0-1.0; code is MIT. Automatic source editing, SQL execution and recommendation execution are not part of this feature.
