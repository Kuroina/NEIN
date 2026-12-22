"""Install checksum-pinned Lemo runtime prerequisites into an isolated folder."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import shutil
import tarfile
import urllib.request
import zipfile

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import native


def download(url, expected_size, limit):
    request = urllib.request.Request(url, headers={"User-Agent": "NEIN-verified-dependency"})
    with urllib.request.urlopen(request, timeout=45) as response:
        content = response.read(limit + 1)
    if len(content) > limit or (expected_size is not None and len(content) != expected_size):
        raise ValueError("Dependency size did not match its declared bounds.")
    return content


def verify_ffmpeg(executable, lock):
    if not executable.is_file() or executable.is_symlink():
        raise ValueError("Missing regular FFmpeg executable. Run install_runtime.py.")
    with executable.open("rb") as binary:
        if hashlib.file_digest(binary, "sha256").hexdigest() != lock["ffmpeg_executable_sha256"]:
            raise ValueError("FFmpeg executable SHA-256 mismatch. Restore to a new runtime folder.")


def install(lock_file, runtime):
    lock = native.resolve("lemo", lock_file)
    runtime.mkdir(parents=True, exist_ok=True)
    receipt = runtime / "dependencies-installed.json"
    if receipt.is_file():
        installed = json.loads(receipt.read_text(encoding="utf-8"))
        executable = runtime / ("bin/ffmpeg" + native.SUFFIX)
        playwright = runtime / "node_modules/playwright-core/package.json"
        previous_lock = {key: value for key, value in lock.items() if key != "ffmpeg_executable_sha256"}
        if ((installed == lock or installed == previous_lock) and playwright.is_file()
                and json.loads(playwright.read_bytes())["version"] == lock["playwright"]["version"]):
            verify_ffmpeg(executable, lock)
            print("Pinned dependencies already installed.")
            return
        raise ValueError("Unexpected dependency state. Choose an empty runtime folder.")
    ffmpeg_dir = runtime / "bin"
    node_modules = runtime / "node_modules"
    if ffmpeg_dir.exists() or node_modules.exists():
        raise ValueError("A prior incomplete install exists. Choose an empty runtime folder.")

    ffmpeg_cfg = lock["ffmpeg_wheel"]
    playwright_cfg = lock["playwright"]
    if not ffmpeg_cfg["url"].startswith("https://files.pythonhosted.org/"):
        raise ValueError("Unexpected FFmpeg distribution host.")
    if not playwright_cfg["resolved"].startswith("https://registry.npmjs.org/playwright-core/"):
        raise ValueError("Unexpected npm package host.")
    wheel = download(ffmpeg_cfg["url"], ffmpeg_cfg["size"], 80000000)
    if hashlib.sha256(wheel).hexdigest() != ffmpeg_cfg["sha256"]:
        raise ValueError("FFmpeg package SHA-256 mismatch.")
    tar = download(playwright_cfg["resolved"], None, 10000000)
    if "sha512-" + base64.b64encode(hashlib.sha512(tar).digest()).decode("ascii") != playwright_cfg["integrity"]:
        raise ValueError("Playwright package integrity mismatch.")

    with zipfile.ZipFile(io.BytesIO(wheel)) as package:
        matches = [n for n in package.namelist() if n.startswith("imageio_ffmpeg/binaries/ffmpeg-") and n.endswith(native.SUFFIX)]
        if len(matches) != 1:
            raise ValueError("Expected a single FFmpeg executable in the wheel.")
        binary = package.read(matches[0])
        if hashlib.sha256(binary).hexdigest() != lock["ffmpeg_executable_sha256"]:
            raise ValueError("FFmpeg executable does not match its pin.")
    ffmpeg_dir.mkdir()
    executable = ffmpeg_dir / ("ffmpeg" + native.SUFFIX)
    executable.write_bytes(binary)
    executable.chmod(0o755)
    package_root = node_modules / "playwright-core"
    with tarfile.open(fileobj=io.BytesIO(tar), mode="r:gz") as archive:
        for member in archive.getmembers():
            if member.isdir():
                continue
            name = PurePosixPath(member.name)
            if (not member.isfile() or name.parts[:1] != ("package",)
                    or any(x in (".", "..") or "\\" in x or ":" in x for x in name.parts)):
                raise ValueError("Playwright archive contains an unsupported entry.")
            target = package_root.joinpath(*name.parts[1:])
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as source, target.open("xb") as destination:
                shutil.copyfileobj(source, destination)
    if json.loads((package_root / "package.json").read_bytes())["version"] != playwright_cfg["version"]:
        raise ValueError("Unexpected Playwright package version.")
    receipt.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")
    print(f"Installed pinned FFmpeg and Playwright {playwright_cfg['version']} in workspace.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target", required=True, type=Path)
    p.add_argument("--lock", default=Path(__file__).with_name("dependencies.json"), type=Path)
    args = p.parse_args()
    install(args.lock, args.target)
