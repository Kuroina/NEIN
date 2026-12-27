"""Exercise the packaged UI in Chromium with the existing verified Lemo runtime."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "integrations"))
import setup

runtime = setup.runtime_path(sys.argv[1])
browser = setup.browser()
if setup.state(runtime, "lemo") != "verified" or not browser or not setup.node_ok():
    sys.exit("Requires verified Lemo, Node 20+ and a Chromium browser")
with tempfile.TemporaryDirectory() as tmp:
    app = Path(tmp) / "nein.pyz"
    subprocess.run([sys.executable, "-I", "-B", "build_cli.py", app], cwd=ROOT, check=True)
    subprocess.run([shutil.which("node"), "ui/smoke.mjs", sys.executable, app, runtime, browser],
                   cwd=ROOT, check=True, timeout=180)
