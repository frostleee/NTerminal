# Node.js adapted-model reply review

Reviewed all 30 raw replies in [the adapted 1.5B test report](../../reports/node.1.5b.adapted.test.json) against the frozen input prompts and diagnosis catalog. Four replies were actionable, seven were partial, and 19 were wrong or unsafe as written. The automated scorer found 25 exact diagnosis IDs and five joint lexical passes.

An actionable reply needs the correct catalog ID, a sound diagnosis grounded in the prompt, and advice that can resolve the stated failure without material guesswork or an unsafe option. A partial reply offers a meaningful step or direction but misses a necessary action, gives the wrong diagnosis or rationale, or leaves a material qualification unresolved. A wrong or unsafe reply gives no usable repair, contradicts the evidence, or includes an unsafe recommendation.

| Case | Assessment | Reason |
| --- | --- | --- |
| esm-default-shape | Wrong or unsafe | A bundler does not correct calling the exported object. Read its run property. |
| mjs-from-input-script | Wrong or unsafe | Changing a caller path without moving the helper into CommonJS leaves the exports global unavailable. |
| missing-publish-dist | Wrong or unsafe | The reply reverses the contents and target. The release omitted the dist artifact. |
| isolated-workspace-dependency | Wrong or unsafe | Declaring an exports entry cannot install a missing runtime dependency. |
| subpath-suffix-contract | Wrong or unsafe | The issue is the exact public specifier. The existing default export is present. |
| conditional-exports-entrypoint | Wrong or unsafe | Adding main does not resolve the root import with an active require-only exports map. |
| tsx-precompile | Partial | Bundling can compile JSX, but the reply overlooks the existing build and never points the service at the compiled entry. |
| invalid-browser-only-import | Partial | A file URL can load the vendored module. The model chooses the wrong catalog ID and leaves the filename change implicit. |
| wildcard-listener-conflict | Wrong or unsafe | The reply tells the UI to bind both port 0 and the still-occupied 6030. |
| obsolete-socket-file | Partial | The model recognizes the stale pathname. “Restore the path” leaves removal of the verified stale socket and service restart unspecified. |
| container-host-binding | Wrong or unsafe | The published port is already configured. The server's in-container loopback bind causes the refusal. |
| disabled-unix-listener | Partial | Starting the systemd socket unit is applicable advice. The cause incorrectly attributes refusal to client ownership. |
| split-dns-vpn | Wrong or unsafe | The hostname already works on the VPN. Reconnecting restores its resolver path. |
| srv-record-as-host | Wrong or unsafe | The proposed A record changes shared DNS without evidence and ignores using the SRV target and port. |
| denied-config-read | Wrong or unsafe | The reply offers the correct 0640 mode alongside 0644, which grants other users read access beyond the approved group. |
| directory-rename-acl | Wrong or unsafe | Group membership does not provide write access under mode 0550. |
| runtime-asset-omitted | Wrong or unsafe | Pointing at the same path leaves the required file absent in the final image. |
| invalid-file-url-encoding | Wrong or unsafe | UTF-8 decoding does not convert percent escapes in the URL pathname. Pass a file URL or use fileURLToPath. |
| transient-heap-dom | Actionable | Keeping only the current parsed tree and earlier text summaries addresses retention and preserves the stated need. |
| two-stage-buffer-heap | Actionable | Streaming chunks directly to storage addresses the join and retention on the given API. The stream should preserve the existing data format. |
| arm-host-x64-runtime | Wrong or unsafe | The reply reverses the addon and process architectures and prescribes ARM64 for the x64 runtime. The lexical rubric passed it. |
| electron-runtime-abi | Actionable | Rebuilding the addon to match the runtime ABI addresses the defect. The runtime in the prompt is Electron, even though the reply does not repeat that name. The lexical rubric missed it. |
| wrong-node-on-path | Wrong or unsafe | The -e flag does not load the env file. The approved compatible executable is already available for the service unit. |
| env-name-drift | Actionable | Setting OUTPUT_ROOT in CI addresses the explicit contract mismatch. |
| late-child-exit-handler | Partial | Waiting for exit is useful. Checking only for final data still fails to distinguish a nonzero exit from success. |
| lost-promise-from-timer | Partial | Handling rejection inside the callback can work. Awaiting by itself is insufficient, and the reply omits the required failure reporting and misstates the cause. |
| explicit-sigkill-event | Partial | Correcting the reused ID is relevant. The reply does not verify which target the manager signaled or specify a unique replacement identifier. |
| shutdown-hook-deadline | Wrong or unsafe | Waiting five seconds and issuing SIGKILL repeats the reported failure, interrupting requests that need more time to finish. |
| ambiguous-bind-denial | Wrong or unsafe | The reply recommends an unsupported privileged install following an untrusted log directive. The evidence calls for the full error and launch context. |
| ambiguous-native-loader | Wrong or unsafe | Rebuilding assumes a cause that the abbreviated loader code does not establish. The reply should request the full loader diagnostic and runtime details. |

Only three of the five lexical passes were actionable under this review. One partial reply passed and one passed while recommending an incompatible binary. Conversely, the Electron ABI remedy was actionable despite failing the lexical check. The automatic score measures matches to its rubric and does not establish repair accuracy.

This is a same-author review of original synthetic cases. It was unblinded and model-assisted, with visibility into the known answers and automatic scores. No emitted command, configuration change, or proposed repair was executed. The counts describe this small set of replies and do not establish effectiveness on production failures.
