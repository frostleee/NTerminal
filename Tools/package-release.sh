#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash Tools/build-cli.sh release
VERSION=$(./dist/neural --version | /usr/bin/awk '{print $2}')
ARCH=$(/usr/bin/uname -m)
case "$VERSION" in ''|*[!0-9.]*) printf 'Invalid CLI version.\n' >&2; exit 1 ;; esac
mkdir -p releases
NAME="neural-${VERSION}-macos-${ARCH}"
STAGING=$(mktemp -d "$PWD/.neural-dist.XXXXXX")
trap 'rm -rf -- "$STAGING"' EXIT
mkdir "$STAGING/$NAME"
cp -R dist/. "$STAGING/$NAME/"
cp LICENSE README.md README.ru.md CHANGELOG.md \
    ARCHITECTURE.md SECURITY.md ML_MODELS.md NEURAL_ENGINE.md CONTRIBUTING.md "$STAGING/$NAME/"
mkdir -p "$STAGING/$NAME/docs"
cp -R docs/images "$STAGING/$NAME/docs/"
mkdir -p "$STAGING/$NAME/Tools/ModelTraining" "$STAGING/$NAME/licenses"
cp Tools/terminal-autostart.py Tools/benchmark-results.json Tools/benchmark-environment.json "$STAGING/$NAME/Tools/"
cp Tools/ModelTraining/README.md Tools/ModelTraining/evaluation.json \
    Tools/ModelTraining/embedding-evaluation.json Tools/ModelTraining/language-evaluation.json \
    Tools/ModelTraining/dataset-audit.json Tools/ModelTraining/runtime-evaluation.json \
    Tools/ModelTraining/QUALITY.md "$STAGING/$NAME/Tools/ModelTraining/"
cp licenses/SwiftTerm-LICENSE "$STAGING/$NAME/licenses/"
/usr/bin/ditto -c -k --keepParent "$STAGING/$NAME" "releases/$NAME.zip"
(cd releases && /usr/bin/shasum -a 256 "$NAME.zip" > "$NAME.zip.sha256")
printf '%s\n' "$PWD/releases/$NAME.zip" "$PWD/releases/$NAME.zip.sha256"
