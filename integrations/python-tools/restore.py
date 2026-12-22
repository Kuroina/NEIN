"""Restore one reviewed Python tool from the recorded wheel hashes."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import native


def restore(lock, runtime, tool):
    spec = native.resolve(tool, lock / f"{tool}.json")
    if spec["package"] != tool:
        raise ValueError("Runtime lock and requested tool disagree.")
    prefix = runtime / tool
    wheels = prefix / "wheels"
    target = prefix / "packages"
    if target.exists():
        raise ValueError("Choose an empty runtime root to preserve the existing install.")
    wheels.mkdir(parents=True, exist_ok=True)
    paths = []
    for record in spec["files"]:
        name, url = record["wheel"], record["url"]
        if (not re.fullmatch(r"[A-Za-z0-9_.+-]+\.whl", name)
                or not url.startswith("https://files.pythonhosted.org/packages/")
                or not url.endswith("/" + name)):
            raise ValueError("Unexpected wheel name or origin.")
        path = wheels / name
        if path.exists():
            content = path.read_bytes()
        else:
            request = urllib.request.Request(url, headers={"User-Agent": "NEIN-wheel-restore"})
            with urllib.request.urlopen(request, timeout=60) as response:
                content = response.read(150_000_001)
        if len(content) > 150_000_000 or hashlib.sha256(content).hexdigest() != record["sha256"]:
            raise ValueError(f"Wheel integrity mismatch: {name}.")
        if not path.exists():
            path.write_bytes(content)
        paths.append(path)
    subprocess.run([sys.executable, "-I", "-B", "-m", "pip", "--isolated",
                    "--disable-pip-version-check", "--no-input", "install", "--no-index", "--no-deps", "--no-compile",
                    "--only-binary=:all:", "--target", str(target), *map(str, paths)], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=("markitdown", "librosa", "pyzotero"))
    parser.add_argument("--target", type=Path, required=True)
    args = parser.parse_args()
    restore(Path(__file__).resolve().parent / "locks", args.target.resolve(), args.tool)
