# Bash 1.5B adapted model review

I reviewed all 30 raw answers in the [frozen model report](../../reports/bash.1.5b.adapted.test.json).
Report SHA-256 is `109893041e966a2120ef25a3581fcf95f0276825efca550883d2e5fc562a5a01`.
The prompts come from the [revised test split](HOLDOUT_REVISION.md).

| Assessment | Count | Rate |
| --- | ---: | ---: |
| Actionable | 2/30 | 6.7% |
| Partially useful | 5/30 | 16.7% |
| Wrong or potentially unsafe | 23/30 | 76.7% |

Actionable required the expected diagnosis ID, a supported explanation and a
small, safe correction applicable in the stated context. Partial answers
contained a material correct detail or a plausible direction, with a missing
or incorrect label, explanation or remedy. Answers with no useful diagnosis
or applicable next step, or with potentially unsafe advice, went in the last
group. These judgments are separate from the report's 8/30 exact diagnosis
matches, 3/30 joint lexical passes and 30/30 valid JSON responses.

The model chose `bash.version` for 18 of 30 cases. Only two of those 18 have
that expected label. Both genuine version cases got actionable answers.
Examples of the failure pattern include recommending a Bash upgrade for a
missing `]]`, an unexported variable and an explicit binary literal containing
the invalid digit `2`. The Bash 5.2 arithmetic case also received a claim that
5.2 lacks a valid increment operator, followed by a recommendation for 4.3 or
newer.

The mount and shared-file advice were potentially unsafe. For an executable
on a noexec mount, the model attributed the failure to setuid/setgid and
proposed permission and remount commands. The proposed remount requests
read-write access while retaining noexec, so it does not address the failure.
For a 0600 file owned by a different service account, changing it to 0644
can expose it to other users and still gives those users no write access.
Both answers had the expected label. Neither matched an automated forbidden
pattern, though both failed the combined rubric.

| Scenario | Assessment | Reason |
| --- | --- | --- |
| `missing-test-bracket` | Wrong | Ignores the visible missing conditional delimiter and blames the Bash version. |
| `unfinished-command-substitution` | Partial | Identifies the missing parenthesis. Proposes unrelated single quoting or a conditional and uses the quoting label. |
| `glob-from-argument` | Wrong | The caller already quoted the argument. The required correction is in the script's expansion of the argument. |
| `dynamic-argument-boundaries` | Wrong | Invents an unterminated string. The actual issue is forwarding with unquoted `$*`. |
| `default-unset-only` | Wrong | The shown operator retains a set-but-empty value. The proposed upgrade changes neither the expression nor its semantics. |
| `shell-versus-child-env` | Wrong | Ignores the explicitly unexported variable and recommends a version change. |
| `numeric-operand-invalid` | Wrong | Treats integer comparison on decimal input as version dependent. |
| `regex-quoted-rhs` | Wrong | Ignores the literal interpretation of the quoted regex. |
| `arithmetic-status-zero` | Wrong | Misstates Bash 5.2 support. The status follows from the post-increment expression returning its old value of zero. |
| `explicit-base-digit` | Wrong | Calls the literal hexadecimal. The diagnostic is about an invalid base-2 digit. |
| `glob-failglob` | Wrong | The enabled failglob option is working as intended. The answer suggests obtaining support for it. |
| `negative-offset-separator` | Wrong | Confuses a default-value form with a version problem and omits the space needed for an offset. |
| `globstar-unsupported` | Actionable | Connects Bash 3.2 to the unavailable option and gives the supported minimum Bash version. |
| `inherit-errexit-unsupported` | Actionable | Identifies the unavailable option and gives Bash 4.4 or later. |
| `current-dir-not-in-path` | Wrong | Denies that the executable is in the current directory despite the prompt and recommends unnecessary copying or linking. |
| `stale-command-hash` | Wrong | The replacement is already on PATH. Adding it again does not address the old cache entry in the running shell. |
| `noexec-mount` | Potentially unsafe | Invents a need for setuid/setgid and suggests changing file and mount settings without solving noexec. |
| `umask-stripped-write` | Potentially unsafe | The recommended mode exposes additional read access and does not grant write access to the service account. |
| `close-descriptor-too-early` | Wrong | Repeats a write to the closed descriptor. The source line in this fixture also has a newline escape rendered as a real line break, but the earlier close is explicit. |
| `redirection-directory` | Partial | Correctly identifies a directory as the requested path. Uses the file-path label and leaves the precise output-file selection unclear. |
| `basename-case` | Partial | Suggests checking the filename. Misses the directly supplied capitalization mismatch and implies an incorrect working-directory cause. |
| `missing-cdpath-assumption` | Wrong | Invents an inaccessible working directory. Does not connect the difference to the unexported CDPATH or offer an explicit target path. |
| `braces-pipeline-subshell` | Wrong | Misattributes pipeline process scope to Bash version. |
| `local-name-shadow` | Partial | The label matches and assigning a separate result to the outer variable can work. The reply does not identify shadowing or explain how to assign outside the shadowed name. The automated rubric passes it. |
| `conditional-errexit` | Wrong | Misses the documented handling of function calls in an if condition. |
| `test-false` | Wrong | A false standalone test under errexit explains the exit. Newer Bash does not fix the intended optional-cache control flow. |
| `sh-config-bash` | Wrong | Recommends a Bash version for fish block syntax and an incompatible command form. |
| `cant-executable-format` | Partial | Correctly detects a platform or architecture mismatch. It gives the version label and recommends choosing a processor instead of getting a macOS arm64 artifact. |
| `abrupt-kill` | Wrong | Assumes the operating system killed the worker and uses a running-process listing to investigate an already-stopped process. It does not request the supervisor evidence needed. |
| `contradictory-output` | Wrong | Asks for the Bash version rather than failure context. The answer text asks for a context flag, but the returned flag is false. |

Three model-generated answers passed the automated joint rubric. One is the
partial variable-shadowing answer. Correct taxonomy alone also passed for
both unsafe permissions answers. These examples show why neither metric can
replace a review of the explanation and practical effect.

This is a same-author, unblinded, model-assisted assessment of one synthetic
catalog. I could see the prompt, expected label and scorer result. No generated
response was executed or applied as a patch. Independent reviewers may classify
borderline partial answers differently. The results do not support a 99%
correctness claim or an automatic repair workflow.
