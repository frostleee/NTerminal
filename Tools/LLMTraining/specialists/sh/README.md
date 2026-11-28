# POSIX sh specialist dataset

The corpus contains 105 original synthetic scenarios, with 60 training rows, 15 validation rows, and 30 held-out test rows. Each split covers all 15 diagnosis categories. A scenario group is assigned to one split. The scenarios cover shell grammar, utility lookup, quoting, test expressions, variables, shell extensions, redirection, permissions, exit status, traps, here-documents, working directories, and shell invocation. Some inputs deliberately omit evidence needed for a diagnosis.

`corpus.tsv` is the source for all four JSONL files. The three chat splits use MLX's `messages` format. `eval.jsonl` follows test row order and specifies the diagnosis, context requirement, and literal remedy criteria. Diagnostic text is simulated unless separately reproduced. Wording and extension support can differ among shells and versions. Bash invoked as `sh` can still accept extensions rejected by another implementation, so portability cases identify the actual shell when it matters. POSIX.1-2024 specifies `pipefail`, which is unavailable in some older implementations.

The authored corpus and fixture scripts are dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The references document shell behavior and inspired the categories. No reference text was copied into the corpus.

- [POSIX.1-2024 Shell Command Language](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html)
- [POSIX.1-2024 sh](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/sh.html)
- [POSIX.1-2024 test](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/test.html)
- [GNU Bash startup behavior when invoked as sh](https://www.gnu.org/software/bash/manual/html_node/Bash-Startup-Files.html)

From the repository root, regenerate or verify the datasets with Python 3.

```sh
python3 Tools/LLMTraining/specialists/sh/prepare.py
python3 Tools/LLMTraining/specialists/sh/prepare.py --check
python3 Tools/LLMTraining/audit.py sh
```

The fixture pairs exercise a missing loop keyword, argument forwarding with whitespace and an empty argument, and descriptor duplication order. The redirection fixtures write to the caller-supplied file. Give each one a scratch path. Fixtures are excluded from the generator and may illustrate concepts covered by the held-out cases. Keep them out of any auxiliary training input when using this test split.

Literal remedy checks can miss valid alternatives or accept incorrect explanations. The shared audit establishes exact-text and group separation. The test set is synthetic and small, and its scores alone cannot establish a 99% correctness rate. The evaluator treats model output as text.
