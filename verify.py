"""Run the offline Python checks and optionally build release files."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SUITES = ("nein", "release", "routing", "setup", "studio", "adaptive", "playground",
          "paraphrases", "semantic", "lite", "docs")


def run(*args):
    print("Checking", *args, flush=True)
    result = subprocess.run([sys.executable, "-I", "-B", *args], cwd=ROOT,
                            stdout=subprocess.PIPE)
    if result.returncode:
        sys.stdout.buffer.write(result.stdout)
        sys.exit(result.returncode)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, help="Create a new release directory after checks pass")
    dest = parser.parse_args().dist
    if dest and dest.exists():
        parser.error("Choose a new output directory")
    for suite in SUITES:
        run(f"test_{suite}.py")
    run("benchmark.py")
    for flags in [[], ["--independent"], ["--indonesian"], ["--transfer"], ["--challenge"]]:
        run("evaluate.py", *flags, "--check")
    run("nein.py", "--studio", "validate", "examples/release-brief")
    run("integrations/agent-reach/public_reach.py", "doctor")
    if dest:
        dest = dest.resolve()
        dest.mkdir()
        run("dashboard.py", "--check", "--html", str(dest / "benchmarks.html"))
        run("build_cli.py", str(dest / "nein.pyz"))
        run(str(dest / "nein.pyz"), "--doctor")
        with (dest / "SHA256SUMS.txt").open("x", encoding="ascii", newline="\n") as manifest:
            for name in ("nein.pyz", "benchmarks.html"):
                digest = hashlib.sha256((dest / name).read_bytes()).hexdigest()
                manifest.write(f"{digest}  {name}\n")
    else:
        run("dashboard.py", "--check")
    print("Offline Python checks passed.")


if __name__ == "__main__":
    main()
