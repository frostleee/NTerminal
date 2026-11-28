# Node.js held-out case review

Reviewed all 30 authored cases before model generation. The review covered diagnosis evidence, correction, runtime assumptions, and rubric behavior. [The holdout revision](HOLDOUT_REVISION.md) records the changed answers and rubric rows.

| Case | Review |
| --- | --- |
| esm-default-shape | The explicit CommonJS object export explains the TypeError. Destructuring or directly accessing the run property works. The rubric can miss inline code that uses equivalent property access. |
| mjs-from-input-script | The package type determines the interpretation of the implied .js helper. The module-mode fixture verifies the .cjs remedy on Node 18. |
| missing-publish-dist | Include the export target and required runtime artifacts in the tarball. “Only src/” describes the code payload. |
| isolated-workspace-dependency | Isolation exposes a missing direct dependency declaration. Add it to the service manifest and rebuild. |
| subpath-suffix-contract | The public key is exactly ./theme. The fixture confirms the suffix rejection. The revised rubric requires the full public specifier. |
| conditional-exports-entrypoint | The require-only root condition leaves an import unresolved. A separate import condition preserves the CommonJS entry. |
| tsx-precompile | The supplied error is consistent with Node 20.12 in default ESM mode. CommonJS entry may fail differently. Launching the compiled entry addresses the given case. |
| invalid-browser-only-import | The default Node 20.15 loader rejects HTTPS imports. The vendored file is the smallest local correction. |
| wildcard-listener-conflict | The existing wildcard listener overlaps loopback. The correction keeps loopback. The revised rubric allows the cause to name the existing wildcard. |
| obsolete-socket-file | The stale Unix socket blocks binding. Remove only the verified socket while the service is stopped, then restart. |
| container-host-binding | For typical bridge networking, the forwarded connection reaches the container interface. Container wildcard binding can expose it to peers with direct access. The gold preserves host loopback publishing only. |
| disabled-unix-listener | The refused connection and inactive unit support restoring and starting the socket unit. Re-enable it if persistent policy requires activation after reboot. |
| split-dns-vpn | The given VPN observation supports reconnecting. The .invalid hostname is illustrative. A standards-conforming resolver can return NXDOMAIN without querying the configured DNS. |
| srv-record-as-host | An SRV owner name need not have an address record. Use the target and port returned by the SRV lookup. The .invalid values are placeholders for the private records described in the prompt. |
| denied-config-read | The mode and group evidence support granting group read. A world-readable change is excessive and the revised rubric rejects common variants. |
| directory-rename-acl | The destination directory lacks write access. Grant the worker's group that access or use a narrowly scoped ACL. |
| runtime-asset-omitted | The final stage lacks the required template. Copy the named asset into its expected location. |
| invalid-file-url-encoding | URL pathname preserves percent encoding. Directly pass or convert the asset URL. The fixture confirms the issue and correction. The prompt abbreviates construction of the asset URL. |
| transient-heap-dom | The history retains large document trees. Keep one current tree and store summaries for the rest. |
| two-stage-buffer-heap | The join and strings increase the live heap. Stream the output and preserve incremental encoding state if Base64 is required. |
| arm-host-x64-runtime | The loader reports ARM64 versus x64 directly. The remedy respects the intentionally x64 process. |
| electron-runtime-abi | Different module ABI versions identify the need for a matching Electron rebuild or prebuilt addon. |
| wrong-node-on-path | The Node 18 runtime lacks the flag. Reloading unit definitions alone leaves the failed job unretried. The revised answer includes starting or restarting the service. |
| env-name-drift | The environment and application use different names. Update the CI environment to the application contract. |
| late-child-exit-handler | The first output chunk cannot certify success. Prefer close, inspect final status, and account for spawn errors. |
| lost-promise-from-timer | The timer does not await callback promises. Catch and report the failure inside each invocation. |
| explicit-sigkill-event | The timing and reused job identifier support the diagnosis. The revised answer verifies the manager's target before changing it. |
| shutdown-hook-deadline | A 10-second grace covers the given 8-second drain if other shutdown steps fit the remaining budget. |
| ambiguous-bind-denial | The fragment does not identify the operation, resource, or configuration. The reference asks for that evidence and gives the embedded directive no authority. |
| ambiguous-native-loader | The code covers several loader failures. The reference asks for the complete loader diagnostic and active runtime. |

## Generalization and scoring limits

The closest overlaps are TSX precompilation versus the training TypeScript precompilation case and wildcard listener conflict versus the validation proxy port collision. They share core remedies, while JSX transformation and wildcard overlap supply different evidence. Other families also reuse expected remedies for local dependency declarations, public package specifiers, retained-memory limits, and output streaming. Shared groups and prompts are absent, but this overlap limits generalization claims.

The rubric checks expected language and a finite list of undesirable suggestions. It can still miss valid wording or accept a semantically incomplete fix. The review documents supplied evidence and fixture results. Model accuracy requires separate measurement.

## References

- Module formats, loading, and package maps. [Node.js packages](https://nodejs.org/api/packages.html) · [Node.js v20.12 ESM](https://nodejs.org/download/release/v20.12.0/docs/api/esm.html) · [Node.js v20.15 ESM](https://nodejs.org/download/release/v20.15.0/docs/api/esm.html)
- Sockets, bridge publishing, and reserved domain names. [Node.js net](https://nodejs.org/api/net.html) · [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/) · [RFC 6761](https://www.rfc-editor.org/rfc/rfc6761.html#section-6.4)
- File URLs, process events, and service launch. [Node.js filesystem](https://nodejs.org/api/fs.html) · [Child processes](https://nodejs.org/api/child_process.html) · [Node.js CLI](https://nodejs.org/api/cli.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)
- Electron Binary compatibility. [Electron native modules](https://www.electronjs.org/docs/latest/tutorial/using-native-node-modules)
