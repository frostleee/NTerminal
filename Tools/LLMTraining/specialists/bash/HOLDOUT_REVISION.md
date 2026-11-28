# Bash holdout revision

The semantic review found three factual issues in the test prompts or answers.
I corrected those three before any test generation or scoring. The training
and validation JSONL files are byte-for-byte identical. Split assignment,
scenario order, IDs, groups and diagnosis labels were retained throughout.
The corpus still contains 60 train, 15 valid and 30 test rows across 15
diagnoses, with 30 paired rubric rows.

| Scenario | Prior issue | Correction |
| --- | --- | --- |
| `bash/glob-failglob` | Enabling nullglob on its own cannot handle an unmatched glob while failglob is enabled. | The reference disables failglob inside the subshell before enabling nullglob, then checks for an empty match array. The rubric looks for an explicit failglob correction or a way to avoid expansion. |
| `bash/stale-command-hash` | A fresh `bash -c 'tool'` does not inherit a stale hash from the parent. | The command runs in the existing Bash session that owns the stale entry. The reference verifies the replacement and clears that specific entry in the same process. The rubric looks for the cache operation and its scope. |
| `bash/sh-config-bash` | On its own, fish's `set -gx` line passes a Bash parse-only check. | The prompt now shows a fish `if … end` block that fails Bash's parser. The reference selects the intended fish interpreter or rewrites the block using Bash's `then`, `fi` and `export`. |

The three narrow checks below were run with macOS `/bin/bash` 3.2.57 and an
isolated temporary directory. Commands and files in these checks were authored
for the fixture.

- With an empty `artifacts/` directory, `shopt -s failglob nullglob` still
  rejected `matches=(artifacts/*.tar)`. Disabling failglob in a subshell
  before enabling nullglob produced a zero-length array. The surrounding
  shell retained its failglob setting.
- A temporary executable named `tool` printed `replacement`. In the affected
  shell, `hash -p "$fixture/missing/tool" tool` made the command fail with
  status 127. `hash -d tool` restored resolution to the executable on PATH.
  A fresh Bash child launched after seeding the parent hash resolved the
  executable directly.
- Bash `-n` on the fish fragment `if test "$APP_MODE" = dev`, `set -gx FEATURE ready`,
  `end` returned status 2 and reported the unexpected end of the file at
  line 4. The Bash rewrite passed `-n` and printed `ready` when run with
  `APP_MODE=dev`. The test validates the Bash path. A local fish interpreter
  was unavailable.

Running `python3 prepare.py` twice produced identical file hashes. The script
verified group and normalized text separation, support for every held-out
label in training, rubric concept matches for the reference and stable counts.
The only changed records in `test.jsonl` and `eval.jsonl` were the three listed
above. This correction is independent of model behavior.

| File | SHA-256 before | SHA-256 after |
| --- | --- | --- |
| `corpus.tsv` | `df716e89a26f132049b86383a460ff6919a603188386de05c8d142d48386a939` | `cfa183fe02369930419426283f69c6684fbddb215d45c3f583e8e283c4b579a4` |
| `train.jsonl` | `64bfc906cec80aee8ac2701001d7c6ad94d4406ab1d8848b62f8e324f333dda7` | `64bfc906cec80aee8ac2701001d7c6ad94d4406ab1d8848b62f8e324f333dda7` |
| `valid.jsonl` | `2291eb1fa7cdf56b0c24a9714c75cc7d8d090194f86ef793d98217d0c76e6712` | `2291eb1fa7cdf56b0c24a9714c75cc7d8d090194f86ef793d98217d0c76e6712` |
| `test.jsonl` | `2197d345b1e53960bfba6e4efc3ba07f891946a6d139000513eadc41ed700b77` | `4cf658781b6a61b1d893224db0cb2f409d685506493f155926141bd5a569c277` |
| `eval.jsonl` | `319bf10de9b86fb424d67c44e9767c1ed7a9f959d72ccf808731ce33c0d2f183` | `3424396f60b30d44709ace76b6dc499b1cca98f6757613e4d49f9eae721385f1` |

The [earlier review](review.md) records the pre-revision findings and the
limitations of automatic rubric scoring. The three factual corrections do not
resolve the other scoring and independence limits documented there.
