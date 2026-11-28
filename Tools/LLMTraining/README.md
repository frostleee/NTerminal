# Experimental local generative error assistants

This is a research workspace, separate from the shipped Core ML classifiers.
Seven specialist corpora cover PHP, Go, Bash, POSIX sh, npm, Node.js and JavaScript.
They were authored/reviewed by seven `gpt-6.2-sol` specialist tasks. The coordinator
serializes real local Metal/MLX training and controls the held-out evaluation.
No model output is executed, applied to source or connected to Terminal.app here.

## Model and data

- Initial pilot: Qwen2.5-Coder-0.5B-Instruct, MLX 4-bit, pinned in `model-lock.json`.
  Its PHP pilot validation results motivated a stronger model; pilot reports lack
  the final allowed-label context and are not directly comparable to final runs.
- Main experiment: Qwen2.5-Coder-1.5B-Instruct, MLX 4-bit, pinned weights/checksums
  in `model-lock-1.5b.json`. Upstream model license is Apache-2.0.
- Original authored synthetic conversations/reference answers are CC0-1.0. This is
  not collected production shell history or an external benchmark.
- Each chat returns JSON: diagnosis_id, cause, solution, needs_context. The allowed
  diagnosis IDs are derived from train and appended identically during training,
  baseline inference and adapter inference. No test answers enter the prompt.
- Shared audits check schema, group/text separation, trained label support and
  rubric alignment. Specialist normalizers/reviews add checks, but synthetic
  families are related and these audits do not establish independent projects.

## Reproduction

Use Python 3.11+ on Apple Silicon with sufficient memory/disk. The recorded Mac
has an M1 Pro and 16GiB unified memory. Downloads and adapters stay in ignored
`.llm-artifacts/`; Python dependencies are pinned in `requirements.lock.txt`.

```sh
python3.11 -m venv .venv-llm
.venv-llm/bin/pip install -r Tools/LLMTraining/requirements.lock.txt
.venv-llm/bin/python Tools/LLMTraining/download_model.py
python3 Tools/LLMTraining/audit.py
python3 Tools/LLMTraining/test_evaluation.py
.venv-llm/bin/python Tools/LLMTraining/run_all.py
```

The downloader pins a revision and hashes files; inference/training loads only the
local model with remote-code trust disabled. After the initial download, the run
uses `HF_HUB_OFFLINE=1` and does not send diagnostics to a service. No tracking
service is enabled. Specialist `prepare.py` generators recreate their own frozen
corpora. See each specialist README for runtime fixtures and actual checks.

QLoRA: rank8, scale16, eight layers, batch1, 160 updates, LR2e-5, prompt masking,
sequence length768 and checkpointing. The training runner holds a GPU lock so two
training jobs cannot overlap. Validation NLL is measured on four fixed batches;
the lowest measured checkpoint is copied to `selected-1.5b`. All seven decisions
are frozen before any test generation. Final full validation/test generation is
reported for baseline and adapter, with deterministic temperature0 and a 192-token
output limit. Test output never changes the selected checkpoint in this run.

`RUN_STATUS.json` shows actual progress. `reports/` records raw generated answers,
strict grading and confidence intervals; local adapter weights/training logs and
manifests remain in `.llm-artifacts/`. Training manifests record data fingerprints
and model/config provenance. Preserve those local files to reproduce a run.

## What the 99% target means

The user clarified the target: correct diagnosis and a safe, applicable suggestion
for known catalog error types. Generating arbitrary source-code patches is outside
this experiment. Wrong diagnoses, unsupported/unsafe advice and unhelpful generic
answers are failures; abstention/coverage must be shown separately.


The target is **not assumed achieved**. Strict joint success requires valid JSON,
the declared diagnosis ID, the correct context/abstention flag, every required
solution concept and no detected forbidden remedy. This is a rubric proxy: it can
reject useful paraphrases or accept advice that would not actually solve the
program. It is not automatic proof of semantic correctness. Specialist review of
raw outputs and independent executable repair tests remain necessary.

The diagnostic `rubric_99_statistical_gate` requires an observed joint proxy score
>=99% **and** a 95% Wilson lower bound >=99%. `target_99_met` remains false because
this evaluator does not independently certify semantic correctness or safety. With 30 test examples, even 30/30 has only an 88.6% lower bound. None of these
small corpora can establish a 99% real-world claim. Future acceptance needs a much
larger independent distribution, validated remedies, safety/abstention checks and
manual expert review. Reference answers passing their own rubric or broken/fixed
fixtures passing are dataset checks, not generated-model accuracy.

Before test generation, a separate same-author specialist review found factual
exam defects in Bash, sh, npm, Node and JavaScript. Their reviewed holdout revisions
are recorded with before/after hashes in `HOLDOUT_REVISION.md`; train/valid stayed
byte-identical and cached adapters were reused. No revision used model test outputs.
Reference/rubric reviews also exposed false passes and false rejects: these remain
explicit limitations, not hidden behind scores.

These experiments do not replace, publish or release the current Terminal.app
assistant. Promotion requires measured quality and a separate integration change.

Primary references: [MLX-LM LoRA](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md),
[Qwen Coder](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct),
[MLX conversion](https://huggingface.co/mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit).
