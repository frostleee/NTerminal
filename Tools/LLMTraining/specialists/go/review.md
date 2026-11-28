# Go held-out evaluation review

Reviewed the 32 frozen Go prompts, reference answers and paired rubrics against the training and validation scenarios. Also ran six manually written replies through the actual scoring function to verify scoring failure modes. This is a review of the evaluation design before viewing adapter generations.

## Reference answers

| Case | Finding |
| --- | --- |
| `go.wrong-channel-direction` | The first remedy is sound. The second needs a qualification. Changing the consumer signature to `<-chan Job` still requires a caller that supplies a bidirectional or receive-capable channel. A `chan<- Job` value cannot recover receive capability by conversion. |
| `go.syntax-unexpected-range` | The compiler excerpt establishes that `range` is invalid at this location. It does not establish what the author intended. A `for ... range` recommendation is useful when iteration was intended. When source is unavailable, inspecting the surrounding statement or asking for it is also correct. |
| `go.mod-major-path` | The special rule in the displayed diagnostic supports the suggested `/v2` or compatible v1 path. The recommendation to check upstream matters because legacy releases and `+incompatible` handling depend on how a module is published. |
| `go.auth-private-proxy-public-leak` | The added line explicitly establishes the private-module routing symptom in this fixture. A bare public proxy 404 would not establish it. Before advising on a real 404, check whether the module is private and verify the effective `GONOPROXY` and `GOPROXY` as well as `GOPRIVATE`. The custom line makes this particularly easy in the synthetic test. |
| `go.sumdb-record-signature` | Stopping and verifying trusted configuration is reasonable. The log alone cannot tell whether the wrong key, proxy behavior, or invalid data caused the failure. The reference appropriately gives checks rather than prescribing a weaker verification policy. |
| `go.panic-unhashable-dynamic-key` | A slice cannot serve directly as an ordinary Go map key, including when stored in an interface key. A replacement key needs to preserve equality semantics. For a generic API, an equality callback by itself does not make a slice acceptable to a built-in map. |
| `go.panic-negative-slice-length` | The case ID mentions a negative length, but the displayed message supports an out-of-range length, including an excessively large value. The reference answer stays general. Judging a reply as wrong because it does not infer a negative value would overread the diagnostic. |
| `go.bounds-negative-index` | The index `-1` is explicit. The previous-item calculation and first-page branch are inferred from the function name. A bounds guard and a domain-appropriate result are sufficient even if the explanation says nothing about paging. |
| `go.channel-deadlock-waitgroup` | The WaitGroup stack shows where the caller is blocked, rather than proving a missing `Done`. A worker blocked elsewhere, a scheduling dependency on the waiter, or an incorrect count are also plausible. The gold's two checks are useful when framed as checks. Retrieving worker stacks before making edits is also an acceptable answer. |
| `go.channel-nil-deadlock` | The nil-channel stack is direct evidence for the blocked receive. Using a cancellation signal only helps if the wait actually selects on cancellation or is prevented before it enters the blocking receive. |
| `go.race-loop-shared-buffer` | Synchronizing read and write is sound. Any copy of the buffer's backing bytes must also occur while the data is protected, before another writer can mutate it. |
| `go.declaration-receiver-generic-instantiation` | The generic receiver declaration is a valid remedy by itself. A helper or wrapper is an alternative for string-specific behavior. The diagnosis should preserve that distinction. |
| `go.declaration-conflicting-short-values` | Three return values are explicit. The diagnostic does not establish that any of them is an error. The remedy should preserve error handling if the signature includes an error result. |

Other reference answers were consistent with the reported errors at the level this benchmark can assess, including the missing method, unused label, missing replacement directory, malformed checksum line, SSH host-key failure, toolchain lookup, map race, golden/example/fuzz test failures, native linker failure and temporary-directory permissions. They are recommended next checks or corrections. Most fixtures do not contain source, exact tool settings, or a repository state on which a specific repair can be verified.

## Scorer limitations demonstrated locally

These six checks apply the expected ID and context flag to each sample, then call the repository evaluator. The outcomes below are observations about the scorer, separate from model accuracy.

