# Go error assistance corpus

The Go shard contains 67 training chats, 16 validation chats and 32 test chats. Each chat has an authored command and diagnostic, an English JSON answer, and a group naming the scenario. `eval.jsonl` pairs one scoring record with each test chat in the same order. Sixteen diagnosis IDs have training support.

The cases cover compiler type and scope errors, unused code, syntax and declarations, module resolution and integrity, repository authentication, toolchain and environment failures, runtime panics, bounds and channel errors, data races, failing tests, and cases that need more evidence. Commands and diagnostic names are invented. Module examples use reserved `.invalid` domains. No production logs or user data were used.

## Build and verify

From the repository root run these commands.

```sh
python3 Tools/LLMTraining/specialists/go/prepare.py
python3 Tools/LLMTraining/specialists/go/verify_examples.py
```

The first regenerates the four JSONL files from `corpus.tsv` and checks consistent labels and context flags, disjoint scenario groups, exact diagnostic duplicates, existing Core ML fixture overlap in test, aligned scoring rows and reference answer conformance. The corpus has one authored sample per mechanism group. Related mechanisms still share vocabulary, top-level diagnosis IDs and standard diagnostic phrases. The second command runs reviewed broken and corrected programs for comparable map keys, negative indices and dynamic interface map keys. It uses temporary files and the local Go installation.

Each rubric requires the diagnosis ID and context flag. Every inner concept list supplies alternatives that count toward one required idea. Forbidden patterns flag dangerous advice or common incorrect fixes for review. A text match cannot prove that the answer is semantically correct. Review accepted answers for contradictory claims, negation, unsupported edits, and whether the remedy addresses the diagnostic. Handwritten runtime fixtures validate specific remedies. They do not validate generated model responses.

These are small, synthetic scenarios that represent a closed set of supported diagnosis IDs. Variations across Go releases, platforms and projects need a separate real-world evaluation. Even 32 correct results out of 32 would give a two-sided exact 95% lower confidence bound of about 89.1% under independent sampling.

The prose and programs are independently authored and available under CC0-1.0. The following primary references were used to verify language and tool behavior.

- [The Go programming language specification](https://go.dev/ref/spec)
- [Go modules reference](https://go.dev/ref/mod)
- [Go command documentation](https://pkg.go.dev/cmd/go)
- [Go data race detector](https://go.dev/doc/articles/race_detector)
