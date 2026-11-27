# Language model quality — 0.1.0

Evaluation date: 2026-11-28. Model version: `0a591b5313fcddb3`.
Original authored synthetic fixtures only; **not production accuracy evidence**.
No new tag or release is created by training or evaluation.

## Data and model

The vocabulary grows from 832 to 1244 features. The error classifier
grows from 15 to 24 classes, and the knowledge base from 105 to 149 entries.
New advice covers Go, PHP, SQL clients (PostgreSQL/MySQL/SQLite), Bash and POSIX sh.
All four classifiers and the 64-dimensional LSA projection were retrained/exported.

| Model | Train | Validation | Test |
|---|---:|---:|---:|
| command | 117 | 20 | 21 |
| error | 327 | 60 | 60 |
| intent | 88 | 11 | 11 |
| risk | 40 | 5 | 5 |

Exact texts, canonical groups and labels pass the dataset audit. Canonicalization
was tightened for PHP callable names before the final reports; simple name changes
are grouped together. Vocabulary/IDF include authored knowledge documents, so this
is a closed-knowledge-base test. Thresholds were selected on validation, never test.
Training parameters were not selected using test results. The bounded template
audit is not a guarantee of independent real-world projects.

## Same-test-set comparison

The previous model is read from `v0.0.1`, version `167306dc2af0ac62`.
On the same 60 error test examples:

| Metric | Previous model | New model |
|---|---:|---:|
| Raw exact-label accuracy | 48.3% | 91.7% |
| Coarse-category accuracy | 66.7% | 91.7% |
| Coverage (non-Unknown output) | 50.0% | 78.3% |
| Accepted accuracy | 70.0% | 95.7% |
| Post-abstention macro-F1 | 0.402 | 0.799 |

Raw baseline accuracy is partly penalized because its label set lacks the new
classes. Coarse accuracy maps those classes to the baseline's parent categories;
that is the more comparable aggregate. Coverage and accepted accuracy must be read
together. Confidence is a softmax score, not a calibrated probability.

## Error results by technology

| Technology | Test count | Raw accuracy | Coverage | Accepted accuracy |
|---|---:|---:|---:|---:|
| bash | 4 | 100.0% | 100.0% | 100.0% |
| go | 12 | 83.3% | 83.3% | 100.0% |
| legacy | 15 | 93.3% | 73.3% | 90.9% |
| negative | 6 | 83.3% | 0.0% | — |
| php | 8 | 100.0% | 100.0% | 100.0% |
| sh | 2 | 100.0% | 100.0% | 100.0% |
| sql | 13 | 92.3% | 92.3% | 91.7% |

The negative set contains successful/opaque output and all six cases are withheld
from recommendations as Unknown. Do not interpret these six fixtures as a robust
out-of-distribution detector. Go has two abstentions; SQL has an authentication vs
permission confusion and a read-only-transaction abstention. The SH result is only
2/2 and Bash 4/4: both estimates are very uncertain. Unused-code has no independently
held-out template after duplicate grouping; its known behavior is covered by unit
and compiler integration fixtures instead.

The command classifier gives 85.7%
raw accuracy on 21 test commands. The stricter intent abstention threshold reduces
intent coverage from 90.9% to
63.6%, while accepted accuracy rises
from 80.0% to
100.0% on just 11 examples.
This is a tradeoff, not an across-the-board improvement. Risk metrics are unchanged;
deterministic risk assessment remains authoritative. The existing embedding fixture
remains 7/8 top-1; no tuning used that fixture.

## Missed or withheld test diagnoses

- `permission` → `unknown`: `EACCES mkdir project`
- `compilation` → `unknown`: `rustc error E0502 cannot borrow`
- `git-conflict` → `dependency`: `git conflict requires manual resolution`
- `file-not-found` → `unknown`: `ERR_MODULE_NOT_FOUND cannot find package`
- `runtime-panic` → `unknown`: `fatal error: concurrent map iteration and map write`
- `dependency` → `unknown`: `go: replacement directory ../shared does not exist`
- `authentication` → `permission`: `ERROR 1698 (28000): Access denied for user maintenance`
- `permission` → `unknown`: `ERROR: cannot execute INSERT in a read-only transaction`

## Native and real-tool verification

Native Swift tests compare all 97 frozen classifier test predictions with real Core
ML labels and confidence (tolerance 0.0001). They also verify history model-version
handling, no automatic execution, conservative evidence selection and PTY behavior.
Final verification: **48 Swift tests**, **3 dataset-audit tests** and **7 installer tests** passed. All **13 real-tool card fixtures** passed (Go, Bash, SH, SQLite and PHP 8.4 in the existing local container).

`runtime-evaluation.json` records real tool diagnostics and card checks, separately
from classifier metrics. PHP runs in an existing local container with network
disabled; SQLite uses an in-memory database. No source project or user's database
is modified. These known cases are regression fixtures, not new held-out evidence.

## References and provenance

The diagnostic strings and advice are authored CC0-1.0 examples, not copied manual
prose or harvested logs. Official references used to review applicability:

- [Go diagnostics](https://go.dev/doc/diagnostics) and [race reports](https://go.dev/doc/articles/race_detector).
- [PHP TypeError](https://www.php.net/manual/en/class.typeerror.php) and [ParseError](https://www.php.net/manual/en/class.parseerror.php).
- [PostgreSQL SQLSTATE](https://www.postgresql.org/docs/current/errcodes-appendix.html), [MySQL errors](https://dev.mysql.com/doc/mysql-errors/8.4/en/server-error-reference.html) and [SQLite result codes](https://www.sqlite.org/rescode.html).
- [Bash manual](https://www.gnu.org/software/bash/manual/) and [POSIX shell language](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html).

See [reproduction instructions](README.md), [dataset audit](dataset-audit.json),
[per-example metrics](evaluation.json) and [baseline report](language-evaluation.json).
