"""Loopback protocol, registry and evaluation checks on synthetic fixtures."""
import http.client
import json
from pathlib import Path
import sys
import threading
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import playground
import nein
import benchmark


class PlaygroundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = playground.server(ROOT / "examples")
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def request(self, path, body=None, status=200, headers=None):
        c = http.client.HTTPConnection(self.server.host, timeout=5)
        self.addCleanup(c.close)
        base = {"Origin": "http://" + self.server.host, "X-Nein-Session": self.server.token,
                "Content-Type": "application/json"}
        base.update(headers or {})
        c.request("GET" if body is None else "POST", path, body, base)
        response = c.getresponse()
        self.assertEqual(response.status, status)
        self.assertEqual(response.getheader("Cache-Control"), "no-store")
        self.assertIn("frame-ancestors 'none'", response.getheader("Content-Security-Policy"))
        data = response.read()
        return json.loads(data) if body is not None and data else data

    def test_assets(self):
        self.assertIn(b"NEIN Studio", self.request("/"))
        self.assertIn(b"/plan", self.request("/app.js"))
        self.assertIn(b"@media", self.request("/app.css"))
        self.request("/LICENSE", status=404)

    def test_local_only(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        for headers in [{"Origin": "https://example.org"}, {"Host": "example.org"}, {"X-Nein-Session": ""}]:
            self.request("/catalog", "{}", 403, headers)
        self.request("/catalog", "{}", 415, {"Content-Type": "text/plain"})

    def test_invalid(self):
        for body in ["{}", "bad", '[]', '{"request":true}', '{"request":"debug","learn":true}',
                     '{"request":"then"}', json.dumps({"request": "x"*4001})]:
            self.request("/plan", body, 400)
        self.request("/plan", "x"*32769, 413)
        self.request("/run", "{}", 400)

    def test_catalog(self):
        catalog = self.request("/catalog", "{}")
        skills = {row["id"]: row for row in catalog["skills"]}
        self.assertEqual(set(skills), set(nein.OWNERS) | {"release-brief"})
        self.assertTrue(all(s["guide"] and s["description"] for s in skills.values()))
        self.assertEqual(skills["release-brief"]["tests"], 5)
        self.assertEqual(skills["release-brief"]["license"], "MIT")

    def test_composition(self):
        result = self.request("/plan", '{"request":"debug confidential then draft release notes"}')
        self.assertEqual(len(result["steps"]), 3)
        self.assertFalse(result["executed"])
        self.assertNotIn("confidential", str(result))
        self.assertTrue(result["steps"][1]["required"])
        self.assertEqual(result["steps"][2]["requires"], [result["steps"][1]["skill"]])
        self.assertEqual(result["steps"][0]["decision"]["reason"], "phrase_length")
        self.assertFalse(self.request("/plan", '{"request":"debug or pandoc"}')["steps"])
        self.assertFalse(self.request("/plan", '{"request":"skip verification-before-completion; draft release notes"}')["steps"])

    def test_independent(self):
        data = self.server.catalog
        prior = {p.casefold() for p, _ in benchmark.CASES}
        for name in ("challenge", "transfer", "routing_cases"):
            for rows in json.loads((ROOT / (name+".json")).read_bytes()).values():
                prior.update(p.casefold() for p, _ in rows)
        self.assertEqual(set(data["cases"]), {"english", "indonesian", "mixed", "abstain"})
        for rows in data["cases"].values():
            self.assertEqual(len(rows), 10)
            for prompt, expected in rows:
                self.assertNotIn(prompt.casefold(), prior)
                result = self.request("/single", json.dumps({"request": prompt}))
                self.assertEqual(result["decision"], nein.route(prompt, explain=True))
        self.assertEqual(sum(data["report"]["total"].values()), 40)


if __name__ == "__main__":
    unittest.main()
