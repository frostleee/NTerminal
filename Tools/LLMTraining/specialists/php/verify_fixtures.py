#!/usr/bin/env python3
"""Verify authored fixtures using PHP CLI or the already available PHP container."""

import argparse
import re
import shutil
import subprocess
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures"
CASES = {
    "intersection": (r"must be of type Countable&Iterator, ArrayObject given", "2\n"),
    "arrow-function": (r"Parse error:.*unexpected token", "positive\n"),
    "backed-enum": (r"not a valid backing value for enum Phase", "ready\ninvalid phase\n"),
}


def run_php(runner, source):
    return subprocess.run(runner, input=source, text=True, capture_output=True, timeout=15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", default="php:8.4-cli")
    args = parser.parse_args()
    php = shutil.which("php")
    if php:
        runner = [php, "-n"]
    else:
        docker = shutil.which("docker")
        if not docker:
            parser.error("PHP or Docker with a local PHP image is required")
        runner = [docker, "run", "--rm", "-i", "--pull", "never", "--network", "none", "--read-only", args.image, "php", "-n"]
    version = subprocess.run(runner + ["--version"], stdin=subprocess.DEVNULL, text=True, capture_output=True, timeout=15, check=True)
    print(version.stdout.splitlines()[0])
    for name, (expected_error, expected_output) in CASES.items():
        directory = FIXTURES / name
        broken = run_php(runner, (directory / "broken.php").read_text(encoding="utf-8"))
        if broken.returncode == 0 or not re.search(expected_error, broken.stdout + broken.stderr, re.IGNORECASE):
            raise AssertionError(f"{name}: unexpected output for broken fixture: {broken}")
        fixed = run_php(runner, (directory / "fixed.php").read_text(encoding="utf-8"))
        if fixed.returncode != 0 or fixed.stdout != expected_output or fixed.stderr:
            raise AssertionError(f"{name}: unexpected output for fixed fixture: {fixed}")
        print(f"PASS {name}: expected error and corrected output")


if __name__ == "__main__":
    main()
