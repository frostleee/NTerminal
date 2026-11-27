# Reproduce the packaged models

The shipped models are ordinary Core ML neural-network protobuf files. Runtime inference uses Apple's native Core ML, not Python. Python is needed only to regenerate weights. No pretrained weights or external datasets are downloaded.

```sh
python3 -m venv .venv
.venv/bin/pip install -r Tools/ModelTraining/requirements.txt
.venv/bin/python Tools/ModelTraining/build_corpus.py
.venv/bin/python Tools/ModelTraining/train_classifier.py
.venv/bin/python Tools/ModelTraining/convert_to_coreml.py
.venv/bin/python Tools/ModelTraining/evaluate.py
.venv/bin/python Tools/ModelTraining/evaluate_embeddings.py
swift test
```

The recorded environment was CPython 3.15, numpy 2.5.5 and coremltools 9.0. On this Python version coremltools has no native prediction extension; protobuf export succeeds and prediction/compilation is verified by Swift integration tests on the actual Mac. Use a supported older Python version if you need Python-side Core ML prediction. Do not interpret Python proxy warnings as native Swift inference results.

## Corpus and splits

`build_corpus.py` contains original CC0-1.0 synthetic command, error, intent and risk sentences and 105 individually authored knowledge entries. Each JSON dataset row is `{ "text": "...", "label": "...", "group": "kind/label/example" }`. The last two distinct authored examples in each class become validation and test respectively. Training never reads either held-out split. Validation selects a confidence threshold; test is evaluated only after training/threshold selection.

Vocabulary/IDF are fitted to training text plus the shipped knowledge corpus. LSA learns 64 dimensions from grouped training concepts and knowledge documents. Therefore this is closed-knowledge-base evaluation, not unseen-technology generalization. Exact text is disjoint across splits, but related error phrases remain intentionally similar; these are not independent production samples. The tiny per-class validation and test counts give unstable estimates.

Classifiers train L2-regularized softmax regression with 1,800 full-batch gradient updates. The numerical implementation and sorted vocabulary are deterministic; seed 42 is recorded, although initialization is zero rather than random. SVD has a stable sign convention but may differ slightly across BLAS/platform versions. `weights.npz`, `metadata.json`, `evaluation.json`, `embedding-evaluation.json` and the Core ML protobuf files are committed artifacts.

## Outputs and verification

- `evaluation.json`: per-model validation/test accuracy, coverage after abstention, accepted accuracy, confidence and predictions.
- `embedding-evaluation.json`: eight separate retrieval query fixtures against eight command candidates. This includes a known disk-usage retrieval failure; do not tune against this report and continue calling it held-out evidence.
- Core ML files: learned inner-product layer and rank-aware SoftmaxND for classifiers; learned projection for embedding. Metadata records vocabulary, IDF, labels, thresholds, dimensions and a version fingerprint.
- Native tests check real model loading, classifier predictions/Unknown, embedding similarity, missing/disabled models and all four compute configurations.

To add knowledge, edit authored entries, regenerate the JSON and inspect each source, template and applicability. The NeuralCore import API accepts up to 500 records/2 MB and validates diagnostics before merging; the current CLI does not expose an import command. Rebuild/re-evaluate embeddings after changing the vocabulary or weights. History currently needs a manual clear/rebuild after semantic embedding changes; automatic version migration is pending.
