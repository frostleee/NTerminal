"""Run three authored broken/fixed Go examples. No model output is executed."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

CASES = [
    (
        "generic map key",
        """package main
func main() {
    _ = map[[]string]int{}
}
""",
        """package main
func main() {
    m := map[[2]string]int{}
    m[[2]string{"one", "two"}] = 3
    println(m[[2]string{"one", "two"}])
}
""",
        r"invalid map key type \[\]string",
        "3",
    ),
    (
        "negative index",
        """package main
func main() {
    pages := []string{"first"}
    cursor := 0
    println(pages[cursor - 1])
}
""",
        """package main
func main() {
    pages := []string{"first"}
    cursor := 0
    previous := cursor - 1
    if previous < 0 || previous >= len(pages) {
        println("no previous page")
        return
    }
    println(pages[previous])
}
""",
        r"index out of range \[-1\]",
        "no previous page",
    ),
    (
        "unhashable interface key",
        """package main
func main() {
    counts := make(map[any]int)
    var key any = []string{"one", "two"}
    counts[key]++
    println(counts[key])
}
""",
        """package main
func main() {
    counts := make(map[[2]string]int)
    key := [2]string{"one", "two"}
    counts[key]++
    println(counts[key])
}
""",
        r"hash of unhashable type \[\]string",
        "1",
    ),
]


def main():
    go = shutil.which("go")
    if not go:
        raise SystemExit("Go is required to verify the example programs.")

    with tempfile.TemporaryDirectory(prefix="neural-go-fixtures-") as temporary:
        root = Path(temporary)
        environment = {
            **os.environ,
            "GO111MODULE": "off",
            "CGO_ENABLED": "0",
            "GOENV": "off",
            "GOFLAGS": "",
            "GOPROXY": "off",
            "GOTOOLCHAIN": "local",
            "GOCACHE": str(root / "cache"),
            "GOPATH": str(root / "workspace"),
            "GOWORK": "off",
        }
        version = subprocess.run(
            [go, "version"], cwd=root, env=environment, text=True,
            capture_output=True, check=True, timeout=15,
        )
        print(version.stdout.strip(), flush=True)

        for name, broken, fixed, diagnostic, expected in CASES:
            file = root / "main.go"
            file.write_text(broken, encoding="utf-8")
            failed = subprocess.run(
                [go, "run", file.name], cwd=root, env=environment, text=True,
                capture_output=True, timeout=90,
            )
            assert failed.returncode and re.search(diagnostic, failed.stderr), (name, failed)
            file.write_text(fixed, encoding="utf-8")
            passed = subprocess.run(
                [go, "run", file.name], cwd=root, env=environment, text=True,
                capture_output=True, check=True, timeout=90,
            )
            assert (passed.stdout + passed.stderr).strip() == expected, (name, passed)
            print(f"PASS {name}", flush=True)


if __name__ == "__main__":
    main()
