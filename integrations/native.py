"""Resolve reviewed native assets without consulting a package index at runtime."""
import json
from pathlib import Path
import platform
import sys

LOCKS = Path(__file__).resolve().parent / "python-tools/locks"
SUFFIX = ".exe" if sys.platform == "win32" else ""


def target():
    arch = platform.machine().lower()
    if arch in ("amd64", "x86_64"):
        return {"win32": "windows-x64", "linux": "linux-x64"}.get(sys.platform)
    if arch == "arm64" and sys.platform == "darwin":
        return "macos-arm64"
    return None


def resolve(name, path):
    spec = json.loads(path.read_bytes())
    key = target()
    if not key:
        raise ValueError("Unsupported native platform")
    if key == "windows-x64":
        return spec
    assets = json.loads((LOCKS / (key + ".json")).read_bytes())
    if name == "pandoc":
        return assets[name]
    if name == "lemo":
        return {**spec, **assets[name]}
    spec["files"] = [assets[f["wheel"]] if f["wheel"].endswith("-win_amd64.whl") else f
                     for f in spec["files"]]
    if any(not f["wheel"].endswith("-any.whl") and key.split("-")[0] not in f["wheel"]
           for f in spec["files"]):
        raise ValueError("Unexpected native wheel")
    return spec
