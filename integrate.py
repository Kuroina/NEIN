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
sys.path.insert(0, str(ROOT))
import setup as runtime

PACKAGES = {"archify-local": "archify", "guizang-ppt-local": "guizang", "lemo-opuscar": "lemo",
            "librosa-audio-analysis": "librosa", "markitdown-local": "markitdown",
            "pandoc-local": "pandoc", "pyzotero-local": "pyzotero"}
TOOLS = ROOT / "python-tools"
PY = [sys.executable, "-I", "-B", "-X", "utf8"]
IDS = ("agent-reach", "anatomy", "archify-local", "guizang-ppt-local", "lemo-opuscar",
       "librosa-audio-analysis", "markitdown-local", "pandoc-local", "pyzotero-local")


def plan(request, root=None, browser=None):
    """Check only the selected tool. No download, input files or tool execution."""
    if str(ROOT.parent) not in sys.path:
        sys.path.insert(0, str(ROOT.parent))
    import nein

    route = nein.route(request, explain=True)
    tool = route["skill"]
    result = {"skill": tool, "reason": route["reason"], "executed": False,
              "options": route.get("options", []), "setup": None}
    if tool not in IDS:
        result["next"] = ("Choose one skill" if result["options"] and not tool else
                          f"python -I nein.py --guide {tool}" if tool else "Describe one task")
        return result

    package = PACKAGES.get(tool)
    if package:
        report = runtime.diagnose(runtime.runtime_path(root), [package], browser)
        if (report["packages"][package] == "missing"
                and all(v == "ready" for v in report["checks"].values())):
            result["setup"] = ["python", "-I", "-B", "integrations/setup.py", package]
            if root:
                result["setup"].extend(["--runtime", str(root)])
            if browser and package == "lemo":
                result["setup"].extend(["--browser", str(browser)])
    else:
        checks = {}
        if tool == "anatomy":
            checks["node"] = "ready" if runtime.node_ok() else "Install Node.js 20+ on PATH"
        report = {"ready": all(v == "ready" for v in checks.values()), "checks": checks,
                  "packages": {}, "remedies": {}}
    result["dependencies"] = report
    result["next"] = (f"python -I nein.py --guide {tool}" if report["ready"] else
                      "Review setup arguments" if result["setup"] else "Resolve dependency checks")
    result["access"] = {"agent-reach": "Public GitHub API", "pyzotero-local": "Local Zotero for live queries",
                        "lemo-opuscar": "Browser executes reviewed HTML"}.get(tool, "Local files")
    return result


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
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("tool", nargs="?", choices=IDS)
    action.add_argument("--plan", metavar="REQUEST", help="Suggest one tool and check its dependencies offline")
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--browser", type=Path)
    parser.add_argument("--reviewed", action="store_true")
    parser.add_argument("--query")
    parser.add_argument("--doctor", action="store_true")
    parser.add_argument("--bibliography", type=Path)
    args = parser.parse_args()
    if args.plan is not None:
        if any(x is not None for x in (args.input, args.output, args.query, args.bibliography)) or args.reviewed or args.doctor:
            parser.error("--plan accepts only --runtime and --browser")
        print(json.dumps(plan(args.plan, args.runtime, args.browser), indent=2))
        return
    tool = args.tool
    rt = None
    if tool in PACKAGES:
        package = PACKAGES[tool]
        rt = runtime.runtime_path(args.runtime)
        status = runtime.state(rt, package)
        if status == "unmanaged" and args.runtime:
            print("Warning: explicitly selected legacy runtime has no NEIN integrity receipt.", file=sys.stderr)
        elif status != "verified":
            parser.error(f'{package}: {status}. Run python -I -B integrations/setup.py {package} '
                         f'--doctor --runtime "{rt}"')
    if tool == "lemo-opuscar":
        args.browser = runtime.browser(args.browser)
    node = shutil.which("node")
    if tool in IDS[1:3] + ("lemo-opuscar",) and not runtime.node_ok():
        parser.error("Node.js 20+ is required")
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
