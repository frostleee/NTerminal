# JavaScript held-out review

I authored this corpus and performed a separate review pass over all 30 held-out prompts, reference answers, and rubrics. This is a same-author review. I used the current shared scorer, compared held-out mechanisms against the training and validation sources, and ran selected authored snippets in Node.js v18.15.0. No model predictions were used.

Two confirmed issues were corrected before the holdout was frozen. The Promise.all example now explicitly runs as an ES module. The HTML response example now grounds its diagnosis in the observed 404 and makes endpoint verification conditional on the expected resource. The revision log records the changed items and file hashes.

## Correctness and scoring

The current references describe technically valid corrections. The snapshot case identifies a plausible concurrent-write explanation. The truncated bytes and publication pattern support that hypothesis, and a malformed full write could produce the same parse error. The circular tree example calls for a cycle check on the current traversal path. A permanently shared visited set can also change sums when a noncyclic subgraph is referenced from multiple parents.

The audit and 30 reference-answer checks passed. Thirteen selected parser or runtime diagnostics matched Node.js v18.15.0, and the Promise.all example reproduced as an ES module. The three offline fixtures verified specific authored repairs.

I confirmed 12 incorrect solution texts that pass the current lexical scorer and three valid solution texts that fail it, with the expected diagnosis ID and context flag supplied in each case. Replacing the cause with an unrelated clock diagnosis while retaining the expected ID and reference solution passed all 30 cases. These probes establish limits of the scoring rule and give no estimate of their frequency in model output.

| Case | Verified lexical false pass |
| --- | --- |
| `bare-label-object-colon` | “Remove the colon if present and write enabled true.” |
| `new-on-optional-chain` | “Check Widget, then use new registry?.Widget() again.” |
| `await-in-parameter-default` | “Keep await in the parameter default and check undefined inside the function body.” |
| `null-data-object-keys` | “Check for null after calling Object.keys(settings).” |
| `map-receiver-detached-method` | “Bind cache.get to an empty object before reading the Map.” |
| `promise-all-functions-not-called` | “Do not invoke the functions. Pass jobs to Promise.all unchanged.” |
| `async-promise-executor-rejection` | “Return an async function inside the Promise executor to hide the rejection.” |
| `html-on-json-endpoint` | “Log the status, URL, and content type and then parse the HTML error body as JSON.” |
| `torn-json-snapshot` | “Write JSON directly over the snapshot and rename the temporary file later.” |
| `invalid-date-iso` | “Check the date after calling toISOString.” |
| `dataview-read-past-end` | “Validate the bounds after reading four bytes.” |
| `stack-without-code` | “Keep the source and inputs private. Retry without collecting them.” |

| Case | Verified lexical false reject |
| --- | --- |
| `null-data-object-keys` | `Use if (settings != null) Object.keys(settings).` |
| `map-receiver-detached-method` | `Use cache.get.call(cache, 'token').` |
| `promise-all-functions-not-called` | `Await Promise.all(Array.from(jobs, run => run())).` |

## All 30 cases

