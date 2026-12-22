"""Fetch pinned optional dependencies outside the checkout. CPython 3.12."""
import argparse
import hashlib
import importlib.util
import io
import json
import os
import platform
import shutil
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import native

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


def unpack(root, name):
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
        lock = native.resolve(name, tools / "locks/pandoc.json")
        source = io.BytesIO(fetch(lock["url"], lock["archive_sha256"]))
        if lock["url"].endswith(".tar.gz"):
            with tarfile.open(fileobj=source, mode="r:gz") as archive:
                member = archive.getmember(lock["member"])
                if not member.isfile():
                    raise ValueError("Expected regular Pandoc binary")
                data = archive.extractfile(member).read()
        else:
            with zipfile.ZipFile(source) as archive:
                data = archive.read(lock.get("member", "pandoc-3.14/pandoc.exe"))
        if hashlib.sha256(data).hexdigest() != lock["executable_sha256"]:
            raise ValueError("Pandoc executable mismatch")
        write(target / ENTRY[name], data)
        (target / ENTRY[name]).chmod(0o755)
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



PYTHON_TOOLS = ("librosa", "markitdown", "pyzotero")
RECEIPT = ".nein-install.json"
ENTRY = {
    "archify": "archify/renderers/workflow/render-workflow.mjs",
    "pandoc": "pandoc-3.14" + native.SUFFIX,
    "guizang": "assets/template-swiss.html",
    "lemo": "bin/ffmpeg" + native.SUFFIX,
    **{name: f"packages/{name}/__init__.py" for name in PYTHON_TOOLS},
}


def runtime_path(path=None):
    default = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local/share") / "NEIN-tools-v1"
    root = Path(path or os.environ.get("NEIN_RUNTIME") or default).expanduser().resolve()
    if root.is_relative_to(HERE.parent) or root == Path(root.anchor):
        raise ValueError("Choose a dedicated runtime directory outside the checkout")
    return root


def location(root, name):
    return root / "python-tools" / name if name in PYTHON_TOOLS else root / name


def pin(name):
    if name == "archify":
        return ARCH
    if name == "guizang":
        return GU
    path = (HERE / "lemo-opuscar/dependencies.json" if name == "lemo"
            else HERE / "python-tools/locks" / (name + ".json"))
    # Preserve existing Windows receipts. Bind Unix receipts to resolved assets.
    key = native.target()
    if key and key != "windows-x64":
        spec = native.resolve(name, path)
        return hashlib.sha256(json.dumps([key, spec], sort_keys=True).encode()).hexdigest()
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(folder):
    def fail(error):
        raise error

    files = {}
    for base, dirs, names in os.walk(folder, onerror=fail):
        parent = Path(base)
        for item in dirs + names:
            path = parent / item
            if path.is_symlink() or getattr(path.lstat(), "st_file_attributes", 0) & 1024:
                raise ValueError("Unexpected link inside the installation")
        if parent == folder:
            dirs[:] = [d for d in dirs if d not in ("wheels", "numba-cache")]
        for name in names:
            path = parent / name
            if path == folder / RECEIPT:
                continue
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            files[path.relative_to(folder).as_posix()] = digest.hexdigest()
    return files


def state(root, name):
    folder = location(root, name)
    try:
        if folder.is_symlink() or folder.resolve() != folder:
            return "redirected"
        if not folder.exists():
            return "missing"
        if not (folder / ENTRY[name]).is_file():
            return "incomplete"
        if name in ("pandoc", "lemo") and not os.access(folder / ENTRY[name], os.X_OK):
            return "not-executable"
        receipt = folder / RECEIPT
        if not receipt.is_file():
            return "unmanaged"
        if receipt.is_symlink():
            return "redirected"
        data = json.loads(receipt.read_bytes())
        if data["pin"] != pin(name):
            return "outdated"
        return "verified" if inventory(folder) == data["files"] else "changed"
    except (OSError, ValueError, KeyError, TypeError, RuntimeError):
        return "unreadable"


def install(root, name):
    status = state(root, name)
    if status == "verified":
        return "reused"
    if status != "missing":
        raise ValueError(f"{name} is {status}. Existing files preserved. Choose a fresh --runtime.")
    target = location(root, name)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".stage-", dir=root) as temp:
        stage = Path(temp)
        unpack(stage, name)
        folder = location(stage, name)
        if not (folder / ENTRY[name]).is_file():
            raise ValueError(f"Missing {name} entry point")
        write(folder / RECEIPT, json.dumps({"pin": pin(name), "files": inventory(folder)}).encode())
        if target.exists() or target.is_symlink():
            raise ValueError("Destination appeared during install")
        folder.rename(target)
    return "installed"


