"""Run fixed, offline npm checks against disposable copies of authored fixtures."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run_npm(npm, project, settings, *arguments, expected_error=None):
    result = subprocess.run(
        [
            npm,
            "--offline",
            "--ignore-scripts",
            "--no-audit",
            "--no-fund",
            "--no-update-notifier",
            "--cache", str(settings / "cache"),
            "--userconfig", str(settings / "user.npmrc"),
            "--globalconfig", str(settings / "global.npmrc"),
            *arguments,
        ],
        cwd=project,
        env={"PATH": os.environ["PATH"]},
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=30,
        check=False,
    )
    if expected_error is None and result.returncode != 0:
        raise RuntimeError(result.stdout)
    if expected_error is not None and (result.returncode == 0 or expected_error not in result.stdout):
        raise RuntimeError(f"Expected {expected_error!r}, got {result.returncode}:\n{result.stdout}")


def main():
    npm = shutil.which("npm")
    if npm is None:
        raise SystemExit("npm is required to verify the fixtures")
    with tempfile.TemporaryDirectory(prefix="npm-training-fixtures-") as temporary_directory:
        settings = Path(temporary_directory)
        project = settings / "project"
        project.mkdir()
        manifest = project / "package.json"

        shutil.copyfile(FIXTURES / "invalid-package.json.txt", manifest)
        run_npm(npm, project, settings, "pkg", "get", "name", expected_error="Invalid package.json")
        shutil.copyfile(FIXTURES / "package.json", manifest)
        run_npm(npm, project, settings, "pkg", "get", "name")
        print("npm rejected the manifest with a trailing comma and accepted the repaired file.")

        run_npm(npm, project, settings, "ci", expected_error="existing package-lock.json")
        shutil.copyfile(FIXTURES / "package-lock.json", project / "package-lock.json")
        run_npm(npm, project, settings, "ci")
        print("npm ci failed until the missing lockfile was restored.")

        vendor = project / "vendor" / "fixture-leaf"
        vendor.mkdir(parents=True)
        leaf = {"name": "fixture-leaf", "version": "1.0.0"}
        (vendor / "package.json").write_text(json.dumps(leaf), encoding="utf-8")
        package = json.loads(manifest.read_text(encoding="utf-8"))
        package["dependencies"] = {"fixture-leaf": "file:vendor/fixture-leaf"}
        manifest.write_text(json.dumps(package), encoding="utf-8")
        run_npm(npm, project, settings, "ci", expected_error="Missing: fixture-leaf")
        run_npm(npm, project, settings, "install", "--package-lock-only")
        run_npm(npm, project, settings, "ci")
        print("npm ci failed with a stale lockfile until npm install updated it.")


if __name__ == "__main__":
    main()
