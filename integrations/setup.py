"""Fetch pinned optional dependencies outside the checkout. Windows x64, CPython 3.12."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
GU = "https://raw.githubusercontent.com/op7418/guizang-ppt-skill/93d21bf4a73a851907a6eb00acbf30618236667a/"
ARCH = "https://raw.githubusercontent.com/tt-a1i/archify/0533457447cf40c351ac2a1744ab642053b88a01/archify.zip"
PACKAGES = ("pandoc", "archify", "guizang", "lemo", "pyzotero", "markitdown", "librosa")


def fetch(url, digest):
    with urllib.request.urlopen(url, timeout=100) as response:
        data = response.read(120_000_001)
    if len(data) > 120_000_000 or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Download failed SHA-256 verification")
    return data


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as out:
        out.write(data)


def install(root, name):
    target = root / name
    tools = HERE / "python-tools"
    py = [sys.executable, "-I", "-B"]
    if name in ("pyzotero", "librosa", "markitdown"):
        subprocess.run([*py, tools / "restore.py", name, "--target", root / "python-tools"], check=True)
    elif name == "lemo":
        subprocess.run([*py, HERE / "lemo-opuscar/install_runtime.py", "--target", target], check=True)
    elif name == "guizang":
        data = fetch(GU + "assets/template-swiss.html", "7e3d89f3f7f3fc2ae214e6505622917200d53bbe18de2c8b11530cabb0fdbdb0")
        write(target / "assets/template-swiss.html", data)
    elif name == "pandoc":
        lock = json.loads((tools / "locks/pandoc.json").read_bytes())
        with zipfile.ZipFile(io.BytesIO(fetch(lock["url"], lock["archive_sha256"]))) as archive:
            data = archive.read("pandoc-3.14/pandoc.exe")
        if hashlib.sha256(data).hexdigest() != lock["executable_sha256"]:
            raise ValueError("Pandoc executable mismatch")
        write(target / "pandoc-3.14.exe", data)
    elif name == "archify":
        data = fetch(ARCH, "9bd02384334090925b39bd08475b08853969c123bd8d120e85eefcc11c903277")
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for member in archive.infolist():
                path = PurePosixPath(member.filename)
                if path.is_absolute() or ".." in path.parts or any(c in member.filename for c in "\\:"):
                    raise ValueError("Invalid archive path")
                if not member.is_dir() and path.parts[0] == "archify":
                    write(target / path, archive.read(member))
        if not (target / "archify/renderers/workflow/render-workflow.mjs").is_file():
            raise ValueError("Renderer missing")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", choices=PACKAGES + ("all",))
    parser.add_argument("--runtime", required=True, type=Path)
    args = parser.parse_args()
    root = args.runtime.resolve()
    if root.is_relative_to(HERE.parent) or root == Path(root.anchor):
        parser.error("Select a dedicated folder outside the project")
    if sys.maxsize <= 2**32 or sys.platform != "win32" or sys.version_info[:2] != (3, 12):
        parser.error("Pinned packages target Windows x64 Python 3.12")
    for package in PACKAGES if args.package == "all" else [args.package]:
        install(root, package)
        print("Installed", package)
