"""Run reviewed local fixtures with no dependencies or network access."""
from collections import namedtuple
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
Case = namedtuple('Case', ('broken', 'fixed', 'error_fragment', 'expected_stdout'))
CASES = (
    Case('module-mode/broken.js', 'module-mode/fixed.cjs', 'exports is not defined', '7'),
    Case('subpath/broken.mjs', 'subpath/fixed.mjs', 'ERR_PACKAGE_PATH_NOT_EXPORTED', 'indigo'),
    Case('file url/broken.mjs', 'file url/fixed.mjs', 'ENOENT', '{"ready":true}'),
)


def run_fixture(relative_path):
    relative_path = Path(relative_path)
    return subprocess.run(
        ['node', str(relative_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )


def verify():
    for case in CASES:
        broken = run_fixture(case.broken)
        if broken.returncode == 0 or case.error_fragment not in broken.stderr:
            raise SystemExit(f'{case.broken} did not reproduce the expected error:\n{broken.stderr}')
        fixed = run_fixture(case.fixed)
        if fixed.returncode != 0 or fixed.stdout.strip() != case.expected_stdout:
            raise SystemExit(f'{case.fixed} did not produce the expected result:\n{fixed.stderr}')
        print(f'{case.broken} -> {case.fixed}: passed')


if __name__ == '__main__':
    verify()
