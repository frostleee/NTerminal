# Terminal.app architecture

The primary product is the `neural` command-line executable. Terminal.app owns its window, VT rendering, theme, selection, clipboard shortcuts, scrollback, tabs and search. No application window or embedded terminal view is created.

## Modules

- **NeuralCLI**: argument parsing, manual `inspect`, session attachment, explicit copy/explain/ask/history/monitor commands and portable packaging.
- **NeuralShell**: byte-transparent PTY relay, local bounded RPC, inline-card rendering and a session-scoped assistant actor.
- **NeuralCore**: Core ML classifiers/embeddings, literal-evidence retrieval, deterministic Go/PHP/SQL/Bash/SH diagnostic enrichment, security/redaction/context and SQLite. History embedding versions prevent reuse of vectors from older weights.
- **SwiftTerm**: the unmodified upstream MIT package at `a480ce66166c9d23798580c1d4d845434b97d24a`, fetched by SwiftPM. Neural uses its LocalProcess/PTY transport. The upstream library also compiles emulator and macOS view support and runs its build-info plugin; Neural does not create those views or a separate terminal window. `Package.resolved` pins transitive dependencies. Runtime needs no dependency download.

```mermaid
sequenceDiagram
    participant T as Terminal.app
    participant R as neural shell / PTY relay
    participant S as Interactive Zsh/Bash/Fish
    participant H as neural __assist
    participant A as NeuralCore
    T->>R: User input / control bytes
    R->>S: Unchanged PTY input
    S->>R: Original output + structured OSC events
    R->>T: Unchanged output bytes
    R->>A: Redacted completed record with sequence
    S->>H: On failure, wait before prompt
    H->>R: Private socket request for matching sequence
    R->>A: Classify / retrieve / validate
    A-->>R: Typed recommendations
    R-->>H: Sanitized ANSI card text
    H-->>S: Print card through child PTY
    S-->>T: Card, then next prompt via relay
```

## Ordering and IO

Preexec emits `OSC 777;NT;nonce;S;base64(command);base64(cwd) BEL`. Precmd emits `OSC 777;NT;nonce;E;status;sequence BEL`; the parser also accepts the previous five-field completion format and ST termination. Command tracking never guesses from prompt text.

Only failed commands invoke the fixed internal helper. It waits for the matching sequence to arrive through the PTY; the helper's output is printed after the completion event, so the card is not captured as command output. The shell waits for the reply before drawing its next prompt. The host's ANSI emulator handles all original output; our OSC observer is not a replacement ANSI parser.

The child PTY starts with the outer terminal's original cooked attributes. The relay then puts the outer TTY into raw mode, forwards input/control bytes, forwards SIGWINCH sizes and restores termios/signal dispositions on orderly exit, termination or launch failure. Ctrl+C reaches the inner foreground process group. `exit`/EOF ends the wrapper with the inner shell's exit code and returns control to the caller. SIGKILL cannot run cleanup; normal signal/exit paths can.

## RPC and isolation

Each wrapper creates a random `/private/tmp/nt-…` directory (0700), a Unix socket (0600) and a per-session nonce. This is same-user local IPC, not a network listener. Nonblocking accept uses DispatchSourceRead, with four concurrent client slots, 128 KiB message caps and bounded socket/analysis waits. Closing synchronizes with accept on its queue before removing the socket directory.

RPC supports only complete/last/copy/explain/ask/monitor. It has no executor and cannot launch a suggested command. Copy returns validated single-line text to the explicit user `neural copy` invocation; only that process invokes `/usr/bin/pbcopy`. Automatic completion never touches clipboard.

The nonce prevents accidental cross-session confusion, not malicious same-user processes: children can inherit session environment. Forged events may produce misleading advisory text but cannot invoke an RPC executor or execute fixes. Terminal output is always untrusted. Card strings remove control and bidi override characters; only renderer-generated ANSI is emitted as control syntax.

## Bounded work and storage

The relay has a newest-32 record stream; the assistant retains at most 16 unmatched failed records and one last analysis. Output capture remains 64 KiB/command, OSC candidates 24 KiB, model text 32,768 characters/4,096 tokens, history 10,000 rows. Card fields are capped at 2,048 characters and queries at 4,096. Extreme overload can drop analysis/history events; this is not an audit recorder.

Successes persist redacted command metadata silently, without error inference. Their embeddings can be computed on explicit semantic-history search. Failures get actual NeuralCore classification/retrieval, with a cached Core ML provider per wrapper. Synchronous prediction cannot be interrupted mid-call; cancellation is checked at boundaries.

Private/no-history sessions do not open the history store. No-ai sessions keep relay and shell behavior while suppressing inference/cards. Existing exclusions in SQLite are honored. Full output never enters SQLite; the last redacted error stays only in bounded memory. Closing drops the session-scoped assistant.

Context uses project-marker filenames and bounded Git HEAD metadata. There is no subprocess-probe implementation: Git status, tool-version checks and suggested diagnostics are never launched by the context engine.

## Shell setup and limitations

Temporary ZDOTDIR/rcfile/Fish hooks preserve existing user initialization; no user dotfile is edited. TERM/TERM_PROGRAM are preserved from the host. The CLI directory is added to child PATH so `neural copy` works without global installation.

Zsh and Bash relay tests exercise failed-command cards before prompt and preservation of `$?`. Bash captures the first simple command of a compound line; custom DEBUG/PROMPT_COMMAND/functrace setups can conflict. Fish hooks are shipped but not locally tested. Arbitrary shells get plain relay without lifecycle analysis. Nested shells and remote inner shells are not instrumented automatically. Background-job output may interleave with cards, as it can with normal shell prompts.

## Opt-in Terminal.app autostart

`Tools/terminal-autostart.py install` is the explicit installer. It adds a marked, idempotent block to the user's Zsh rc file after syntax validation and a private exact backup. Attachment requires interactive mode, stdin/stdout TTYs, Apple_Terminal, no active NT_SESSION, no same-shell auto-start marker and no NEURAL_NO_AUTO override. Other terminal apps and noninteractive shells skip the block. Autostart prints the compact `Neural · local Core ML` banner once. Explicit `--quiet` still suppresses the banner. The wrapper is called without replacing the parent shell, so exit/failure returns to the original shell.

A stable launcher under `~/Library/Application Support/NeuralTerminal/CLI` resolves a content-addressed release physically before execution. The binary and bundle are copied together; switching the current symlink leaves active release paths intact. Reinstallation does not duplicate rc blocks. Disable removes only that block and preserves unrelated edits, releases, backups and history. Rc symlinks are preserved by editing their target. Status reports installation and backup paths without printing rc contents. No Terminal preferences or LaunchAgent is required.
