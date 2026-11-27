#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
CONFIG="${1:-debug}"
case "$CONFIG" in debug|release) ;; *) printf 'Usage: bash Tools/build-cli.sh [debug|release]\n' >&2; exit 2 ;; esac
swift build -c "$CONFIG" --product neural
BIN=$(swift build -c "$CONFIG" --show-bin-path)
STAGING=$(mktemp -d "$PWD/.neural-dist.XXXXXX")
cleanup() { [ ! -d "$STAGING" ] || rm -rf -- "$STAGING"; }
trap cleanup EXIT
cp "$BIN/neural" "$STAGING/neural"
cp -R "$BIN/NeuralTerminal_NeuralCore.bundle" "$STAGING/"
cat > "$STAGING/Neural Terminal.command" <<'LAUNCHER'
#!/bin/bash
BASE=$(cd "$(dirname "$0")" && pwd)
exec "$BASE/neural" shell
LAUNCHER
chmod +x "$STAGING/neural" "$STAGING/Neural Terminal.command"
if [ "$CONFIG" = release ]; then /usr/bin/strip -S "$STAGING/neural"; fi
codesign --force --sign - "$STAGING/neural"
codesign --verify --strict "$STAGING/neural"
# Replace only generated output, keeping the previous distribution until the new one is complete.
if [ -L dist ]; then printf 'Refusing to replace a symlink at dist.\n' >&2; exit 1; fi
if [ -d dist ]; then mv dist "$STAGING.old"; fi
if ! mv "$STAGING" dist; then
    [ ! -d "$STAGING.old" ] || mv "$STAGING.old" dist
    exit 1
fi
[ ! -d "$STAGING.old" ] || rm -rf -- "$STAGING.old"
printf '%s\n' "$PWD/dist/neural" "$PWD/dist/Neural Terminal.command"
