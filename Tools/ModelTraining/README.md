# Reproduce the packaged models

Runtime inference uses native Apple Core ML. Python regenerates the small learned
softmax classifiers and LSA projection; no pretrained weights or external dataset
are downloaded. The authored synthetic data, knowledge and weights are CC0-1.0.

```sh
python3 -m venv .venv
.venv/bin/pip install -r Tools/ModelTraining/requirements.txt
.venv/bin/python Tools/ModelTraining/build_corpus.py
.venv/bin/python Tools/ModelTraining/dataset_audit.py
.venv/bin/python Tools/ModelTraining/test_dataset_audit.py
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python Tools/ModelTraining/train_classifier.py
.venv/bin/python Tools/ModelTraining/convert_to_coreml.py
.venv/bin/python Tools/ModelTraining/evaluate.py --baseline-ref v0.0.1
.venv/bin/python Tools/ModelTraining/evaluate_embeddings.py
swift test --build-system native
bash Tools/build-cli.sh release
.venv/bin/python Tools/ModelTraining/smoke_languages.py --php-image php:8.4-cli
```

`--baseline-ref` reads the previous metadata, weights and training counts from a
local Git ref. It performs no network request or history change. Omit that option
when working outside a Git checkout; `evaluation.json` is still regenerated.
An explicit `--baseline /path/to/snapshot` alternative accepts metadata.json,
weights.npz and a datasets/ directory. The saved baseline comparison remains an
historical report unless it is regenerated for the current model version.

The recorded environment is CPython 3.15, numpy 2.5.5 and coremltools 9.0. This
coremltools/Python combination lacks a native Python prediction proxy; protobuf
export works, and real compilation/prediction is checked in Swift. Native Core ML
predictions, not Python proxy availability, establish the exported model's behavior.

## Data, split integrity and leakage limits

- `build_corpus.py`: original general command/error/intent/risk fixtures.
- `language_corpus.py`: authored Go/PHP/SQL/Bash/SH diagnostics, commands and negative
  controls. No shell history, production logs, secrets or scraped training prose.
- `language_knowledge.py`: additional advice and official documentation links;
  the combined knowledge base contains 149 entries.
- `dataset_audit.py`: exact text and group separation, label support and a bounded
  canonical-template audit. Source paths, variable/function names and constant
  values do not by themselves make a new held-out scenario. Meaningful type names
  and reserved syntax tokens remain distinct. Duplicate groups move to the earliest
  assigned split before training. This intentionally reduces validation/test size.

Rows contain `text`, `label`, `group` and optionally `technology`/`provenance`.
Split labels are assigned from authored scenarios before fitting. The language
examples begin with six train/two validation/two test scenarios per family; grouping
can move related forms together and final counts differ. No duplicate text is
counted twice within a split. The audit's heuristic normalization is not proof of
independent projects or full open-world generalization. Some classes, notably
unused-code, have no held-out template after grouping.

Vocabulary and IDF fit training text plus the shipped knowledge corpus. LSA fits
training concepts and that knowledge. Evaluation is therefore **closed knowledge
base**, not unseen-technology evaluation. Thresholds use validation only, with a
90% accepted-accuracy target where achievable. `train_classifier.py` does not
read test text: `evaluate.py` evaluates the frozen exported weights afterward.
No hyperparameter is chosen from test results. Unknown/abstention is reported
separately from accepted predictions; a softmax score is not a calibrated probability.

Class-balanced L2 softmax uses 2,400 full-batch updates, learning rate 2.0 and L2
0.0001. Initialization is zero; seed 42 is recorded for provenance. The sorted
vocabulary, split audit and numerical procedure are deterministic. SVD uses a
stable sign convention; BLAS/platform changes can still introduce numeric variation.
The version fingerprint includes training/knowledge provenance and all learned
arrays, so classifier changes also change the model version.

## Verification and outputs

- `dataset-audit.json`: split/group/technology counts and separation checks.
- `weights.npz`, `metadata.json`, five `.mlmodel` files: committed learned artifacts.
- `evaluation.json`: validation/test predictions, raw accuracy, coverage, accepted
  accuracy, post-abstention macro-F1, confusion counts and technology breakdowns.
- `language-evaluation.json`: same expanded test set for the baseline and new weights.
  New labels cannot be emitted by the old model; coarse accuracy maps new labels to
  old parent categories. Baseline training counts remain the old counts.
- `embedding-evaluation.json`: the existing eight-query regression fixture, including
  the known disk-usage failure. It was not used to tune the new projection.
- `runtime-evaluation.json`: real Go/SQLite/Bash/SH and optional PHP smoke fixtures;
  these are known integration examples, not additional held-out accuracy evidence.
- [QUALITY.md](QUALITY.md): readable results and explicit limitations.

Native Swift tests compare **every** frozen test label/confidence with actual Core
ML inference (tolerance 0.0001), plus loading, Unknown, missing/disabled models,
all four compute configurations, recommendation evidence, old-history compatibility
and PTY behavior. `smoke_languages.py` uses temporary authored files, an in-memory
SQLite database and an already available PHP CLI or local Docker image with
network disabled. It never modifies a project or connects to a user's database.
PHP images are not downloaded by this script; install/select one explicitly when
needed. Models and the local assistant do not require Docker at runtime.

Review new advice for applicability and literal evidence. Classifier labels alone
must not invent a recommendation. Output-derived strings are display content,
never commands to execute. Source files are not read to generate a fix.

After a model update, history records whose embedding version is absent/different
are re-embedded during semantic search. Old history remains readable and is not
deleted. Recomputed search vectors are currently not persisted automatically, so
searching old records can require repeated work. Benchmarks in `Tools/` predate this
retraining; no new latency or ANE utilization claim is made here.
