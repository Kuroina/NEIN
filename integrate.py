"""Explicit opt-in tools. Routing a prompt never calls this program."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent / "integrations"
TOOLS = ROOT / "python-tools"
PY = [sys.executable, "-I", "-B", "-X", "utf8"]
IDS = ("agent-reach", "anatomy", "archify-local", "guizang-ppt-local", "lemo-opuscar",
       "librosa-audio-analysis", "markitdown-local", "pandoc-local", "pyzotero-local")


def workflow(runtime, node, source, target):
    # Only accept text labels. Never forward arbitrary paths, URLs or renderer options.
    if source.stat().st_size > 16384:
        raise ValueError("Workflow input too large")
    data = json.loads(source.read_bytes())
    steps = data["steps"]
    if not isinstance(steps, list) or not 3 <= len(steps) <= 6:
        raise ValueError("Expected 3 to 6 steps")
    if not all(isinstance(v, str) and re.fullmatch(r"[\w][\w ,()+-]{0,22}", v)
               for v in [data["title"], *steps]):
        raise ValueError("Use short text labels up to 23 characters")
    names = [f"step{i}" for i in range(len(steps))]
    model = dict(schema_version=2, diagram_type="workflow",
                 meta=dict(output="diagram.html", title=data["title"], animation="trace", visual_preset="signal-flow"),
                 lanes=[dict(id="main", label="Workflow")], phases=[], groups=[], mainPath=names,
                 nodes=[dict(id=n, lane="main", col=i, type="backend", label=steps[i], width=154)
                        for i, n in enumerate(names)],
                 edges=[{"id": f"edge{i}", "from": x, "to": y, "variant": "default"}
                        for i, (x, y) in enumerate(zip(names, names[1:]))], cards=[])
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "input.json").write_text(json.dumps(model), encoding="utf8")
        script = runtime / "archify/archify/renderers/workflow/render-workflow.mjs"
        subprocess.run([node, script, "input.json", "diagram.html"], cwd=folder, check=True, timeout=60)
        with target.open("xb") as out:
            out.write((folder / "diagram.html").read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=IDS)
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--browser", type=Path)
    parser.add_argument("--reviewed", action="store_true")
    parser.add_argument("--query")
    parser.add_argument("--doctor", action="store_true")
    parser.add_argument("--bibliography", type=Path)
    args = parser.parse_args()
    tool = args.tool
    if tool not in IDS[:2] and not args.runtime:
        parser.error("Select the installed runtime with --runtime")
    rt = args.runtime.resolve(strict=True) if args.runtime else None
    node = shutil.which("node")
    if tool in IDS[1:3] + ("lemo-opuscar",) and not node:
        parser.error("Node is required")
    if tool in IDS[1:8] and not args.input:
        parser.error("Supply --input")
    source = args.input.resolve(strict=True) if args.input else None
    out = args.output
    suffix = {"anatomy": ".svg", "archify-local": ".html", "guizang-ppt-local": ".html",
              "lemo-opuscar": ".mp4", "pandoc-local": None}
    if tool in suffix:
        if not out or out.exists() or out.is_symlink() or not out.parent.is_dir():
            parser.error("Supply a new --output path in an existing directory")
        if suffix[tool] and out.suffix.lower() != suffix[tool]:
            parser.error("Use output extension " + suffix[tool])
    elif out:
        parser.error("This command writes to stdout")
    if tool == "agent-reach":
        if not args.query:
            parser.error("Provide a public owner/repo via --query")
        cmd = [*PY, ROOT / "agent-reach/public_reach.py", "github-read", args.query, "--limit", "1"]
    elif tool == "archify-local":
        return workflow(rt, node, source, out)
    elif tool == "anatomy":
        if source.stat().st_size > 16384:
            parser.error("Block input too large")
        cmd = [node, ROOT / "anatomy/draw.mjs", source, out]
    elif tool == "guizang-ppt-local":
        cmd = [*PY, TOOLS / "guizang_deck.py", "--runtime", rt / "guizang", "--input", source, "--output", out]
    elif tool == "lemo-opuscar":
        if not args.reviewed or not args.browser:
            parser.error("Require --reviewed for trusted HTML and --browser for Chromium")
        cmd = [*PY, ROOT / "lemo-opuscar/render.py", "--runtime", rt / "lemo", "--browser",
               args.browser, "--node", node, "--scene", source, "--output", out, "--reviewed"]
    elif tool == "pandoc-local":
        cmd = [*PY, TOOLS / "academic_tools.py", "pandoc", "--runtime", rt / "pandoc",
               "--input", source, "--output", out]
        if args.bibliography:
            cmd.extend(["--citeproc", "--bibliography", args.bibliography])
    elif tool == "pyzotero-local":
        if bool(args.query) == args.doctor:
            parser.error("Choose --doctor or --query")
        cmd = [*PY, TOOLS / "academic_tools.py", "zotero", "--runtime", rt / "python-tools/pyzotero"]
        cmd.extend(["--doctor"] if args.doctor else ["--query", args.query])
    else:
        audio = tool == "librosa-audio-analysis"
        cmd = [*PY, TOOLS / "local_tools.py", "audio" if audio else "markdown",
               "--runtime", rt / "python-tools" / ("librosa" if audio else "markitdown"), "--input", source]
    env = os.environ.copy()
    for key in ("GH_TOKEN", "GITHUB_TOKEN", "ZOTERO_API_KEY", "NODE_OPTIONS", "NODE_PATH"):
        env.pop(key, None)
    subprocess.run(cmd, check=True, timeout=200, env=env)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"Integration failed ({type(exc).__name__}). Check inputs, runtime and permissions.")
