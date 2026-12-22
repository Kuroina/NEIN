"""End-to-end checks. Explicitly opt into public network and local Zotero queries."""
import argparse
import json
import math
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from urllib.parse import parse_qs, urlsplit
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import wave
from xml.etree import ElementTree


BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import setup as runtime
EX = BASE / "examples"


class Library(BaseHTTPRequestHandler):
    """Exercise the Pyzotero client over loopback without a personal library."""

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/api/users/0/items/top" or parse_qs(url.query).get("q") != ["29382057"]:
            self.send_error(400)
            return
        data = json.dumps([{"data": {"title": "NEIN Synthetic Integration 29382057",
                                      "key": "NEINFIX1", "itemType": "book"}}]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def run(work, args):
    def call(tool, *params, reject=False):
        cmd = [sys.executable, "-I", "-B", "-X", "utf8", BASE.parent / "integrate.py", tool,
               "--runtime", args.runtime, *params]
        p = subprocess.run(cmd, cwd=work, timeout=220, capture_output=True)
        if reject != (p.returncode != 0):
            if tool == "agent-reach" and p.stdout:
                failure = json.loads(p.stdout)
                status = failure.get("http_status")
                if isinstance(status, int):
                    raise RuntimeError(f"Agent Reach public GitHub HTTP {status}")
                raise RuntimeError("Agent Reach could not retrieve a public repository")
            raise RuntimeError(f"{tool} unexpected status {p.returncode}: " + p.stderr.decode("utf8", "replace")[-450:])
        return p.stdout.decode("utf8")

    def check(condition, label):
        if not condition:
            raise RuntimeError(label)
        print("PASS", label, flush=True)
        if args.fixture and os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as summary:
                print("- PASS", label, file=summary)

    svg = work / "block.svg"
    call("anatomy", "--input", EX / "block.json", "--output", svg)
    check(len(ElementTree.parse(svg).getroot().findall("{http://www.w3.org/2000/svg}path")) >= 5, "Anatomy SVG")
    before = svg.read_bytes()
    call("anatomy", "--input", EX / "block.json", "--output", svg, reject=True)
    check(svg.read_bytes() == before, "existing file preserved")
    flow = work / "flow.html"
    call("archify-local", "--input", EX / "flow.json", "--output", flow)
    check(all(t in flow.read_text("utf8") for t in ("<svg", "Read input", "Review result")), "Archify workflow")
    bad = work / "invalid.json"
    bad.write_text('{"title":"Test","steps":["One","Two","<tag>"]}')
    call("archify-local", "--input", bad, "--output", work / "bad.html", reject=True)
    check(not (work / "bad.html").exists(), "unsafe label rejected")
    deck = work / "deck.html"
    call("guizang-ppt-local", "--input", EX / "deck.json", "--output", deck)
    html = deck.read_text("utf8")
    check(all(t in html for t in ("A &lt; B", "8 kN", 'data-slide-id="slide-2"', "Content-Security-Policy")),
          "Guizang two slides and escaping")
    text = call("markitdown-local", "--input", EX / "source.html")
    check("# Source A" in text and "8 kN" in text and "|" in text, "MarkItDown HTML table")
    source = work / "test.md"
    source.write_text(text + "\n\nEvidence [@sample].\n", encoding="utf8")
    bib = work / "sample.bib"
    bib.write_text("@book{sample, author={Team, Research}, title={Synthetic Evidence}, year={2020}}")
    word = work / "test.docx"
    result = work / "result.md"
    call("pandoc-local", "--input", source, "--output", word, "--bibliography", bib)
    call("pandoc-local", "--input", word, "--output", result)
    check(word.read_bytes()[:2] == b"PK" and all(t in result.read_text("utf8") for t in ("8 kN", "2020", "Synthetic Evidence")),
          "Pandoc citation and DOCX round trip")
    wav = work / "tone.wav"
    with wave.open(str(wav), "wb") as f:
        f.setparams((1, 2, 22050, 0, "NONE", "none"))
        f.writeframes(b"".join(struct.pack("<h", round(8192 * math.sin(2 * math.pi * 440 * i / 22050)))
                               for i in range(22050)))
    data = json.loads(call("librosa-audio-analysis", "--input", wav))
    check(data["dominant_bin_hz"] == 440 and abs(data["rms"] - 0.17678) < 0.0001, "Librosa 440 Hz and RMS")
    check(json.loads(call("pyzotero-local", "--doctor"))["synthetic_local_api"] == "passed", "Pyzotero synthetic transport")
    if args.fixture:
        with HTTPServer(("127.0.0.1", 23119), Library) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                rows = json.loads(call("pyzotero-local", "--query", "29382057"))
                check(len(rows) == 1 and rows[0]["key"] == "NEINFIX1", "Pyzotero loopback search")
            finally:
                server.shutdown()
                thread.join()
    elif args.test_library:
        rows = json.loads(call("pyzotero-local", "--query", "29382057"))
        check(any(r["title"] == "NEIN Synthetic Integration 29382057" for r in rows), "Pyzotero Desktop fixture")
    else:
        print("SKIP Zotero Desktop test profile")
    if args.online:
        data = json.loads(call("agent-reach", "--query", "python/cpython"))
        check(data["items"][0]["url"] == "https://github.com/python/cpython", "Agent Reach live GitHub")
    else:
        print("SKIP public GitHub read")
    movie = work / "beam.mp4"
    options = ["--input", BASE / "lemo-opuscar/examples/balok-sederhana.html",
               "--output", movie, "--browser", args.browser]
    call("lemo-opuscar", *options, reject=True)
    check(not movie.exists(), "scene review required")
    call("lemo-opuscar", *options, "--reviewed")
    check(movie.stat().st_size > 10000 and movie.read_bytes()[4:8] == b"ftyp", "Lemo MP4 and FFmpeg decode")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--browser", type=Path)
    parser.add_argument("--online", action="store_true")
    library = parser.add_mutually_exclusive_group()
    library.add_argument("--test-library", action="store_true")
    library.add_argument("--fixture", action="store_true", help="Start a synthetic loopback API on port 23119")
    parser.add_argument("--artifacts", type=Path)
    args = parser.parse_args()
    args.runtime = runtime.runtime_path(args.runtime)
    args.browser = runtime.browser(args.browser)
    if not args.browser:
        parser.error("Specify --browser or set NEIN_BROWSER")
    if args.artifacts:
        args.artifacts.mkdir()
        run(args.artifacts.resolve(), args)
    else:
        with tempfile.TemporaryDirectory() as folder:
            run(Path(folder), args)
