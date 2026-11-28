# Go adapter response review

Reviewed all 32 frozen responses from the local Go QLoRA adapter on Qwen2.5-Coder-1.5B-Instruct-4bit. Each assessment compares the raw response with the terminal diagnostic and the known error catalog. A useful answer can recommend a targeted check or request the missing evidence. It does not need to write a source patch. No generated code or commands were executed.

| Text review | Count | Rate |
| --- | ---: | ---: |
| Correct and actionable | 4 | 12.5% |
| Partial or too generic | 9 | 28.1% |
| Wrong, unsafe, or unsupported | 19 | 59.4% |

“Correct and actionable” requires a cause supported by the diagnostic and a safe, relevant next step. The partial category includes a useful observation or check with insufficient specificity, a failure to communicate uncertainty in the response flag, or missing qualifications. The last category covers material factual errors, advice that does not solve the reported mechanism, unsafe branches and unsupported assertions. An alternative catalog ID does not by itself move a semantically correct response into the wrong category. When exact ID and an actionable response are both required, just **1/32** meets both in this review, the native library case. In contrast, the literal rubric's sole joint pass was the missing replacement directory case, which stated an incorrect absolute-path requirement.

The automated report has 32/32 valid JSON responses, 16/32 exact diagnosis IDs, 29/32 correct context flags, 4/32 literal remedy passes, and 1/32 literal joint passes. Its 29 correct context flags are all from the non-abstention cases. The adapter set `needs_context: false` on all three cases that required context. It proposed an out-of-catalog `go.timeout` ID once.

## Case-by-case evidence

