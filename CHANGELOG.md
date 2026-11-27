# Changelog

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
