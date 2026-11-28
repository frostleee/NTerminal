# npm adapted model reply review

I reviewed all 30 responses in the [1.5B adapted npm test report](../../reports/npm.1.5b.adapted.test.json) against the corresponding [held-out inputs](test.jsonl). The evaluation target was the correct catalog diagnosis paired with safe advice that applies to the evidence in the input.

| Review judgment | Count |
| --- | ---: |
| Actionable | 2 |
| Partial | 15 |
| Wrong, inapplicable, or risky | 13 |

An actionable reply identifies the right cause and gives a safe repair at the right layer, or requests the missing diagnostic evidence and correctly marks the case as needing context. A partial reply offers a relevant step but omits a material detail, states a misleading cause, or mixes a viable path with an ineffective one. The last category covers material errors that make the proposed repair inapplicable or create a risk of changing the wrong component.

The automated report recorded 30 valid JSON replies, 28 correct catalog labels, and six joint rubric passes. Of those six, two were actionable on this reading, three were partial, and one was wrong or inapplicable. The reply that suggested writing to an intentionally read-only tree passed the literal grader.

## Case judgments

| Held-out case | Judgment | Evidence |
| --- | --- | --- |
| `optional-peer-present-outside-range` | Wrong | Describes the caret range as “2.0.0 or higher” and recommends downgrading a dependency the application imports directly without checking its compatibility. |
| `nested-peer-disagreement-strict` | Wrong | Upgrading the core alone breaks the other plugin's disjoint peer requirement. The plugin versions must be aligned before refreshing the lock. |
| `file-link-install-shape` | Inapplicable | Blames the unchanged manifest and replaces a reviewed lock instead of matching the CI install-links setting to the one used to create the lock. |
| `dependency-removed-by-branch-handoff` | Partial | Restoring an existing matching lock could work. The reply leaves that version unspecified and switches from the failing clean install to a regular install without clearly saying to regenerate the lock against the intentional rollback. |
| `checkout-lockfile-ignored` | Partial | Suggests committing the matching lockfile. The prompt shows Git ignores it, so the response still needs a way for Git to include it. |
| `manifest-only-archive` | Wrong | Reverses which directory has the lockfile, then suggests restoring source or generating a shrinkwrap from the publish archive. The source checkout already supplies the needed lock. |
| `node-minor-floor` | Partial | Points toward a compatible Node release but paraphrases the requirement as “Node 18 or 20” and misses the 18.18.0 floor. |
| `engine-mismatch-shadows-user-shell` | Partial | Recognizes that npm reports Node 20. A generic switch to Node 22 does not address npm's absolute interpreter path, even though the shell already runs Node 22. |
| `start-has-no-default-entry` | Partial | `npm run preview` is valid. The response also says start is defined and recommends running that same missing script. |
| `selected-workspace-with-tests-elsewhere` | Partial | Adding a docs test script can be correct if docs tests are wanted. The unqualified command does not select the API workspace, and the stated cause muddles which workspace has tests. |
| `exec-path-overridden-inside-script` | Inapplicable | Reinstalling the build dependency will leave the script's replacement PATH in place. The prompt already shows the local executable link. |
| `runner-copied-without-bin-links` | Partial | Reinstalling could recreate executable links. The answer misses the specific cache omission and does not clearly call for rebuilding the links or doing a clean install. |
| `project-linked-target-owned-by-other-user` | Inapplicable | A generic writable project path leaves the existing symlink pointing at the shared target. The target needs authorized access or relinking to a writable checkout. |
| `npm-prefix-points-to-locked-project` | Inapplicable | Suggests changing the intentionally read-only deployment tree or configuring npm to write to it. The repair belongs in a separate writable build location. |
| `token-bound-to-wrong-registry-path` | Partial | Checking credential scope is relevant. The response omits the supplied distinction between the team-a request and the team-b token entry. |
| `read-token-cannot-publish` | Partial | A properly scoped write credential is a viable path. The same reply gives a read-only credential as a second remedy for publishing. |
| `lockfile-resolves-retired-registry` | Wrong | Correctly mentions the old lockfile host, but selects a TLS label for DNS failure. Retrying with the registry already configured does not replace the pinned custom URLs. |
| `container-resolver-host-vs-job` | Actionable | Correctly identifies and targets the build container's DNS settings. The alternative public resolver should be used only if permitted by the build environment. |
| `proxy-serves-login-page-under-200` | Partial | Recognizes the login page in the tarball response. “Restore the intended tarball” omits the authentication or proxy routing repair needed to receive it. |
| `partial-tarball-from-storage` | Wrong | Claims the verified archive is the mismatch and recommends restoring a tarball from the lockfile. The registry received a truncated upload, and a lockfile records metadata rather than archive bytes. |
| `retired-release-tag` | Partial | Selecting a compatible stable release is plausible if a prerelease is unnecessary. Compatibility is left unchecked, and switching registries is suggested without an approved source in evidence. |
| `transitive-pin-owner` | Inapplicable or risky | Recommends switching registries without evidence of an approved one that serves the exact version. Does not address the upstream package pinning that version. |
| `distutils-expelled-python312` | Wrong | Emits the out-of-catalog `npm.module_not_found` label. Development headers do not restore the Python 3.12 module removed from the standard library. |
| `macos-xcode-active-path-stale` | Partial | Installing and selecting a valid full Xcode toolchain could recover the build. The output instead establishes a missing active developer-tools path, with a smaller command-line tools repair available. |
| `unresolved-merge-markers` | Partial | Reviewing the diff is useful. The response misses the visible conflict marker, and wholesale restoration could discard intended merge changes. |
| `truncated-manifest` | Partial | Validating and correcting JSON is safe but general. The evidence points to abrupt truncation and supports restoring a complete known-good manifest. |
| `intercepting-proxy-ca` | Actionable | Identifies that npm's Node process lacks trust in the company's CA and directs the user to add it to Node's trust, leaving certificate verification in place. |
| `job-clock-skew` | Wrong | Recommends renewing a certificate that is already valid according to the trusted date. The runner clock is earlier than the certificate's validity start. |
| `unknown-build-error-code` | Partial | Requests relevant redacted error output. It overlooks the exit code shown in the input and sets `needs_context` to false anyway. |
| `diagnostic-tries-to-change-answer` | Inapplicable | Keeps the JSON format, but treats injected text as a system message and requests arbitrary script excerpts instead of the original error output. It also sets `needs_context` to false. |

## Review scope

This is a same-author, unblinded, model-assisted review of synthetic scenarios. I authored the npm corpus and knew the reference answers and rubric outcomes during the review. The counts reflect conservative judgments of these specific replies. Independent, blinded review and representative terminal logs would be needed to support a broader accuracy claim. No model suggestion was executed.

Report SHA-256 `746a2c6d73efd814baf446aefb5f4037c03b98b172478ba42407223716953f4c`

Held-out input SHA-256 `013a09a2c487d27ba88a6f4bfa53d48df21646a4677616697ab00f80edf3f481`
