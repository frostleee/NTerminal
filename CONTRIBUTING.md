# Contributing

Start with [README.md](README.md), [ARCHITECTURE.md](ARCHITECTURE.md) and
[SECURITY.md](SECURITY.md). The application interface is English. Keep
[README.ru.md](README.ru.md) aligned when changing installation or usage.

## Local checks

Use macOS 15+ and Swift 6.2+ with the macOS SDK. Apple Silicon is the locally
validated architecture. Internet access is required for the initial SwiftPM dependency download.
Normal builds/tests do not install Python packages; the built CLI runs offline.

```sh
swift build
swift test
python3 Tools/test_terminal_autostart.py
bash Tools/build-cli.sh release
./dist/neural --help
```

The Swift tests start real PTYs, shells and Vim. Run them in a regular local macOS
session; a restrictive sandbox may deny PTY access or native Core ML services.
Do not weaken test expectations or invent model results to hide such a failure.
Fish is not part of the currently validated runtime matrix.

## Scope and invariants

- Terminal.app owns rendering and terminal UI. Keep this a CLI companion.
- Never execute or insert an AI recommendation automatically.
- Keep original PTY bytes separate from sanitized assistant presentation.
- Preserve exit codes, signals, resize behavior, TTY restoration and prompt/card ordering.
- Capture output only within structured command boundaries; keep context bounded.
- Persist redacted metadata, never raw output or credentials. Use synthetic fixtures.
- No dotfile changes or installation during a normal build, test or CLI invocation.
- Keep autostart reversible and scoped to interactive Terminal.app sessions.
- Keep Unknown/Unavailable honest. Compute-unit selection is not ANE utilization.

## Models and knowledge

Follow [the training guide](Tools/ModelTraining/README.md). Preserve train/validation/
test separation, record thresholds and report abstention coverage. Do not treat the
small synthetic evaluation as production quality. Re-evaluate history retrieval
after semantic weight changes and document migration needs.

Knowledge changes need a source URL, technology/category, bounded literal patterns,
applicability, diagnostic commands and risk. Do not use output text as executable
instructions. User-supplied values must be validated, not interpolated into a shell.

## Dependency updates

SwiftTerm is fetched unmodified from its upstream repository at the exact revision
in `Package.swift`. Retain `Package.resolved` to pin transitive versions and
[the MIT notice](licenses/SwiftTerm-LICENSE) for binary redistribution. Update the
revision and lockfile together, review upstream changes, and run all PTY tests
after updates. No package-manager download is needed at runtime.

## Pull requests

Explain the concrete behavior change and relevant checks. Include a synthetic
before/after example for classifier, recommendation or presentation changes.
Attach no real shell history, secret files, personal machine identifiers or
unredacted logs. Keep generated build output, editor state and environments out
of commits.