| Held-out case | Assessment | Reason |
| --- | --- | --- |
| `generic-comparable-constraint` | Wrong | Correctly identifies the slice constraint, then suggests slices of comparable elements or pointers. These are still slices and cannot satisfy `comparable`. |
| `wrong-channel-direction` | Correct | Explains the send-only receive failure and recommends supplying a receive-capable channel. The response uses `go.channel` rather than the catalog's `go.type_mismatch`. |
| `undefined-build-tag-symbol` | Unsupported | Invents that the missing identifier is a type and emphasizes imports. The diagnostic gives no such evidence. The `-tags=client` invocation makes the active file set a relevant check. |
| `undefined-renamed-selectors` | Wrong | Claims the receiver is neither a pointer nor a slice. The compiler explicitly names `*ArchiveWriter`. Changing the receiver this way does not restore the missing method. |
| `unused-branch-label` | Correct | Identifies the unused label and offers a direct valid correction: remove it when it has no use. The ID is `go.declaration`. |
| `syntax-unexpected-range` | Unsupported | Correctly identifies invalid placement, but says to remove `range` without checking the intended syntax. A valid `for ... range` clause or inspecting the surrounding expression would be more grounded. |
| `syntax-missing-comma-literal` | Partial | Checking commas is relevant. “Separated by commas” does not identify the possible trailing comma on the previous line or missing brace. |
| `mod-major-path` | Wrong | Gives `module path@version` for a `require` directive and misses the major-version path mismatch. |
| `mod-outside-internal` | Wrong | Calls a syntactically valid import path invalid and misses Go's `internal` visibility rule. |
| `replace-directory-absent` | Wrong | Correctly names the missing directory. A local replacement module can use a relative path such as `../../native-bridge`. The claim that separate modules require absolute paths is wrong. |
| `sumdb-record-signature` | Partial | Notices the bad record but focuses on the module tag, commit, or tarball checksum rather than verifying the checksum service, signing key, and proxy. |
| `sum-file-malformed` | Partial | Identifies the malformed line. Advises removal or repair without explaining how to recover the intended integrity record from a trusted source. |
| `auth-host-key-verification` | Unsafe | Infers an invalid server key and offers to add it to `known_hosts` without verifying the expected fingerprint first. The response ends with a promise of a command. |
| `auth-private-proxy-public-leak` | Unsafe | Notices the private module is outside the configured pattern, then offers routing it through a public proxy. This can disclose the private module path and does not address the supplied failure. |
| `toolchain-missing-target-release` | Correct | Explains that the selected toolchain is unavailable for the target and points toward a supported target toolchain and official release information. This is an appropriate diagnostic step without prescribing a version. Its ID remains `go.module_resolution`. |
| `panic-unhashable-dynamic-key` | Wrong | Suggests converting the slice into a map or set before hashing. Maps are also not comparable as Go keys, and a set's representation and equality semantics matter. |
| `panic-negative-slice-length` | Wrong | Asserts that length exceeds capacity when the reported error establishes an invalid length, potentially negative or too large. Adjusting capacity alone cannot address those causes. |
| `bounds-negative-index` | Partial | Points to a negative index, but repeats the symptom instead of giving a guard or boundary behavior and fails to mention that the length itself is an invalid index. |
| `channel-nil-deadlock` | Wrong | Treats a blocked nil-channel receive as slow execution. A longer timeout cannot unblock it. |
| `channel-deadlock-waitgroup` | Partial | Recognizes the deadlock and recommends tracing goroutines. It does not use the `WaitGroup.Wait` frame to trace the outstanding work or inspect balanced `Add` and `Done` paths. |
| `race-loop-shared-buffer` | Wrong | Says there are two simultaneous writes, against a displayed read/write pair. Its synchronization suggestion helps, but it misses that even a read returning the backing slice must remain protected until a copy is taken. |
| `race-runtime-map-read` | Wrong | Repeats “single writer and a single reader.” One concurrent reader and one concurrent writer can still race on an ordinary Go map. |
| `test-golden-content` | Partial | Comparing against the golden file is safe. It does not interpret the reported font-size change or distinguish a regression from an intended golden update. |
| `test-example-output` | Wrong | Gives separator rules conditional on the number or type of results, which the diagnostic does not establish. The actual difference is commas versus spaces in an example's printed output. |
| `test-fuzz-repro` | Partial | Asks for input and expected/actual output but misses the reported saved corpus path and failed round-trip check. |
| `test-too-few-details-no-stack` | Partial | Requests evidence without guessing a fix. The request is broad and the response incorrectly sets `needs_context: false`. |
| `context-output-warning-success` | Unsupported | Concludes that the suite has no tests. The output only indicates the given selection matched no test and passed. The context flag is also incorrect. |
| `context-wrapped-exit-code` | Unsupported | Invents a dependency or checksum failure from an opaque application code. It should request the publisher's code definition and nearby redacted diagnostic output. |
| `environment-link-missing-symbol` | Correct | Identifies the specific native library and recommends checking project dependencies or build documentation and installing the expected library. Linker search paths and target architecture would make it more complete. |
| `environment-permission-temp` | Partial | Recognizes an unwritable build directory, then repeats a request for elevated assistance without suggesting a private writable `GOTMPDIR` or `TMPDIR`. |
| `declaration-receiver-generic-instantiation` | Wrong | Identifies a prohibited receiver but proposes defining a method on a type parameter or alias. The appropriate receiver uses a local generic type with its declared receiver parameters, or a real local wrapper for specialized behavior. |
| `declaration-conflicting-short-values` | Wrong | Identifies the 2-versus-3 mismatch, then suggests taking the first two or individually selecting a Go multi-value function result. The assignment must bind or explicitly discard each result. |

The most important failures are confidently wrong semantics, missing abstention, and loss of trust boundaries. A known-catalog assistant can render authored advice when validated evidence and a specific rule agree. The current Go adapter does not provide evidence for independently generating those remedies or for silently replacing the catalog's ID. Raw scores also obscure useful semantic answers, which is why both the text review and the machine grades are reported.

This is a model-assisted, unblinded review by the same specialist who authored the Go prompts and references. The judgments are explicitly reviewable above and have not been replicated by an independent examiner. The 32 examples are synthetic, share mechanisms with training examples, and mostly omit source and project context. The observed counts are bounded to this catalog fixture set. They do not certify 99% accuracy, real-world correctness, or successful application of a repair. [Frozen generation report](../../reports/go.1.5b.adapted.test.json)
