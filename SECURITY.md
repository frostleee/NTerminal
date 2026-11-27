# Security and data handling

## No automatic execution

Terminal output, OSC events, imported data and model predictions are untrusted. Recommendations are rendered as text only. There is no automatic insertion, Return key, shell executor or remediation action. `neural copy N` is an explicit user command: it validates the selected line and invokes the fixed `/usr/bin/pbcopy` executable with that text on stdin. It never invokes a shell to interpret the recommendation.

`neural shell` starts the user's chosen shell and fixed session helpers. CLI context disables automatic subprocess probes: project detection reads names and bounded Git HEAD metadata, not Git status or tool-version commands. Commands such as lsof, npm or kubectl appearing in cards are not run. A user's ordinary typed commands and shell startup files remain under the user's control.

The helper RPC has only complete/last/copy/explain/ask/monitor actions. There is no execute endpoint. Automatic completion returns display text only and never accesses clipboard. Clipboard copy cannot be triggered by a complete reply. Recommendations from hostile error text are not parsed as instructions.

## Terminal and IPC boundaries

The relay forwards the original terminal byte stream without modification; it does not claim to sanitize arbitrary program output or replace Terminal.app's own escape-sequence handling. Separate card content removes C0/C1/DEL controls and bidi override characters; only renderer-authored ANSI can control card styling. Diagnostic copy payloads must pass the single-line/control-character validator.

Per-session IPC uses a random directory under /private/tmp (0700), a Unix socket (0600), a nonce, bounded messages and four client slots. It has no network listener. The nonce is not a same-user security sandbox: child processes can inherit it, and other programs running as the same user already have broad capabilities. Forged lifecycle events can mislead advisory output, but cannot create an executor endpoint.

The shell waits for a completion helper before drawing its prompt, which prevents normal prompt/card races. Requests have timeouts; late daemon results are never independently printed into a later interactive command. Background-job output can still interleave. Ctrl+C interrupts foreground jobs/helper waits through the PTY. Terminal modes are restored on orderly exit and handled termination signals; SIGKILL cannot run cleanup. If any terminal program is forcibly killed while raw mode is active, the standard `stty sane` recovery may be needed.

## Risk labels

The deterministic tokenizer recognizes operators and quotes, and flags deletion, disk writes, elevated privileges, Git force/reset/clean, Docker removal/prune/down, Kubernetes deletion, overwrite redirection, pipelines, substitution and expansions. Unknown executables/ambiguous syntax stay Unknown. Read-only is advisory, not a proof: aliases, functions, local configuration and external helpers can change behavior. The supplementary trained risk model in NeuralCore cannot authorize execution. `neural explain` displays deterministic consequences.

## Redaction and persistence

Redaction runs before inference and again before history writes. Patterns cover known key formats, JWT, Authorization headers, URL credentials, private-key blocks, sensitive assignments and common credential flags. Sizes are bounded and regex boundaries avoid the previously identified long-token quadratic case. Novel/positional/obfuscated secrets can escape detection; never claim complete secret detection.

The original display and Terminal.app scrollback remain unchanged. The assistant retains bounded redacted context in memory for its last card and unmatched records. Full command output is never stored in SQLite. Unrecognized OSC sequences are not treated as prompt text or tool instructions.

History remains at `~/Library/Application Support/NeuralTerminal/history.sqlite`: redacted command, timestamp, cwd, duration, exit code, categories and optional embeddings. The directory/database are created with modes 0700/0600. SQLite uses prepared statements and WAL. This is not encryption at rest. Terminal.app and the user's shell may maintain independent scrollback/history outside our privacy controls.

`--private` and `--no-history` do not open the history store for the new wrapper. Existing directory exclusions remain honored. `inspect` does not persist its input log. `--no-ai` performs no assistant inference and prints no error cards; it can still save redacted history unless private/no-history is also selected.

History is limited to 10,000 records. A newest-32 event stream and at most 16 unmatched failures bound memory; overload can drop events, so this is not an audit recorder. Unrelated existing SQLite state rows are left untouched. Removing the CLI does not automatically erase existing history or alter user dotfiles.

## Distribution

The build creates a local CLI executable, resource bundle and `.command` launcher. No .app, daemon, LaunchAgent, global installation, dotfile change, network service, root privilege or private Apple API is required. Build output uses an ad-hoc signature; distribution signing/notarization is pending. Review upstream SwiftTerm, shell hooks and knowledge changes as code before broad distribution.

## Explicit autostart installation

The optional installer changes `.zshrc` only when explicitly invoked. It validates Zsh syntax, stores the original bytes in a 0600 backup under a 0700 installation root, and modifies a marked block only. It preserves rc symlinks and existing file permissions. The block limits automatic attachment to interactive Terminal.app TTY sessions and prevents recursive attachment. It does not execute recommendations or alter Terminal profiles. Disable leaves later user edits and running sessions intact. LaunchAgents, root access and global shell changes are not used.

## Reporting a vulnerability

Use GitHub private vulnerability reporting when it is enabled for the published
repository. If it is unavailable, do not post live credentials, personal terminal
history or secret-bearing logs in a public issue. A nonsensitive issue can request
a private reporting route. Include a minimal synthetic reproduction, affected
version, macOS/Swift versions and expected versus actual behavior. No support
address or response-time commitment is assumed before publication.
