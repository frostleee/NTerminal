# Neural Terminal

[![CI](https://img.shields.io/github/actions/workflow/status/frostleee/NTerminal/ci.yml?branch=main&label=CI&logo=github)](https://github.com/frostleee/NTerminal/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/frostleee/NTerminal?color=blue)](https://github.com/frostleee/NTerminal/releases/latest)
[![License: MIT](https://img.shields.io/github/license/frostleee/NTerminal?color=blue)](https://github.com/frostleee/NTerminal/blob/main/LICENSE)

**Offline error assistance inside the standard macOS Terminal.app.**

[Русская инструкция](README.ru.md) · [Architecture](ARCHITECTURE.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md)

Neural attaches to an interactive shell, observes structured command-completion events and prints a colored card when a command fails. It uses small bundled Core ML models and a local knowledge base. It does not replace Terminal.app, contact an AI service, or execute suggested commands.

The interface is English. Models and synthetic training data are included. Swift Package Manager downloads SwiftTerm and its transitive dependencies during the first source build; the application runs offline afterward.

## What works

- Zsh and Bash command lifecycle, exit status and bounded error-output capture.
- Inline cards with likely causes, diagnostic commands, deterministic risk and source links.
- Local command/error/intent/risk classifiers and learned embeddings, with honest Unknown/Unavailable states.
- 149 authored knowledge entries for Git, Docker, Kubernetes, Node.js, Python, Go, Rust, PHP, SQL, Bash, POSIX sh and system errors.
- Go compiler cards extract mismatched types, undefined names, unused declarations/imports and syntax details from the first source diagnostic, including its file and line. This is deterministic output parsing, not source-code generation; source files are not read or edited.
- Explicit copy/explain commands, natural-language templates and semantic history in SQLite.
- Private/no-history/no-ai modes; selectable Core ML compute configuration and measured model metrics.
- Reversible, Terminal.app-only Zsh autostart with backups and stable per-user installation.

Terminal.app owns rendering, windows, tabs, themes, fonts, scrollback, search and normal Copy/Paste. Neural forwards the original PTY byte stream and never inserts or runs a recommendation automatically.

## Assistant examples

These images render actual colored output captured with `neural inspect` from
version 0.1.0, using real Go, PHP and SQLite errors. They are output captures,
not desktop screenshots; Terminal.app colors and fonts depend on your profile.
The same Core ML assistant is shipped in 0.2.0.

### Go: incompatible types

![Go type error with concrete expected and actual types](docs/images/go-error.png)

### PHP: argument type mismatch

![PHP argument type mismatch with a safe recommendation](docs/images/php-error.png)

### SQL: missing table

![SQL missing table with schema and migration checks](docs/images/sql-error.png)

## Requirements

| Component | Requirement |
| --- | --- |
| Operating system | macOS 15 or later; other operating systems are unsupported |
| Build toolchain | Swift 6.2+ and the macOS SDK, normally supplied by Xcode |
| Validated hardware | Apple M1 Pro, arm64; Intel has not been validated |
| Python | Python 3.9+ for the optional autostart installer/tests; not needed for manual attachment |
| Network | Required to fetch source dependencies initially; not required to run the built application |

Check your setup:

```sh
sw_vers
xcode-select -p
swift --version
python3 --version
```

If the tools are missing, install Xcode or compatible Apple developer tools and select that toolchain. The Swift version must meet the package manifest requirement. Terminal.app's colors and font remain your existing profile settings.

## Quick start from source

Clone the repository and build version 0.2.0:

```sh
git clone https://github.com/frostleee/NTerminal.git
cd NTerminal
bash Tools/build-cli.sh release
./dist/neural shell
```

The first command automatically downloads dependencies, then builds an optimized, ad-hoc-signed CLI and copies its resource bundle into `dist/`. The second command attaches inside your current Terminal.app window. You should see:

```text
Neural · local Core ML
```

Continue using your shell normally. Successful commands stay silent; a failed command can produce a card before the next prompt. Type `exit` to leave the wrapper and return to the parent shell. Manual attachment does not modify dotfiles or install a daemon.

Alternatively, start the launcher explicitly in Terminal.app:

```sh
open -a Terminal 'dist/Neural Terminal.command'
```

For a debug build use `bash Tools/build-cli.sh debug`. Build products are local generated files and are excluded from Git.

## Using a binary release ZIP

If the repository owner publishes a release asset for your architecture, extract the
ZIP and open Terminal.app in the extracted directory containing `neural`:

```sh
./neural --version
./neural shell
```

Keep the adjacent resource bundle intact. Manual use of the binary does not require
building Swift sources. The archive includes the Python autostart installer; with
Python 3.9+ available, enable it from that same extracted directory:

```sh
python3 Tools/terminal-autostart.py install
```

The installer detects the archive layout automatically. Source builds use `dist/`
instead. Releases are ad-hoc signed and not notarized; only run artifacts you trust.
There is no automatic update/download mechanism.

## Automatic attachment in new windows and tabs

After building:

```sh
python3 Tools/terminal-autostart.py install
python3 Tools/terminal-autostart.py status
```

The installer:

1. Copies the executable and model bundle into a content-addressed release under `~/Library/Application Support/NeuralTerminal/CLI`.
2. Creates an exact private backup of your existing `.zshrc`.
3. Validates Zsh syntax and adds one clearly marked startup block, preserving existing content, permissions and rc symlinks.
4. Attaches only when Zsh is interactive, stdin/stdout are TTYs, `TERM_PROGRAM=Apple_Terminal`, and no Neural session is already active.

Open a **new** Terminal.app window or tab. No manual `neural shell` is needed. Existing sessions retain their current release. Reinstallation updates the stable launcher without duplicating startup blocks or deleting release paths used by active sessions. Moving or deleting the checkout does not uninstall this stable copy.

A custom Zsh configuration directory can be selected explicitly:

```sh
python3 Tools/terminal-autostart.py install --zdotdir "$HOME/.config/zsh"
```

The installer also honors an existing `ZDOTDIR` environment variable. Autostart installation currently supports Zsh only. Bash remains available for explicit attachment using `--shell /bin/bash`. Other terminal apps and noninteractive scripts skip the managed block. No Terminal profile, system shell, LaunchAgent or root-level setting is changed.

### Update, disable and remove

To update after pulling changes:

```sh
bash Tools/build-cli.sh release
python3 Tools/terminal-autostart.py install
```

Open a new tab to use the new release. To disable future automatic attachment:

```sh
python3 Tools/terminal-autostart.py disable
```

Only the managed block is removed. Later edits to `.zshrc`, current sessions, backups and history remain. `NEURAL_NO_AUTO=1` skips attachment in a newly invoked shell; `exit` detaches the current wrapper without immediately reconnecting. Use `--quiet` with manual attachment to hide the compact banner.

Disabling is not data deletion. If you also want to remove installed files/history, first close attached sessions, then review the `CLI`, `history.sqlite`, `history.sqlite-wal` and `history.sqlite-shm` paths under `~/Library/Application Support/NeuralTerminal/`. Keep any rc backups you need. The installer deliberately does not erase these automatically.

## Assistant cards

A card contains the original command, exit code, model confidence/backend, evidence-based explanation, diagnostic commands, risk and recommendation source. Illustrative layout:

```text
╭──────────────────────────────────────────────────────────────────────╮
│ ✦ Neural Assistant · Listener port occupied                           │
│ Port 5432 is already in use. Identify the process listening on it.    │
│                                                                      │
│ Diagnostic 1 · read-only                                              │
│ lsof -nP -iTCP:5432 -sTCP:LISTEN                                        │
│ neural copy 1  ·  neural explain 1                                    │
│                                                                      │
│ Local · recommendations are never run automatically                   │
╰──────────────────────────────────────────────────────────────────────╯
```

A port number alone does not identify PostgreSQL or another service. Inspect the listener before deciding what to stop. Risk labels are advisory: local aliases, executables and configuration can affect command behavior.

All application-authored output is English. Original terminal output, saved commands and queries remain data and are not translated. Cards wrap to 24–120 columns and use Unicode cell widths. `--color auto|always|never` controls card styling; `NO_COLOR` disables automatic card colors. Colors do not replace risk text.

## Commands

Inside an attached session, the executable directory is added to PATH. Outside one, use `./dist/neural` or the stable launcher's absolute path.

| Command | Behavior |
| --- | --- |
| `neural shell` | Start an attached interactive shell |
| `neural last` | Repeat the last card in this session |
| `neural explain 1` | Explain recommendation 1 and its deterministic risk |
| `neural copy 1` | Copy recommendation 1 to the clipboard; never insert or execute it |
| `neural ask "show listening ports"` | Classify a task and present reviewed templates |
| `neural monitor` | Show this session's model calls, timings and compute plans |
| `neural history --failures` | List failed commands from local history |
| `neural history --project` | Restrict history to the current directory |
| `neural history "docker containers"` | Search history using local embeddings |
| `neural inspect --command 'git merge feature' --exit-code 1` | Analyze a log supplied through stdin; do not execute the command |
| `neural benchmark` | Measure all compute configurations and print JSON |
| `neural --help` | Full CLI syntax |

Copy/explain accept indices 1–3. Session commands such as last/copy/explain/ask/monitor require attachment. `inspect` does not update the session's last recommendation, so a subsequent `neural copy` still refers to the previous session card. History timestamps use ISO 8601.

Examples of task queries:

```sh
neural ask "show uncommitted changes"
neural ask "find stopped docker containers"
neural ask "show recent kubernetes errors"
neural ask "find largest files here"
```

The palette uses a small intent classifier and fixed templates, not a general-purpose chatbot. Low-confidence intent returns Unknown rather than inventing a command.

### Session options

```sh
./dist/neural shell --private
./dist/neural shell --no-history
./dist/neural shell --no-ai
./dist/neural shell --quiet --color never
./dist/neural shell --shell /bin/bash
./dist/neural shell --compute cpuAndNeuralEngine
```

| Option | Effect |
| --- | --- |
| `--private`, `--no-history` | Do not open/write the history store for this wrapper |
| `--no-ai` | No automatic inference or error cards; shell/relay still work |
| `--quiet` | Suppress only the startup banner |
| `--shell /absolute/path` | Select an executable shell; defaults to `$SHELL` or `/bin/zsh` |
| `--compute cpuOnly` | CPU-only, the measured default for these compact models |
| `--compute cpuAndGPU` | Permit CPU and GPU |
| `--compute cpuAndNeuralEngine` | Permit CPU and ANE |
| `--compute all` | Permit all Core ML compute units |

`--no-ai` can still save redacted history unless combined with private/no-history. Selecting ANE does not prove that every operation ran there. A non-CPU model load failure retries CPU; unavailable metrics are not fabricated.

## Safe checks

Run these in a newly attached tab. They do not change a repository or start containers.

A real Git error:

```sh
git --git-dir=/dev/null status
```

If Docker CLI is installed, point one read-only invocation at a deliberately missing socket:

```sh
docker --host unix:///tmp/neural-test-missing.sock info
```

To test a particular diagnostic without creating a real failure, supply a synthetic log:

```sh
printf 'CONFLICT (content): Merge conflict in main.go\n' |
  neural inspect --command 'git merge feature' --exit-code 1

printf 'Bind for 0.0.0.0:5432 failed: port is already allocated\n' |
  neural inspect --command 'docker compose up' --exit-code 1
```

These `inspect` examples do not run Git merge or Docker Compose. Real tool wording and locale may differ; an unfamiliar error can legitimately remain Unknown.

## Privacy, storage and offline operation

- SQLite is stored at `~/Library/Application Support/NeuralTerminal/history.sqlite` with redacted command metadata, exit status, timing and optional embeddings. Full output is never stored there.
- Last-error context stays in bounded memory. Raw terminal display/scrollback is preserved. Private mode does not disable Terminal.app's scrollback or the shell's own history files.
- Redaction is best effort. Avoid credentials in command arguments and do not assume every secret format is detected.
- Context reads project-marker filenames in the selected directory and bounded Git HEAD metadata. It does not read `.env`, SSH keys or credential stores, scan the whole disk, or run automatic Git-status/version probes.
- No telemetry, cloud AI transport, model download or background LaunchAgent is included. User-run network commands retain their normal behavior.
- The event stream and history are bounded; extreme overload can drop records. This is not an audit recorder or a shell security sandbox.

See [SECURITY.md](SECURITY.md) for the threat model and data boundaries.

## Models, ANE and measurements

Five real Core ML models are included: command/error/intent/risk softmax classifiers and a 64-dimensional learned LSA embedding projection. They are small experimental models trained on authored synthetic fixtures, not a pretrained LLM. Confidence scores are not calibrated probabilities. Do not treat tiny synthetic-set accuracy as production reliability.

CPU-only is the default based on the recorded compact-model measurements. `MLComputePlan` reports supported/preferred devices; ANE utilization is **Unavailable**. Prefer public evidence and real benchmarks over hardware claims.

- [Model definitions and evaluation](ML_MODELS.md)
- [Training and conversion](Tools/ModelTraining/README.md)
- [Go/PHP/SQL/Bash/SH quality report](Tools/ModelTraining/QUALITY.md)
- [ANE limitations](NEURAL_ENGINE.md)
- [Recorded benchmark JSON](Tools/benchmark-results.json) and [environment](Tools/benchmark-environment.json)

## Experimental local LLM training

Version 0.2.0 adds a separate, reproducible research workspace for PHP, Go, Bash,
POSIX sh, npm, Node.js and JavaScript. Seven QLoRA adapters were trained locally
with Qwen2.5-Coder-1.5B-Instruct (MLX 4-bit); authored datasets, evaluation code,
raw outputs and reviews are available in [Tools/LLMTraining](Tools/LLMTraining/README.md).

**The target of 99% correct diagnoses with safe, applicable advice was not met.**
Exact diagnosis scores range from 26.7% to 93.3% on 30–32 synthetic test cases per
specialist. These scores do not certify correct or safe fixes. See the
[experiment report](Tools/LLMTraining/EXPERIMENT_REPORT.md) for results and limits.
The adapters are not integrated into the CLI or included in release ZIPs; the
working assistant continues to use the bundled Core ML models and knowledge base.
Research dependencies and model downloads are optional and separate from the app.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `neural: command not found` | Attach with `./dist/neural shell`; PATH is extended only inside that session. |
| No automatic attachment | Run installer status; verify the new shell is interactive Zsh in Terminal.app and that the managed rc file is actually loaded. Existing tabs do not reload automatically. |
| No card | Check the command exit status and shell integration. Successful commands, no-ai sessions, unsupported shells and uncertain diagnoses may not produce the expected card. |
| Model backend is Unavailable | Keep the model bundle beside the executable. Restrictive sandboxes can also block native Core ML services; use a normal macOS terminal session. |
| `neural last` or `copy` cannot find a session | Run it inside the attached shell; session state is not shared globally across tabs. |
| Colors are absent | Check `NO_COLOR`, `TERM=dumb` and `--color`; redirected output is plain by default. |
| A tab uses the previous version | Open a new tab after rebuilding/reinstalling. Active sessions keep immutable release paths. |
| Background output interrupts a card | Background-job bytes are intentionally forwarded; cards do not hide or buffer them. |
| TTY looks broken after forcibly killing a process | Normal exits restore modes; SIGKILL cannot. Standard terminal recovery such as `stty sane` may be needed. |

Fish, Neovim, tmux, real SSH servers, unusual shell plugins, Intel hardware and long stress/thermal behavior need broader validation. Bash compound lines capture the first simple command; custom DEBUG/PROMPT_COMMAND hooks can conflict. Remote inner shells are not automatically instrumented.

## Development and releases

```sh
swift build
swift test
python3 Tools/test_terminal_autostart.py
bash Tools/package-release.sh
```

The package script creates an architecture-labelled ZIP and SHA-256 file under `releases/`, including the binary, bundle, both guides and license notices. It does not upload, tag, install autostart or publish anything. The macOS CI workflow checks builds, tests, packaging and a CLI smoke test; a hosted run has not happened until the repository is pushed.

[CONTRIBUTING.md](CONTRIBUTING.md) describes invariants and validation.
Generated products, IDE files, logs and local data are ignored. Keep model/data artifacts and `Package.resolved` in Git. SwiftTerm is pinned to an exact revision in `Package.swift`, and the lockfile records transitive versions. Downloaded sources and caches stay in `.build/` and are ignored.

## License

Application source and documentation use the [MIT license](LICENSE).

### Original data and model artifacts

SPDX-License-Identifier: CC0-1.0

The original synthetic fixtures, authored knowledge text and learned weights in
this repository are dedicated to the public domain under **CC0 1.0 Universal**.
To the extent possible under law, the contributors waive copyright and related
rights in these original data/model artifacts, under the terms and fallback
license of [CC0](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en).

This dedication covers:

- Original synthetic corpora/reference answers in `Tools/LLMTraining/specialists/`
- `Tools/ModelTraining/datasets/*.json`
- `Tools/ModelTraining/weights.npz`
- `Tools/ModelTraining/evaluation.json` and `embedding-evaluation.json`
- `Sources/NeuralCore/Resources/knowledge.json`
- `Sources/NeuralCore/Resources/Models/*`

These are authored synthetic examples, not real terminal history or user logs.
No external pretrained model or third-party dataset is redistributed. Documentation
URLs in knowledge records are references, not a license grant for material at those URLs.

### Third-party components

Neural uses the LocalProcess PTY API from
[migueldeicaza/SwiftTerm](https://github.com/migueldeicaza/SwiftTerm) at revision
`a480ce66166c9d23798580c1d4d845434b97d24a`. Its original MIT copyright and license are
retained in [licenses/SwiftTerm-LICENSE](licenses/SwiftTerm-LICENSE), also included in binary releases. SwiftPM fetches the unmodified upstream package; no SwiftTerm source copy is kept in this repository. Preserve the license when redistributing binaries containing this code. Transitive package versions are recorded in `Package.resolved`; their upstream checkouts retain their own licenses.

Foundation, Core ML, Accelerate, Darwin and SQLite are supplied by macOS and are not
copied into this repository or the release bundle. Optional numpy, coremltools and
protobuf packages are installed only for explicit model training and are not
redistributed in the CLI; see their upstream distributions for applicable licenses.