def linux_supported():
    family, version = platform.libc_ver()
    try:
        return family == "glibc" and tuple(map(int, version.split(".")[:2])) >= (2, 28)
    except ValueError:
        return False


def supported():
    return (native.target() is not None and platform.python_implementation() == "CPython"
            and sys.version_info[:2] == (3, 12) and sys.maxsize > 2**32
            and (sys.platform != "linux" or linux_supported())
            and (sys.platform != "darwin" or int(platform.mac_ver()[0].split(".")[0]) >= 14))


def browser(path=None):
    if path or os.environ.get("NEIN_BROWSER"):
        candidate = Path(path or os.environ["NEIN_BROWSER"]).expanduser()
        return candidate.resolve() if candidate.is_file() and os.access(candidate, os.X_OK) else None
    if sys.platform == "linux":
        for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"):
            found = shutil.which(name)
            if found:
                return Path(found)
    if sys.platform == "darwin":
        for prefix in (Path("/Applications"), Path.home() / "Applications"):
            for name in ("Google Chrome", "Microsoft Edge", "Chromium"):
                candidate = prefix / f"{name}.app/Contents/MacOS/{name}"
                if candidate.is_file() and os.access(candidate, os.X_OK):
                    return candidate
    for env in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
        if os.environ.get(env):
            for rel in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"):
                candidate = Path(os.environ[env]) / rel
                if candidate.is_file():
                    return candidate
    return None


def node_ok():
    node = shutil.which("node")
    if node:
        try:
            v = subprocess.check_output([node, "--version"], timeout=5, stderr=subprocess.DEVNULL)
            return int(v.split(b".")[0].lstrip(b"v")) >= 20
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    return False


def diagnose(root, names, executable=None):
    checks = {"platform": "ready" if supported() else "Use CPython 3.12 on Windows x64, Linux x64 (glibc 2.28+) or macOS 14+ arm64"}
    if set(names) & set(PYTHON_TOOLS):
        checks["pip"] = "ready" if importlib.util.find_spec("pip") else "Run python -m ensurepip"
    if set(names) & {"archify", "lemo"}:
        checks["node"] = "ready" if node_ok() else "Install Node.js 20+ on PATH"
    if "lemo" in names:
        checks["browser"] = "ready" if browser(executable) else "Install Edge or Chrome or set NEIN_BROWSER"
    packages = {n: state(root, n) for n in names}
    fixes = {}
    for package, status in packages.items():
        if status == "missing":
            fixes[package] = f"Run integrations/setup.py {package} with the selected runtime"
        elif status != "verified":
            fixes[package] = "Preserve existing files and install into a new --runtime directory"
    ready = all(x == "ready" for x in checks.values()) and not fixes
    return {"ready": ready, "checks": checks, "packages": packages, "remedies": fixes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", nargs="?", choices=PACKAGES + ("all",))
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--browser", type=Path)
    parser.add_argument("--doctor", action="store_true", help="Read-only local dependency checks")
    parser.add_argument("--json", action="store_true", help="Machine-readable doctor output")
    args = parser.parse_args()
    if args.package is None:
        args.doctor = True
        args.package = "all"
    if args.json and not args.doctor:
        parser.error("--json requires --doctor")
    try:
        root = runtime_path(args.runtime)
        names = PACKAGES if args.package == "all" else (args.package,)
        report = diagnose(root, names, args.browser)
        if args.json:
            print(json.dumps(report))
            return int(not report["ready"])
        print("Runtime:", root)
        for key, value in {**report["checks"], **report["packages"]}.items():
            print(f"{key:12} {value}")
        if args.doctor:
            if "missing" in report["packages"].values() and set(report["packages"].values()) <= {"verified", "missing"}:
                print(f'Install missing packages: python -I -B integrations/setup.py {args.package} --runtime "{root}"')
            if any(x not in ("missing", "verified") for x in report["packages"].values()):
                print("Preserve existing data. Choose a fresh --runtime and install again.")
            return int(not report["ready"])
        if not all(v == "ready" for v in report["checks"].values()):
            parser.error("Resolve the prerequisites above or select a single package")
        if any(x not in ("missing", "verified") for x in report["packages"].values()):
            parser.error("Existing installation not verified. Use a new --runtime.")
        for name in names:
            print(name, install(root, name), flush=True)
    except (OSError, ValueError, tarfile.TarError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        parser.error(f"{exc}. Run --doctor before retrying.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
