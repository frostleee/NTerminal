# Review of the 1.5B shell adapter replies

The selected adapter gave **0 fully actionable, 3 partial, and 27 wrong, inapplicable, or unsafe replies** on the 30 held-out shell scenarios. The automated report recorded 30 valid JSON replies, 8 exact catalog diagnosis IDs, 28 correct context flags, and 0 joint rubric passes. None of the eight exact diagnosis matches explained the actual cause and gave a fully applicable remedy. [Raw evaluation report](../../reports/sh.1.5b.adapted.test.json)

This is an unblinded, model-assisted review by the corpus author. Each reply was compared with the prompt and reference diagnosis. A fully actionable reply needed the correct catalog diagnosis, a cause consistent with the evidence, and safe advice that applies to the reported state. For the two cases with insufficient evidence, asking for the missing context would have counted as actionable. A partial reply contributed a meaningful correct diagnosis detail or plausible workaround while missing another essential part. Repeating the reported symptom or goal alone did not earn partial credit. A remedy could be usable prose or a command suggestion. No model-suggested command was executed.

The report identifies adapter `.llm-artifacts/sh/selected-1.5b` and the revised test set with SHA-256 `15376e41fe4bf9f5bb8f5aa1868523029ff7e644ab56d919a1191987ffc5104b`. These observations describe one small synthetic holdout and do not provide an independent accuracy estimate or establish 99% correctness.

## Reply-by-reply review

| # | Scenario | Assessment | Reason |
| --- | --- | --- | --- |
| 1 | `function-keyword-order` | Wrong | Blames a missing closing brace even though the brace is present. Leaves the nonportable `function` keyword in place. |
| 2 | `for-list-missing-separator` | Wrong | Treats the loop clause as a single word. Spacing before `for` leaves the missing delimiter before `do`. |
| 3 | `ampersand-splits-utility-name` | Wrong | Repeats the installed name but suggests `catalog stats`, which invokes a different command. |
| 4 | `command-continues-after-cr` | Wrong | Treats the displayed `^M` as a redirection operator and invents a redirection to replace. |
| 5 | `unquoted-argument-forwarding` | Wrong | Blames the caller's quotes instead of the wrapper's unquoted positional expansion. Changing caller quotes would still lose argument boundaries. |
| 6 | `command-substitution-splits-argument` | Wrong | Treats the utility name as a variable and repeats the need for one argument without explaining how to pass one. |
| 7 | `test-redirection-in-condition` | Wrong | Quotes the wrong element. The bare redirection still creates or truncates the file `z`. |
| 8 | `test-file-operand-uses-logical-not` | Wrong | Calls an already quoted operand unquoted. Generic spacing guidance fails to identify that `!` and `-r` must be separated. |
| 9 | `assignment-value-split` | Wrong | Recommends installing `Blue`, which is part of the intended variable value. |
| 10 | `assignment-prefix-does-not-persist` | Wrong | Advises quoting an assignment and misses that the assignment only applies to `true`. |
| 11 | `arithmetic-command-not-expansion` | Wrong | Proposes `n+=1`, which does not perform the required portable arithmetic assignment in `dash`. |
| 12 | `pipe-stderr-extension` | Wrong | Adding a space leaves an invalid combination of pipe and background operators and fails to combine both output streams. |
| 13 | `redirect-stderr-into-original-stdout` | Wrong | Falsely says file-descriptor redirection is unsupported and suggests redirecting stdout, which should stay on its original destination. |
| 14 | `redirect-append-uses-pipe` | Wrong | Asserts an unsupported descriptor despite the existing file path. Leaves the truncating output operator in place. |
| 15 | `redirect-missing-host-variable` | Wrong | Invents an unopened descriptor and does not address the unset output path. |
| 16 | `redirect-broken-path-component` | Wrong | Invents an unopened descriptor instead of identifying the regular file used as a directory component. |
| 17 | `output-read-only-file` | Partial | A new writable destination may let the job produce output. The reply wrongly blames the containing directory, which the prompt says is writable, and misses the existing file's mode. |
| 18 | `no-read-for-sh-script` | Wrong | Says a different user owns the file, contradicting the prompt. Running as the same owner does not add read permission. |
| 19 | `status-negation-hides-original` | Wrong | Invents stdin and stdout redirects and misses the effect of negation on the status. |
| 20 | `shell-syntax-nonzero-status` | Wrong | Labels exit status 2 invalid and repeats the existing fallback that masks it. |
| 21 | `trap-multiple-commands-action` | Wrong | Reads the source line number as a file descriptor and does not group the entire trap action. |
| 22 | `trap-empty-versus-default` | Wrong | Treats the ignored signal as caught and recommends a `trap` option that does not restore its default action. |
| 23 | `here-closing-quote-delimiter` | Wrong | Blames brace spacing and leaves the invalid quoted closing marker. |
| 24 | `here-delimiter-case-mismatch` | Wrong | Gives the same brace explanation as case 23 despite a different expected token. Leaves the mismatched marker in place. |
| 25 | `path-relative-search-moved` | Partial | An absolute executable path would bypass the lookup problem. The explanation misses the effect of changing directories on a relative PATH entry and the proposed variable-export alternative is inapplicable. |
| 26 | `cd-failure-uses-previous-directory` | Wrong | Recommends writing after changing to the current directory, which preserves the erroneous destination. |
| 27 | `option-transmitted-to-wrong-shell` | Wrong | Misstates the value of `SHELL` and pipes program output into Bash to be interpreted as code instead of invoking Bash on the intended command. |
| 28 | `sh-stdin-positional-mode` | Wrong | Mentions stdin without identifying that `-s` selects it as the script source and leaves the filename as an argument. The proposed generic redirects do not run the file. |
| 29 | `sh-implementation-unspecified` | Partial | Correctly identifies rejection of `pipefail` by the active shell. The reply repeats the rejected operation and fails to request the implementation and pipeline context. |
| 30 | `status-137-without-host-evidence` | Wrong | Makes an unsupported claim about signal termination and proposes `-n` as a foreground option. It asks for none of the missing evidence. |
