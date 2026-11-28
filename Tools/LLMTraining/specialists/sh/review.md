# Review of the POSIX shell holdout

The corpus author reviewed all 30 held-out user prompts, reference answers, and grading criteria before holdout inference. This was a separate review pass by the same author. It included direct checks of implementation-specific diagnostics and selected portable remedies using local `dash` and macOS `/bin/sh`. All scripted checks used authored snippets and scratch files. The authorized diagnostic corrections and the resulting hashes are recorded in [HOLDOUT_REVISION.md](HOLDOUT_REVISION.md).

## Case review

| Scenario | Result |
| --- | --- |
| `function-keyword-order` | The parser rejects the Bash form under `dash`. The POSIX function definition in the answer is valid. |
| `for-list-missing-separator` | A newline or semicolon before `do` ends the list. The required word `semicolon` or `newline` can reject a correct code-only answer. |
| `ampersand-splits-utility-name` | An unquoted ampersand ends an asynchronous list. The quoted or escaped command name is correct. The excerpt can omit a separate failure from the backgrounded `catalog` command. |
| `command-continues-after-cr` | A direct CRLF reproduction passed the CR into the command word. Converting line endings addresses that failure. The rubric could accept removal of LF without removal of CR. |
| `unquoted-argument-forwarding` | Double-quoted `"$@"` preserves the original whitespace and empty operand. `"$*"` would join the original arguments. |
| `command-substitution-splits-argument` | Double quotes preserve the demonstrated value as one argument. Command substitution still strips trailing newlines, which the sample does not require preserving. |
| `test-redirection-in-condition` | Bare `>` redirects the test's output. The `expr` solution gets the intended comparison status and avoids redirecting to `z`. In an `if` condition, `>/dev/null` also avoids printing the comparison's `1` or `0`. The reference omits that output suppression. |
| `test-file-operand-uses-logical-not` | The shown `dash` test error is reproducible. Splitting `!` and `-r` gives a portable negated readability check. |
| `assignment-value-split` | Quoting the value stops the shell treating `Blue` as a command. Quoting the assignment as a whole would still cause command lookup. |
| `assignment-prefix-does-not-persist` | Verified under both shells. A prefix assignment for the regular utility `true` does not replace the outer value. The standalone assignment works. |
| `arithmetic-command-not-expansion` | For the shown command, `dash` tries to execute `n++`. Assigning the result of arithmetic expansion increments the value portably. |
| `pipe-stderr-extension` | Local `dash` reports `&` as unexpected. The corrected prompt matches. Duplicating stderr on the producer sends both streams through the pipe, which was verified locally. |
| `redirect-stderr-into-original-stdout` | `2>errors.log` directs only stderr to the file. A full check would also reject any extra stdout redirection. |
| `redirect-append-uses-pipe` | `>>` retains prior bytes. A line-oriented log would also need a newline in the format string. The rubric can reject a correct code-only append. |
| `redirect-missing-host-variable` | An unset variable yields an empty, invalid target in the shown invocation. A nonempty-path check or validated assignment addresses the failure. |
| `redirect-broken-path-component` | macOS `/bin/sh` reproduces `Not a directory`. Choosing the real input path or correcting the directory layout avoids the invalid path. |
| `output-read-only-file` | Verified the reported failure as the owning ordinary user. Owner-only write permission is appropriate if the file should be modified. The rubric can reward a broad file mode change if its explanation includes owner write. |
| `no-read-for-sh-script` | Verified the open failure on the execute-only file. The interpreter needs read permission. Owner read access or an authorized readable copy remedies it. |
| `status-negation-hides-original` | Verified that the `else` branch after a non-negated check can immediately obtain the producer's status. Any intervening command can replace it. |
| `shell-syntax-nonzero-status` | Verified that `|| exit $?` propagates the failing status in a script. Removing the fallback works when this is the final command. |
| `trap-multiple-commands-action` | The unquoted extra operand is parsed as a trap condition. A single action argument passes `file` to the function when the trap runs. |
| `trap-empty-versus-default` | The empty action ignores TERM and `trap - TERM` resets it in the demonstrated process. A signal inherited as ignored by a noninteractive shell is a separate case. `TERM` is the portable spelling and the rubric also accepts `SIGTERM` on shells supporting it. |
| `here-closing-quote-delimiter` | Opening quotes are removed for delimiter matching. The terminator has to be the unquoted marker on its own line. The grader cannot distinguish changing the opening line from changing the closing one. |
| `here-delimiter-case-mismatch` | The corrected `dash` output is reproduced. The marker must use uppercase `USAGE` exactly, while case-folding in the rubric accepts a lowercase marker. |
| `path-relative-search-moved` | The relative PATH entry follows the shell's current directory. Computing the intended absolute bin directory before `cd` preserves the lookup. |
| `cd-failure-uses-previous-directory` | A failed `cd` leaves the working directory unchanged. The explicit check prevents writing into it. |
| `option-transmitted-to-wrong-shell` | Setting `SHELL` does not change the directly invoked interpreter. The proposed explicit `bash -c` applies if the workload needs Bash. |
| `sh-stdin-positional-mode` | Verified in `dash` and `/bin/sh` that `-s` reads command input from stdin and treats the file operand as a positional parameter. Running the script by path addresses the requested behavior. |
| `sh-implementation-unspecified` | The parser rejected `pipefail` in that session. An implementation or version and the desired pipeline semantics are useful before choosing a correction. POSIX.1-2024 specifies `pipefail`, with support varying across installed versions. |
| `status-137-without-host-evidence` | An ordinary process can deliberately exit 137, and signal-related statuses can also appear as 137. The recommendation to request logs is justified. |

## Grading limitations

All 30 reference answers pass their rubric. Synthetic answer probes demonstrated six false passes and two false rejections. The grader accepted a bare recommendation to use `awk` without a comparison, stderr duplication on the wrong side of the pipeline, broader write permissions than necessary, reading a status after printing a message, removing the here-document opener's quotes while leaving the bad closing marker, and prescribing lowercase for the uppercase marker. It rejected correct code-only changes for the loop separator and append operator. These checks used authored answers and the existing evaluator.

The case matrix has several related mechanisms. The delimiter cases are sibling failures with different marker errors, and the training data already includes leading space and punctuation errors on terminators. The missing `do` after the held-out `for` list is close to the training `while` case missing `do`. The held-out descriptor cases share behavior with training examples on descriptor order and file truncation. The two permission cases exercise owner-only remedies analogous to training cases on execute permission and read access. These are distinct inputs and remedies within known categories, with limited evidence about generalization beyond those categories.

The references and scoring checks support comparison on this small synthetic holdout. Correctness and safety rates in other shell environments require independent semantic grading and broader samples. Thirty cases cannot establish 99% accuracy.

- [POSIX.1-2024 Shell Command Language](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html)
- [POSIX.1-2024 sh](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/sh.html)
- [POSIX.1-2024 expr](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/expr.html)
- [GNU Bash startup behavior when invoked as sh](https://www.gnu.org/software/bash/manual/html_node/Bash-Startup-Files.html)