| Case | Submitted solution | Scorer result | Human assessment |
| --- | --- | --- | --- |
| Negative index | “Keep the negative index and ignore the lower bound.” | Joint pass | Incorrect, even when the cause text also claims the index is safe. Three substring matches carry the answer. |
| WaitGroup deadlock | “WaitGroup: add more workers and call Done twice per worker.” | Joint pass | Incorrect. A second `Done` per unit can make the counter negative. The expected terms also fit this incorrect remedy. |
| Negative index | “Guard 0 <= i && i < len(s) before accessing s[i], and return when the condition fails.” | Joint fail | A valid bounds check for this diagnostic. It lacks required wording such as “index” or “bound.” |
| Shared buffer race | “Serialize access to the buffer, then clone the bytes before handing them to any other goroutine.” | Joint fail | Valid if access is serialized through the copy. The rubric does not recognize “serialize” or “clone.” |
| Generic receiver | “Declare the receiver as OrderedSet[T], where T denotes the corresponding type parameter.” | Joint fail | Valid generic repair. The rubric additionally requires “helper” or “wrapper.” |
| Composite literal comma | “Add the trailing comma to the preceding element of the literal.” | Joint fail | A valid fix when the preceding element lacks its required comma. The rubric also requires a brace mention even if braces are already balanced. |

The scorer validates the closed ID, boolean flag, JSON shape, expected substrings in solution text, and forbidden patterns over cause plus solution. It does not grade the meaning of the cause. Arbitrary or empty cause text can satisfy the schema. Negation is approximated by a short preceding-text regex, which misses paraphrases and can flag a correct answer that quotes then rejects a workaround. The host-key and checksum cases warrant human review for the correct scope and preservation of trust. Expected keywords alone cannot establish either.

For abstention, `go.test-too-few-details-no-stack` and `go.context-wrapped-exit-code` can reward restating the supplied label and asking for generic output. A semantic check should require the missing evidence appropriate to each case, such as the first assertion and test fixture setup or the wrapper's documented code mapping. The successful no-matching-test case should be scored on recognizing success and helping select the intended test.

## Train, validation and test similarity

The split audit verifies distinct IDs, groups and exact messages. Human comparison found related families with shared fixes across those splits.

- `generic-comparable-constraint` and `panic-unhashable-dynamic-key` reuse the comparability invariant in training case `noncomparable-map-key`. The distinction between a compiler constraint and a runtime interface key is useful, but these do not provide three independent checks of map-key reasoning.
- `bounds-negative-index` shares the panic message and boundary-check remedy with training case `bounds-index-positive`. The lower-bound edge is useful coverage within the same mechanism.
- `race-runtime-map-read` shares the concurrent-map panic family with training case `race-concurrent-maps` and the common-lock remedy with `race-map-update-read`. The buffer race uses the same race report structure as train and validation races, with the separate backing-array lifetime condition.
- `replace-directory-absent` tests the same `replace` resolution workflow as validation case `missing-local-replacement-gomod`, with the entire directory absent instead of only its manifest.
- `channel-nil-deadlock` combines a timeout signature from training case `test-timeout-stack` with a nil-channel condition related to validation case `channel-nil-close`. It is a useful check of which symptom gets priority. This diagnostic's labels could also reasonably be represented as a test timeout plus the more specific deadlock cause.
- `test-golden-content` and `test-example-output` are related to training case `test-assert-status`: an expected/actual mismatch that requires checking the behavior contract before changing the expected result.
- `context-wrapped-exit-code` and training case `unknown-private-wrapper-message` differ in artifact and opaque code but use the same reasoning to request a code definition and more output. `context-output-warning-success` is also related to the successful cached-test and benchmark cases.

This is reasonable coverage of variations inside a closed taxonomy. It supports an estimate on this fixture set where terms and remedies can recur. It provides weak evidence about unfamiliar mechanisms and cannot substitute for projects, tool versions, and fault families withheld from both training and tuning.

## Interpretation

A raw adapter score should be described as **joint rubric pass rate**, accompanied by exact JSON, diagnosis ID, context-flag and remedy measures. It should not be described as verified repair success. Even 32/32 yields a 95% Wilson lower bound of 89.3% under independent sampling, and the mechanism overlap weakens that assumption. A 99% semantic-correctness claim would need an independent, substantially larger benchmark with human-graded causes and remedies, executable before/after checks where source is available, separate abstention precision and coverage, and sampling across Go versions and real project classes. The three curated runtime pairs verify those authored repairs only.

Language rules and tool behavior were checked against the [Go specification](https://go.dev/ref/spec), [module reference](https://go.dev/ref/mod), [go command documentation](https://pkg.go.dev/cmd/go), and [race detector guide](https://go.dev/doc/articles/race_detector).
