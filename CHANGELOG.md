# Changelog

## 0.2.0 — 2026-11-28

### Added

- Go, PHP and SQL assistant card images in both READMEs, rendered from real colored CLI output.
- Optional local LLM research workspace for PHP, Go, Bash, POSIX sh, npm, Node.js and JavaScript: authored datasets, pinned model/dependency versions, QLoRA training, split audits, evaluator tests, raw outputs and specialist reviews.
- Results from seven locally trained Qwen2.5-Coder-1.5B adapters: exact diagnosis accuracy ranges from 26.7% to 93.3% on small synthetic holdouts. The 99% diagnosis-plus-safe-advice target was not met; repair correctness and safety are not certified.

### Release scope

- CLI version updated to 0.2.0; the bundled Core ML models and runtime assistance behavior are unchanged from 0.1.0. Experimental LLM adapters are not connected to the application or redistributed in release ZIPs.
- Binary archives include README image assets. Training dependencies remain optional; normal operation stays offline and recommendations are never executed automatically.

## 0.1.0 — 2026-11-28

### Added

- Retrained Core ML models and expanded authored datasets/recommendations for Go, PHP, SQL, Bash and POSIX sh; reproducible split auditing and baseline quality reports.
- PHP/SQL/shell diagnostic details and database/shell command recognition.
- Embedding version checks that recompute old-history vectors on search without deleting records.
- Concrete Go compiler error explanations for incompatible types, undefined names,
  unused variables/imports and syntax errors, including the reported file and line.
  Details come from the first source diagnostic in compiler output; source files
  are not read or edited, and suggestions are never executed automatically.
- Regression coverage for Go diagnostics, fallback behavior and rendered cards.

### Fixed

- Plain `go version` is classified as `read-only`. Commands that run project code,
  additional flags and compound shell expressions retain conservative risk checks.
- Concrete source-level Go errors no longer suggest `go version` as a diagnostic.
