#!/usr/bin/env python3
"""Reversible Zsh autostart, scoped to interactive Apple Terminal sessions. Python 3.9+."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid

BEGIN = b'# >>> Neural Terminal autostart >>>'
END = b'# <<< Neural Terminal autostart <<<'
BUNDLE = 'NeuralTerminal_NeuralCore.bundle'


def managed_range(data):
    starts = [i for i, line in enumerate(data.splitlines(keepends=True)) if line.rstrip(b'\r\n') == BEGIN]
    ends = [i for i, line in enumerate(data.splitlines(keepends=True)) if line.rstrip(b'\r\n') == END]
    if not starts and not ends:
        return None
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        raise ValueError('The autostart markers are malformed. The file was not changed.')
    lines = data.splitlines(keepends=True)
    return sum(map(len, lines[:starts[0]])), sum(map(len, lines[:ends[0]+1]))


def block(launcher):
    path = shlex.quote(str(launcher))
    return (BEGIN.decode() + '\n'
        '# Added by Neural. NEURAL_NO_AUTO=1 disables this attachment.\n'
        'if [[ -o interactive && ${TERM_PROGRAM-} == Apple_Terminal \\\n'
        '      && -z ${NT_SESSION-} && -z ${_NEURAL_TERMINAL_AUTO_STARTED-} \\\n'
        '      && ${NEURAL_NO_AUTO-0} != 1 && -t 0 && -t 1 \\\n'
        '      && -x ' + path + ' ]]; then\n'
        '    typeset -g _NEURAL_TERMINAL_AUTO_STARTED=1\n'
        '    ' + path + ' shell --shell /bin/zsh\n'
        '    : # A helper failure or exit returns to the original shell.\n'
        'fi\n' + END.decode() + '\n').encode('utf-8')


def atomic_write(path, data, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.'+path.name+'.neural-', dir=str(path.parent))
    try:
        os.fchmod(fd, mode)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def validate_zsh(data):
    fd, name = tempfile.mkstemp(prefix='neural-zshrc-', suffix='.zsh')
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
        checked = subprocess.run(['/bin/zsh', '-n', name], capture_output=True)
        if checked.returncode:
            raise ValueError('Zsh syntax validation failed. The original .zshrc was not changed.')
    finally:
        os.unlink(name)


def layout(home, zdotdir=None):
    root = home / 'Library/Application Support/NeuralTerminal/CLI'
    rc = (zdotdir or home) / '.zshrc'
    # Preserve symlinks used by dotfile managers; edit their target atomically.
    target = rc.resolve()
    return root, rc, target


def release_digest(source):
    executable = source / 'neural'
    bundle = source / BUNDLE
    if not executable.is_file() or not os.access(executable, os.X_OK) or not bundle.is_dir():
        raise ValueError('The neural executable or resource bundle is missing. Run bash Tools/build-cli.sh first.')
    digest = hashlib.sha256()
    files = [executable] + sorted(p for p in bundle.rglob('*') if p.is_file())
    for path in files:
        digest.update(str(path.relative_to(source)).encode())
        with path.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1024*1024), b''):
                digest.update(chunk)
    return digest.hexdigest()[:20]


def install(home, source, zdotdir=None):
    root, rc, target = layout(home, zdotdir)
    original = target.read_bytes() if target.exists() else b''
    region = managed_range(original)
    content = block(root / 'neural')
    if region:
        updated = original[:region[0]] + content + original[region[1]:]
    else:
        updated = original + (b'' if not original or original.endswith(b'\n') else b'\n') + content
    validate_zsh(updated)
    version = release_digest(source)
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(root, 0o700)
    release = root / 'releases' / version
    if not release.exists():
        release.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        staging = release.parent / ('.stage-' + uuid.uuid4().hex)
        staging.mkdir(mode=0o700)
        try:
            shutil.copy2(source / 'neural', staging / 'neural')
            shutil.copytree(source / BUNDLE, staging / BUNDLE)
            os.replace(staging, release)
        finally:
            if staging.exists():
                shutil.rmtree(staging)
    # Resolve current physically before invoking the binary. Active sessions retain their old release.
    launcher = b'''#!/bin/sh
set -eu
NEURAL_CLI_DIRECTORY=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
NEURAL_CLI_RELEASE=$(CDPATH= cd -- "$NEURAL_CLI_DIRECTORY/current" && pwd -P)
exec "$NEURAL_CLI_RELEASE/neural" "$@"
'''
    atomic_write(root / 'neural', launcher, 0o700)
    link = root / ('.current-' + uuid.uuid4().hex)
    link.symlink_to(Path('releases') / version)
    os.replace(link, root / 'current')
    state_path = root / 'autostart.json'
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    backup = None
    if updated != original:
        backups = root / 'backups'
        backups.mkdir(mode=0o700, exist_ok=True)
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        backup = backups / (stamp + '-' + uuid.uuid4().hex[:8] + '.zshrc')
        atomic_write(backup, original)
        mode = stat.S_IMODE(target.stat().st_mode) if target.exists() else 0o600
        atomic_write(target, updated, mode)
        # Zsh uses a newer .zwc instead of its source: make this explicit source update newer.
        compiled = Path(str(rc) + '.zwc')
        if compiled.exists() and compiled.stat().st_mtime >= target.stat().st_mtime:
            newer = compiled.stat().st_mtime + 1
            os.utime(target, (newer, newer))
        state.setdefault('first_backup', str(backup))
    state.update(enabled=True, rc=str(rc), target=str(target), release=version,
                 launcher=str(root / 'neural'), last_backup=str(backup) if backup else state.get('last_backup'))
    atomic_write(state_path, (json.dumps(state, ensure_ascii=False, indent=2)+'\n').encode())
    return dict(enabled=True, rc=str(rc), launcher=str(root / 'neural'), backup=str(backup) if backup else None,
                changed=updated != original, release=version)


def disable(home, zdotdir=None):
    root, rc, target = layout(home, zdotdir)
    state_path = root / 'autostart.json'
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    if zdotdir is None and state.get('rc'):
        rc = Path(state['rc'])
        target = rc.resolve()
    original = target.read_bytes() if target.exists() else b''
    region = managed_range(original)
    if region:
        updated = original[:region[0]] + original[region[1]:]
        validate_zsh(updated)
        backup = root / 'backups' / ('before-disable-'+uuid.uuid4().hex[:8]+'.zshrc')
        atomic_write(backup, original)
        atomic_write(target, updated, stat.S_IMODE(target.stat().st_mode))
    state['enabled'] = False
    if root.exists():
        atomic_write(state_path, (json.dumps(state, ensure_ascii=False, indent=2)+'\n').encode())
    # Keep releases/backups/history and running sessions intact; never revert unrelated user edits.
    return dict(enabled=False, changed=region is not None, rc=str(rc), releases_retained=True)


def status(home, zdotdir=None):
    root, rc, target = layout(home, zdotdir)
    state_path = root / 'autostart.json'
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    if zdotdir is None and state.get('rc'):
        rc = Path(state['rc']); target = rc.resolve()
    enabled = bool(target.exists() and managed_range(target.read_bytes()))
    return dict(enabled=enabled, rc=str(rc), launcher=str(root / 'neural'),
                executable_ready=(root / 'current/neural').is_file(), backup=state.get('first_backup'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['install', 'disable', 'status'])
    package_root = Path(__file__).resolve().parents[1]
    # A source checkout uses dist/; a binary release keeps the executable beside Tools/.
    default_source = package_root if (package_root / 'neural').is_file() and (package_root / BUNDLE).is_dir() else package_root / 'dist'
    parser.add_argument('--source', type=Path, default=default_source)
    parser.add_argument('--home', type=Path, default=None, help='Override home for isolated tests; ignore inherited ZDOTDIR unless explicitly supplied.')
    parser.add_argument('--zdotdir', type=Path, default=None)
    args = parser.parse_args()
    home = (args.home or Path.home()).resolve()
    zdotdir = args.zdotdir
    # A test home must never inherit a real user's configuration directory.
    # Disable/status use the stored installation path unless explicitly overridden.
    if args.action == 'install' and zdotdir is None and args.home is None and os.environ.get('ZDOTDIR'):
        zdotdir = Path(os.environ['ZDOTDIR'])
    if args.action == 'install':
        result = install(home, args.source.resolve(), zdotdir)
    elif args.action == 'disable':
        result = disable(home, zdotdir)
    else:
        result = status(home, zdotdir)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        print('neural autostart: '+str(error), file=sys.stderr)
        sys.exit(1)
