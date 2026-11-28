"""Exercise trusted Bash fragments with the local interpreter in a temporary directory."""
import json
import re
import subprocess
import tempfile
from pathlib import Path

BASH = "/bin/bash"
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C"}
FIXTURES = (
    (
        "unset_input",
        "set -u\nprintf '%s\\n' \"$REGION\"\n",
        "set -u\nREGION=demo\nprintf '%s\\n' \"$REGION\"\n",
        r"REGION: unbound variable",
        "demo\n",
    ),
    (
        "decimal_input",
        "value=08\nprintf '%s\\n' \"$((value + 1))\"\n",
        "value=08\nprintf '%s\\n' \"$((10#$value + 1))\"\n",
        r"value too great for base",
        "9\n",
    ),
    (
        "arithmetic_status",
        "set -e\ni=0\nlet 'i++'\nprintf '%s\\n' \"$i\"\n",
        "set -e\ni=0\ni=$((i + 1))\nprintf '%s\\n' \"$i\"\n",
        None,
        "1\n",
    ),
)


def main():
    version = subprocess.check_output([BASH, "--version"], text=True, env=ENV, timeout=3)
    cases = []
    with tempfile.TemporaryDirectory(prefix="neural-bash-fixtures-") as directory:
        script = Path(directory) / "fixture.sh"
        for name, broken, fixed, error, stdout in FIXTURES:
            outcomes = []
            for source in (broken, fixed):
                script.write_text(source, encoding="utf-8")
                outcomes.append(subprocess.run(
                    [BASH, "--noprofile", "--norc", str(script)],
                    cwd=directory,
                    env=ENV,
                    capture_output=True,
                    text=True,
                    timeout=3,
                ))
            initial, repaired = outcomes
            if initial.returncode == 0 or (error and not re.search(error, initial.stderr)):
                raise AssertionError(f"{name} did not reproduce its expected failure")
            if repaired.returncode != 0 or repaired.stdout != stdout or repaired.stderr:
                raise AssertionError(f"{name} fix failed with {repaired}")
            cases.append({"id": name, "before_status": initial.returncode, "after_status": repaired.returncode})
    print(json.dumps({"bash": version.splitlines()[0], "fixtures": cases}, indent=2))


if __name__ == "__main__":
    main()
