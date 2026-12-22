"""Render an authored, self-contained film with the pinned Lemo-Opuscar core."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
# The documented `python -I` invocation omits the script directory.
sys.path.insert(0, str(HERE))
from install_runtime import verify_ffmpeg
import native

ORIGINAL = HERE / "upstream"
PAGE_ANCHOR = "const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });"
PAGE_RESTRICTED = """const context = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, serviceWorkers: 'block' });
  await context.route('**/*', route => {
    const url = new URL(route.request().url());
    return url.origin === 'http://127.0.0.1:' + port || url.protocol === 'data:'
      ? route.continue() : route.abort();
  });
  await context.routeWebSocket('**/*', websocket => websocket.close());
  const page = await context.newPage();"""


def get_path(path, kind):
    return path.resolve(strict=True) if (path.is_file() if kind == "file" else path.is_dir()) else None


def run(args):
    runtime = get_path(args.runtime, "directory")
    film = get_path(args.scene, "file")
    node = get_path(args.node, "file")
    browser = get_path(args.browser, "file")
    if not all((runtime, film, node, browser)):
        raise ValueError("The runtime, scene, Node and browser must exist.")
    if film.suffix.lower() != ".html" or film.stat().st_size > 512000:
        raise ValueError("Use a reviewed self-contained HTML scene up to 500 KiB.")
    if not args.reviewed:
        raise ValueError("Use only a reviewed or original scene.")
    if not (runtime / "node_modules/playwright-core/package.json").is_file():
        raise ValueError("Missing pinned Playwright. Run install_runtime.py.")
    ffmpeg = runtime / ("bin/ffmpeg" + native.SUFFIX)
    verify_ffmpeg(ffmpeg, native.resolve("lemo", HERE / "dependencies.json"))
    match = re.fullmatch(r"([1-9]\d{2,3})x([1-9]\d{2,3})", args.size)
    if not match or any(not 160 <= int(v) <= 1920 or int(v) % 2 for v in match.groups()):
        raise ValueError("Expected an even render size from 160 to 1920 pixels per axis.")
    output = args.output.resolve()
    if output.suffix.lower() != ".mp4" or output.exists() or not output.parent.is_dir():
        raise ValueError("Choose a new MP4 in an existing authorized output folder.")
    # Only version-locked source files are copied into the loopback server's document root.
    manifest = json.loads((HERE / "upstream-files.json").read_bytes())
    with tempfile.TemporaryDirectory(prefix="lemo-run-", dir=runtime) as temporary:
        root = Path(temporary)
        for relative, expected in manifest.items():
            source = ORIGINAL / relative
            data = source.read_bytes()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError(f"Renderer source pin mismatch: {relative}")
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        # Resolve modules through the verified runtime's npm folder, one level up.
        page = root / "core/render/page.mjs"
        raw = page.read_text(encoding="utf-8")
        if raw.count(PAGE_ANCHOR) != 1:
            raise ValueError("Renderer browser guard no longer matches the pinned source.")
        page.write_text(raw.replace(PAGE_ANCHOR, PAGE_RESTRICTED), encoding="utf-8", newline="\n")
        film_dir = root / "scene"
        film_dir.mkdir()
        shutil.copyfile(film, film_dir / "index.html")
        temporary_output = root / "preview.mp4"
        child_env = dict(os.environ)
        child_env["PLAYWRIGHT_CHROME"] = str(browser)
        child_env["PATH"] = str(ffmpeg.parent) + os.pathsep + child_env.get("PATH", "")
        subprocess.run(
            [str(node), str(root/"core/render/video.mjs"), str(film_dir), "--out", str(temporary_output),
             "--fps", str(args.fps), "--workers", "1", "--size", args.size],
            cwd=root, env=child_env, check=True, timeout=145,
        )
        subprocess.run([str(ffmpeg), "-hide_banner", "-v", "error", "-i", str(temporary_output),
                        "-map", "0:v:0", "-f", "null", "-"],
                       check=True, timeout=30, capture_output=True)
        with temporary_output.open("rb") as source, output.open("xb") as destination:
            shutil.copyfileobj(source, destination)
    print(json.dumps({"output": str(output), "size_bytes": output.stat().st_size, "video_decode": "passed"}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runtime", type=Path, required=True)
    p.add_argument("--node", type=Path, required=True)
    p.add_argument("--browser", type=Path, required=True)
    p.add_argument("--scene", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--size", default="960x540")
    p.add_argument("--fps", type=int, default=12, choices=range(6, 31))
    p.add_argument("--reviewed", action="store_true")
    run(p.parse_args())
