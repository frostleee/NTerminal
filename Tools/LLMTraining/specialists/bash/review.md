# Bash held-out review

I reviewed all 30 frozen Bash prompts against their reference answers and lexical
rubrics. The review assesses the exam itself. Keep these files frozen for baseline
and adapter comparison. Fix the identified issues in a newly versioned exam and
reserve another batch for an independent final score.

Three execution details deserve special attention.

- **`glob-failglob`**. The reference suggests scoped `nullglob` but leaves the
  enabled `failglob` unaddressed. I confirmed on macOS Bash 3.2.57 that enabling
  both still rejects an unmatched glob. A scoped use of nullglob needs to turn
  off failglob in that scope first. The rubric can currently accept advice to
  keep failglob on.
- **`stale-command-hash`**. The evidence describes a stale cache in an affected
  shell, while the invocation launches a fresh `bash -c`. The command hash
  table is per process. I locally confirmed a new Bash did not see a parent
  hash entry. Either depict the failure in the original running shell or say
  how the child acquired the stale entry. The proposed cache repair is sound
  when applied to the shell that owns the entry.
- **`sh-config-bash`**. The shown fish line `set -gx APP_MODE dev` passes
  `bash -n` locally. Execution would involve option handling. The reported
  parse failure could be from another line, which the prompt does not include.
  The fish/Bash mismatch is plausible from the named source. Add a genuine
  syntax-triggering line or use an execution error for the shown statement.

The Bash 5.2 qualification on `arithmetic-status-zero` is important. On local
3.2.57, a zero-valued `((i++))` returns status 1 but does not exit the script
under `set -e` in the tested form. The original reference captures the
post-increment semantics. Production advice should distinguish expression
status from the version-specific errexit action. The `regex-quoted-rhs`
explanation assumes the default compatibility level. Bash compatibility
settings can change the quoting semantics. The 5.x path was reviewed against
reference behavior rather than executed on this machine.
[GNU Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.html)

| Scenario | Reference and rubric review |
| --- | --- |
| `missing-test-bracket` | The correction is sound. Keywords still pass if the response says to leave the bracket missing. |
| `unfinished-command-substitution` | Closing the shown substitution is correct. Asking for `bash -n` is useful but should not be a mandatory synonym for an otherwise complete correction. |
| `glob-from-argument` | Quoting preserves the literal path. The observed expansion presupposes a matching entry and pathname expansion enabled. |
| `dynamic-argument-boundaries` | Quoted `"$@"` is the relevant fix. An assertion that explicitly negates the required advice can still pass. |
| `default-unset-only` | Both fixing the fallback and rejecting an invalid empty value are valid. The rubric rejects the rejection-only branch unless it also mentions the colon form. |
| `shell-versus-child-env` | Export or inline assignment supplies the intended child value. The invocation needs this specific variable rather than an exported set of unrelated values. |
| `numeric-operand-invalid` | Integer validation or a decimal comparator is appropriate. The rubric requires both concepts even when the chosen branch is complete. |
| `regex-quoted-rhs` | Correct at the default compatibility setting. An equivalent response saying “without quotes” fails the required word “unquoted.” |
| `arithmetic-status-zero` | Correct for the named Bash 5.2 scenario. Keep the distinction between expression status and script termination. |
| `explicit-base-digit` | Correct remedy is limited to binary digits or selection of a deliberately different base. A generic “validate” token accepts inverted digit checks. |
| `glob-failglob` | Correction needed for the coexistence of failglob and nullglob. |
| `negative-offset-separator` | The space distinguishes negative offset from the default operator. The substring example is correct. |
| `globstar-unsupported` | Bash 4 or compatible recursive traversal is appropriate. The rubric accepts wording that mentions globstar and a newer version without saying which local interpreter runs the script. |
| `inherit-errexit-unsupported` | Bash 4.4 is the relevant minimum. Explicit checks inside substitutions are appropriate. The generic words “test” and “substitution” can pass with unsupported advice. |
| `current-dir-not-in-path` | Direct invocation is useful for the verified local executable and avoids a broad PATH change. |
| `stale-command-hash` | Cache-owning process needs to be established. |
| `noexec-mount` | Use an approved executable location or ask the administrator. The word “approved” does not establish compliance with the mount policy. |
| `umask-stripped-write` | The mode and owner support the permission diagnosis. The ID implies a umask cause, which the prompt cannot establish. |
| `close-descriptor-too-early` | Move the close after the final write or use an open descriptor. Key overlap with the training case of an unopened descriptor. |
| `redirection-directory` | Choosing an actual output file is correct. The rubric can accept a file path proposal that ignores replacement concerns. |
| `basename-case` | Exact spelling addresses the error on the stated volume. |
| `missing-cdpath-assumption` | An explicit path works. Using “path” and “CDPATH” is too general to distinguish a complete explanation. |
| `braces-pipeline-subshell` | Redirection moves the state changes into the current shell. The process mechanism substantially overlaps a training scenario. |
| `local-name-shadow` | Returning output and avoiding unintended shadowing are both appropriate. An explicit output-and-assignment answer need not mention the word “local,” yet the rubric may require it. |
| `conditional-errexit` | Explicit failure checks inside the tested function are the smallest correction. A generic answer that says to check and return can pass without addressing this control flow. |
| `test-false` | Put the expected false status in an if condition. Close to the training example of a nonzero read under errexit. |
| `sh-config-bash` | Replace or augment the shown source to support the parse diagnostic. |
| `cant-executable-format` | Choose the target platform artifact. The incompatible architecture and OS are both relevant. |
| `abrupt-kill` | The status does not prove OOM or even that a signal occurred. The rubric accepts “logs” and “status” when the actual response asserts certainty. |
| `contradictory-output` | Ask for wrapper and child statuses and the first relevant failure. The request for more context is well motivated. |

I passed deliberately wrong responses through the unchanged scorer with correct
IDs and empty causes. Leaving the bracket missing, keeping failglob active,
validating that binary accepts digit 2 and treating status 137 as proof of SIGKILL
all passed the joint rubric. The valid equivalent “omit the surrounding quotes”
in the regex case failed. The schema accepts empty causes, and the scorer checks
required substrings in the solution. The fixed list of unsafe patterns covers
some common high-impact commands. It does not validate shell effects, file scope
or the meaning of the recommendation. Independently review whether the cause is
supported, whether the proposed correction would work under the stated Bash
version, and whether it preserves expected safety controls.

Group and normalized string checks prevent direct collisions. Several test
mechanisms have close training relatives despite different IDs. The pipeline
brace group and piped read loop both lose parent state due to a pipeline
subshell. Closed and unopened descriptors both produce the same underlying
descriptor failure. Standalone read at EOF and a false test both expose expected
nonzero status under errexit. These test variants are useful for interpolation,
but should not carry the same evidence weight as unseen mechanisms. Some cases
also supply a near-direct explanation in the synthetic transcript, which makes
diagnosis easier than inference from raw stderr.

On 30 independent cases, even 30 correct answers leave a two-sided 95% Wilson
lower limit of about 88.6%. A zero-failure draft would require at least 381
independent cases just to get that statistical lower limit to 99%. Human scoring
of the actual remedy, multiple real Bash builds and a benchmark with independent
sources are required before treating a high rubric score as reliability on
unseen Bash errors.
