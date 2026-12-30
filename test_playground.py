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
import studio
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

    def test_lite_api(self):
        self.assertEqual(self.request("/catalog", "{}")["modes"], ["core", "lite"])
        for path in ("/single", "/plan"):
            data = self.request(path, json.dumps(dict(request="pitch waveform spectrum", mode="lite")))
            self.assertFalse(data["executed"])
            self.assertEqual(data["status"], "clarify")
            self.assertEqual(data["intelligence"]["stages"][0]["proposal"], ["librosa-audio-analysis"])
        self.request("/plan", json.dumps(dict(request="debug", mode="semantic")), 400)

    def test_summary_forms_and_negation(self):
        for path in ("/plan", "/single"):
            for text in ("Hanya minta ringkasan catatan kuliah.",
                         "Aku tidak butuh website, hanya minta ringkasan catatan kuliah.",
                         "Ringkas catatan kuliah, jangan buat website.",
                         "Gak butuh situs hanya minta rangkuman dari catetan kuliah",
                         "Ringkaskan materi kuliah"):
                for mode in ("core", "lite"):
                    plan = self.request(path, json.dumps(dict(request=text, mode=mode)))
                    self.assertEqual([s["skill"] for s in plan["steps"]], ["nein-learning-from-sources"], text)
                    self.assertFalse(plan["executed"])
        for text in ("Aku tidak butuh website, hanya minta web", "tanpa website, web"):
            plan = playground.inspect_plan(text, {})
            self.assertEqual(plan["issues"][0]["reason"], "excluded")
            self.assertNotIn("nein-software-delivery", plan["issues"][0].get("suggestions", []))
            self.assertNotIn("nein-software-delivery", nein.route(text, explain=True).get("suggestions", []))

        pending = playground.inspect_plan("jangan buat website lalu web", {})
        self.assertEqual(pending["issues"][0]["suggestions"], [])

    def test_concept_vs_review(self):
        for text in ("Jelaskan konsep keamanan web secara umum.", "Apa itu privasi web?",
                     "Explain the basics of web security"):
            self.assertEqual(playground.single(text)["decision"]["skill"], "nein-everyday-curiosity")
        for text in ("Cek keamanan website", "Review web security risks"):
            self.assertEqual(playground.single(text)["decision"]["skill"], "nein-defensive-code-review")

    def test_assets(self):
        self.assertIn(b"NEIN Studio", self.request("/"))
        self.assertIn(b"/plan", self.request("/app.js"))
        self.assertIn(b"translations", self.request("/locale.js"))
        self.assertRaises(ValueError, playground.server, language="unknown")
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

    def test_manual_workflows(self):
        dev, diag = "nein-software-delivery", "diagnosing-bugs"
        check, security = "verification-before-completion", "nein-defensive-code-review"
        lessons, deck = "nein-learning-from-sources", "guizang-ppt-local"
        for prompt, expected in [
            ("Webku error pas login, cariin penyebabnya terus cek lagi setelah diperbaiki", [diag, check]),
            ("Cari penyebab bug lalu verifikasi hasil perbaikannya", [diag, check]),
            ("Ringkas catatan kuliah lalu buat slide presentasi", [lessons, deck]),
            ("bantu aku benerin kodingan lalu cek keamanan lalu verifikasi hasil", [dev, security, check]),
            ("diagnosing-bugs lalu verification-before-completion", [diag, check]),
            ("Find the cause of the login bug, then verify the fix", [diag, check]),
            ("Buat website portofolio lalu cek keamanannya", [dev, security]),
            ("Jangan periksa keamanan, cukup bantu mengembangkan kode", [dev]),
            ("bantu aku benerin kodingan, jangan cek keamanan", [dev]),
            ("cek keamanan dulu lalu bantu aku benerin kodingan", [security, dev]),
            ("rangkum catetan kuliah gue abis itu cek DOI", [lessons, "publication-writing-intelligence"]),
            ("bantu aku benerin kodingan trus cek keamanannya", [dev, security]),
            ("bantu aku benerin kodingan terus cek keamanan", [dev, security]),
        ]:
            with self.subTest(prompt=prompt):
                plan = playground.inspect_plan(prompt, {})
                self.assertEqual(plan["status"], "ready")
                self.assertFalse(plan["executed"])
                self.assertEqual([s["skill"] for s in plan["steps"]], expected)

    def test_manual_intent(self):
        for prompt, name in [
            ("Buat website portofolio sederhana", "nein-software-delivery"),
            ("Buat website portofolio dengan HTML/CSS", "nein-software-delivery"),
            ("Buat presentasi HTML untuk tugas kuliah", "guizang-ppt-local"),
            ("Bantu aku latihan probabilitas kondisional dengan soal satu per satu dan petunjuk", "socratic-tutor"),
            ("Cek apakah setiap klaim dalam esai saya didukung sumber yang dikutip", "publication-writing-intelligence"),
            ("Rancang desain antarmuka aplikasi belajar yang mudah digunakan", "nein-design-and-motion"),
        ]:
            with self.subTest(prompt=prompt):
                r = playground.single(prompt)
                self.assertEqual(r["decision"]["skill"], name)
                self.assertFalse(r["executed"])
                self.assertNotEqual(r["decision"]["reason"], "first_mention")

    def test_display_names(self):
        labels = self.server.catalog["labels"]
        self.assertEqual(set(labels), set(nein.OWNERS))
        for key, (name, _) in labels.items():
            for label in (name, key.removeprefix("nein-").replace("-", " ").capitalize()):
                with self.subTest(label=label):
                    self.assertEqual(playground.single(label)["decision"]["skill"], key)
                    self.assertEqual(studio.compose(label, {})["steps"][0]["skill"], key)

    def test_format_confirmation(self):
        for prompt in ("Buat slide PPT tentang perubahan iklim", "Buat PPT untuk tugas kuliah tentang perubahan iklim",
                       "Make a PowerPoint deck", "Export .pptx", "Bikin pptx untuk tugas"):
            for result in (playground.single(prompt), playground.inspect_plan(prompt, {})):
                self.assertEqual(result["status"], "clarify")
                self.assertFalse(result["steps"])
                self.assertEqual(result["issues"][0]["reason"], "format")
                self.assertEqual(result["issues"][0]["options"], ["guizang-ppt-local"])
        self.assertEqual(nein.route("ubah ppt ke markdown")["skill"], "markitdown-local")

    def test_partial_drafts(self):
        for middle in ("cek lagi ya", "Zotero atau Pandoc", "buat ppt", "unknown confidential"):
            plan = playground.inspect_plan("debug lalu "+middle+" lalu cek DOI", {})
            self.assertEqual(plan["status"], "clarify")
            self.assertFalse(plan["executed"])
            self.assertEqual([s["stage"] for s in plan["steps"]], [1, 3])
            self.assertEqual(plan["issues"][0]["stage"], 2)
            self.assertNotIn("confidential", str(plan))
            if middle.startswith("cek"):
                self.assertIn("verification-before-completion", plan["issues"][0]["suggestions"])
        blocked = playground.inspect_plan("debug lalu skip verification-before-completion; draft release notes",
                                          self.server.packages)
        self.assertEqual([s["skill"] for s in blocked["steps"]], ["nein-software-delivery"])
        self.assertEqual(blocked["status"], "clarify")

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