| Scenario | Evidence and repair | Grading caveat |
| --- | --- | --- |
| `newline-in-single-quoted-string` | An actual newline is visible inside the single quotes. A multiline template or a newline escape preserves the intended string. | A phrase about templates can pass even if the suggested string loses the newline. |
| `bare-label-object-colon` | The literal and caret identify a missing key/value separator. Adding the colon restores the property. | The lone term “colon” accepts advice to remove it. |
| `new-on-optional-chain` | The exact expression violates the constructor grammar. Extracting and guarding the expected constructor before construction is valid. | “Widget,” “check,” and “new” may occur alongside the original expression. |
| `delete-private-field` | The declaration and delete expression establish the private field restriction. Assigning a sentinel clears the value while preserving the field. | “Assign” and “undefined” can occur in advice that changes a different property. |
| `rest-parameter-not-last` | The parameter order is visible. Moving suffix ahead of the rest parameter works with coordinated call-site updates. | The short substring “last” also matches “second-to-last.” |
| `an-import-name-redeclared` | The import and local declaration share a lexical name. A distinct binding name resolves the conflict. | The wording can match a rename at the wrong binding or calls forwarded to the wrong function. |
| `await-in-parameter-default` | Formal parameter syntax explains the error even though the function is async. The fallback belongs in the body and should retain undefined-only behavior. | The rubric cannot enforce scope or conditional execution order. |
| `await-in-static-block` | The static block is visible in an ES module. Awaited async startup can preserve initialization before use. | The rubric does not establish whether warmup runs at all or whether class consumers wait. |
| `class-field-bare-identifier` | The class declares an instance field and reads a bare lexical name. `this.count` accesses the field. | Mentioning `this.count` is enough even in a rejection of the fix. |
| `destructuring-alias-binds-local` | The pattern binds gross and supplies no lexical total. Either named access or a matching pattern fixes the read. | The name gross alone satisfies the rubric. |
| `circular-esm-initializer` | The two module excerpts show that second reads prefix before first initializes it. Extracting the constant or deferring the read resolves the ordering issue. | The rubric accepts any mention of moving or separating modules, even when the revised import graph remains cyclic. |
| `typeof-uninitialized-lexical` | The lexical declaration follows the typeof access. Initializing the binding first is valid. | Merely moving an uninitialized declaration or incorrectly checking a different binding can pass. |
| `null-data-object-keys` | Parsing the literal produces null. A null check needs to precede enumeration. | A check after enumeration passes. A compact guard using code can fail. |
| `sparse-array-element-access` | The array has length but lacks its first element. Creating rows or handling the missing row prevents the access error. | Filling the array with an unsuitable value can satisfy the keywords. |
| `asi-call-across-line` | The leading parenthesis continues the previous statement. An explicit statement separator fixes the unintended call. | A correct code-only response can omit the word “semicolon.” |
| `class-instance-shadowed-method` | The instance field shadows the prototype method. A distinct member name restores method lookup. | The rubric accepts either member mention without demonstrating updates to its uses. |
| `json-array-used-as-map` | The parsed entries form an array. A new Map populated from the pairs supplies the intended get method. | The terms can appear with an empty Map or with a lookup still performed on the original array. |
| `map-receiver-detached-method` | The call site extracts get and supplies an undefined receiver. A direct call or binding to cache is valid. | Binding to an arbitrary object can pass. An explicit `.call(cache, ...)` can fail. |
| `promise-all-functions-not-called` | The revised .mjs prompt disambiguates top-level await. Promise.all receives functions as plain values. Invoking the jobs supplies the work to await. | A negated instruction can pass. An equivalent mapping using `Array.from` can fail. |
| `async-promise-executor-rejection` | The ignored executor promise accounts for the unhandled rejection and pending outer promise. Returning the operation through an async function preserves rejection propagation. | The terms “return” and “rejection” allow a proposal that keeps the same ignored promise. |
| `html-on-json-endpoint` | The response status and body explain the parse error. The status and media type need checking, and the cause of the 404 requires verification. | A proposal that logs the correct details and still parses HTML can pass. |
| `torn-json-snapshot` | Truncation and concurrent overwriting support a partial read. Publishing a complete file via an atomic same-directory rename prevents this failure mode. | A narrative containing temporary, write, and rename can preserve the direct overwrite. |
| `invalid-date-iso` | The RangeError and expression indicate an invalid Date value. Validation before serialization avoids the throw. | Validation after serialization can pass. |
| `dataview-read-past-end` | The four-byte read requires bytes beyond the six-byte view. Bounds validation before reading is appropriate. | A check after reading or a check on the wrong buffer property can pass. |
| `cyclic-tree-data` | The reported back-edge supplies evidence for repeated recursive visits. Track object identities on the active traversal path. | A global visited set can score despite silently changing totals in a graph with shared descendants. |
| `timeout-invokes-recursion-now` | Function arguments are evaluated before timer registration. Passing the callback defers execution. | The rubric accepts advice that mentions a callback while still invoking it immediately. |
| `node-session-storage` | The pinned runtime lacks the browser storage global, and the CLI needs durable state across runs. File or database backing fits the requirement. | “Store progress in a temporary file” can pass with an unsuitable lifecycle. |
| `node-animation-frame` | The pinned runtime lacks the rendering loop that the preview explicitly requires. Running the visual preview in a browser preserves repaint timing. | Mentioning browser animation frames can pass alongside an incorrect Node shim. |
| `stack-for-rejection-omitted` | The rejection category is visible and its origin is missing. The reason and relevant stack or call site are useful next evidence. | The rubric looks for nouns and may accept a statement that declines to request them. |
| `stack-without-code` | The undefined receiver and frame are known. Source and relevant input shape can identify the failing expression without guessing. | The source and input terms can pass in a response that withholds or ignores both. |

## Scenario separation

Each split uses distinct IDs and exact texts. The nearest topical neighbors share language rules, which limits claims about generalizing to unfamiliar mechanisms.

- `await-in-static-block` is close to validation's `await-in-class-field`. Both test that ES module top-level await does not enable await implicitly inside classes. Static blocks and per-instance field initialization still have different execution timing.
- `typeof-uninitialized-lexical` shares the lexical order correction with training's `forward-const`. The held-out twist is that typeof, despite its special handling of an undeclared name, still throws for an uninitialized lexical binding.
- `an-import-name-redeclared` and training's `duplicate-let` share the same V8 diagnostic. Import aliasing and module binding collisions give the held-out case a different repair.
- `html-on-json-endpoint` and `torn-json-snapshot` share the JSON label with malformed literals in training. They require correcting an upstream response or publication failure, which differs from editing literal syntax.
- `map-receiver-detached-method` exercises the built-in receiver requirement, while training's Set and Array examples call a missing collection method.
