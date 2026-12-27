"""Loopback-only developer UI. No integration execution, uploads or profile writes."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import secrets
import webbrowser
import zipfile

import evaluate
import nein
import studio


def resource(name):
    archive = getattr(globals().get("__loader__"), "archive", None)
    if archive:
        with zipfile.ZipFile(archive) as app:
            return app.read(name)
    return (Path(__file__).parent / name).read_bytes()


def registry(packages):
    rows = []
    for name, role in sorted(nein.OWNERS.items()):
        guide = nein.guide(name)
        desc = re.search(r"^description: (.+)$", guide, re.M)
        rows.append(dict(id=name, role=role, origin="Built-in", guide=guide,
                         description=desc.group(1) if desc else name, requires=[]))
    for name, m in packages.items():
        rows.append(dict(id=name, role="contributor", origin="Local", guide=m["guide"],
                         description=" / ".join(m["triggers"]), requires=m["requires"],
                         license=m["license"], holder=m["holder"], tests=len(m["tests"])))
    return rows


def single(request):
    result = nein.route(request, explain=True)
    name = result["skill"]
    steps, issues = [], []
    if name:
        steps.append(dict(skill=name, source="core", role=result["owner"], required=False,
                          requires=[], explanation=result["explanation"], decision=result))
    else:
        issues.append(dict(stage=1, reason=result["reason"], options=result.get("options", [])))
    return dict(status="ready" if name else "clarify", steps=steps, issues=issues,
                executed=False, decision=result)


def inspect_plan(request, packages):
    plan = studio.compose(request, packages)
    decisions = {}
    for part in studio.SEQUENCE.split(request):
        name, _ = studio.choose(part, packages)
        if name in nein.OWNERS:
            result = nein.route(part, explain=True)
            decisions.setdefault(name, result)
    for step in plan["steps"]:
        if step["required"]:
            step["explanation"] = "Added as a prerequisite of " + ", ".join(
                s["skill"] for s in plan["steps"] if step["skill"] in s["requires"])
        elif step["source"] == "package":
            step["explanation"] = "Matched a validated local package ID or trigger."
        else:
            result = decisions[step["skill"]]
            step["explanation"] = result["explanation"]
            step["decision"] = result
    return plan


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(8)

    def reply(self, code, data=b"", mime="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; "
                         "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("Host") != self.server.host:
            return self.reply(403)
        files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                 "/app.css": ("app.css", "text/css")}
        if self.path not in files:
            return self.reply(404)
        name, mime = files[self.path]
        self.reply(200, resource("ui/" + name), mime)

    def do_POST(self):
        if (self.headers.get("Host") != self.server.host or
                self.headers.get("Origin") != "http://" + self.server.host or
                self.headers.get("X-Nein-Session") != self.server.token):
            return self.reply(403)
        if self.headers.get("Content-Type") != "application/json" or self.headers.get("Transfer-Encoding"):
            return self.reply(415)
        try:
            size = int(self.headers.get("Content-Length", "-1"))
            if not 0 <= size <= 32768:
                return self.reply(413)
            args = json.loads(self.rfile.read(size))
            if self.path == "/catalog" and args == {}:
                data = self.server.catalog
            elif (self.path in ("/plan", "/single") and isinstance(args, dict) and set(args) == {"request"}
                  and isinstance(args["request"], str)):
                data = (single(args["request"]) if self.path == "/single"
                        else inspect_plan(args["request"], self.server.packages))
            else:
                return self.reply(400)
        except (ValueError, RecursionError):
            return self.reply(400)
        self.reply(200, json.dumps(data).encode())


def server(collection=None):
    packages = nein.adaptive.discover(collection) if collection else {}
    cases = json.loads(resource("independent.json"))
    catalog = dict(version=nein.VERSION, skills=registry(packages),
                   report=evaluate.evaluate(cases), cases=cases)
    http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    http.host = "127.0.0.1:" + str(http.server_port)
    http.token = secrets.token_urlsafe(32)
    http.catalog = catalog
    http.packages = packages
    return http


def launch(collection=None, open_browser=True):
    with server(collection) as http:
        url = "http://" + http.host + "/#" + http.token
        print("Local playground (keep this link private, Ctrl+C to stop):", url, flush=True)
        if open_browser:
            webbrowser.open(url)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
