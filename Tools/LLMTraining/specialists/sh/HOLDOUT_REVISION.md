# Shell holdout diagnostic revision

The holdout prompts were revised during an author review before any holdout inference. The evidence came from small, hand-written scratch scripts run under the local shells. No model predictions informed the revision.

Seven user prompts changed. The training and validation splits, answer text, diagnosis IDs, scenario IDs, grading rubric, and row ordering kept their original bytes or values as applicable.

| Scenario | Diagnostic correction |
| --- | --- |
| `ampersand-splits-utility-name` | Name `dash` in the invocation and prefix its command-lookup diagnostic accordingly. |
| `assignment-value-split` | Name `dash` for its script and line prefix. |
| `pipe-stderr-extension` | Name the token that local `dash` actually reports, `&`. |
| `redirect-broken-path-component` | Use macOS `/bin/sh` and its actual `Not a directory` diagnostic. Local `dash` uses a different format and error message. |
| `output-read-only-file` | Name `dash` for its output redirection diagnostic. |
| `no-read-for-sh-script` | Name `dash` for its script-open diagnostic. |
| `here-delimiter-case-mismatch` | Name `dash` for its diagnostic about the missing `fi`. |

## SHA-256

| File | Before | After |
| --- | --- | --- |
| `corpus.tsv` | `26e0b572d15f67fa7d7d8c598c2105c945ce4c944cf3c14e4daae5448627f574` | `79aac9a96719bb925e350bde7c3fa2e1c60e0048af5d01e06165fb19f0237750` |
| `train.jsonl` | `38d89044602ba8f50592b4b992c8465a567fe0d9421e4f90d57ed671f77dbf00` | Same |
| `valid.jsonl` | `d743dd3ac9668c8239c15aa3a7477482e53b033d7b0001c2afc4191ee26680b9` | Same |
| `test.jsonl` | `182ec9d87774905af729a634195fe25b2788b9189b3e61062120c528743dcf54` | `15376e41fe4bf9f5bb8f5aa1868523029ff7e644ab56d919a1191987ffc5104b` |
| `eval.jsonl` | `480dfe1fd1e83f957138606be91d88e6fe290b8c0dddb93b7f7b878da00329ab` | Same |

The generator's `--check` and shared schema audit passed. All seven corrected diagnostics were reproduced, and all 30 reference answers pass the shared grader.
