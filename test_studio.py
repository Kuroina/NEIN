"""Package, planner and dashboard contracts using only synthetic files."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import build_cli
import dashboard
import nein
import studio


class StudioTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "new project"
        self.root.mkdir()
        self.folder = self.root / "garden-notes"
        studio.init(self.folder, "Example authors", "plant inventory")

    def update(self, **fields):
        path = self.folder / "skill.json"
        data = json.loads(path.read_bytes())
        data.update(fields)
        path.write_text(json.dumps(data), encoding="utf8")

    def invalid(self):
        self.assertRaises(ValueError, studio.load, [self.folder])

    def test_portable(self):
        app = self.root / "nein.pyz"
        build_cli.build(app)

        def cli(*args):
            return subprocess.check_output([sys.executable, "-I", "-B", app, "--studio", *args], cwd=self.root)

        cli("init", "quiet-time", "--license", "MIT", "--holder", "Example", "--trigger", "silent timer")
        self.assertEqual(json.loads(cli("validate", "quiet-time"))["tests"], 2)
        self.assertIn(b"name: quiet-time", cli("guide", "quiet-time"))
        plan = json.loads(cli("compose", "silent timer lalu pandoc", "--package", "quiet-time"))
        self.assertEqual([s["skill"] for s in plan["steps"]], ["quiet-time", "pandoc-local"])
        self.assertFalse(plan["executed"])

    def test_no_overwrite(self):
        self.assertRaises(FileExistsError, studio.init, self.folder, "Other", "seed count")
        self.assertEqual(studio.load([self.folder])["garden-notes"]["holder"], "Example authors")

    def test_license(self):
        self.update(license="Unknown")
        self.invalid()
        self.update(license="MIT", holder="Other")
        self.invalid()
        self.update(holder="Example authors")
        (self.folder / "LICENSE").write_text("MIT License")
        self.invalid()

    def test_reject_extra_files(self):
        (self.folder / "run.py").write_text("raise AssertionError")
        self.invalid()

    def test_bad_guide(self):
        (self.folder / "SKILL.md").write_text("wrong guide")
        self.invalid()

    def test_json(self):
        (self.folder / "skill.json").write_text('{"schema":1,"schema":1}')
        self.assertRaisesRegex(ValueError, "Duplicate JSON", studio.load, [self.folder])

    def test_schema(self):
        for fields in (dict(id="../outside"), dict(id="pandoc-local"), dict(schema=2),
                       dict(schema=True), dict(triggers=["debug now"]), dict(triggers=["(.*)"]),
                       dict(triggers=["choose or ignore"]), dict(triggers=["a b"]*13),
                       dict(requires=["not-installed"]), dict(tests=[["plant inventory", None]]),
                       dict(tests=[["plant inventory", "garden-notes"], ["plant inventory again", None]])):
            with self.subTest(fields=fields):
                path = self.folder / "skill.json"
                original = path.read_bytes()
                self.update(**fields)
                self.invalid()
                path.write_bytes(original)

    def test_collisions(self):
        other = self.root / "winter-plants"
        studio.init(other, "Other", "winter plant inventory")
        self.assertRaisesRegex(ValueError, "overlapping", studio.load, [other, self.folder])
        self.assertRaisesRegex(ValueError, "Duplicate skill", studio.load, [self.folder]*2)

    def test_prerequisites(self):
        other = self.root / "seed-stock"
        studio.init(other, "Other", "count seeds")
        self.update(requires=["seed-stock", "anatomy"])
        packages = studio.load([other, self.folder])
        plan = studio.compose("plant inventory; count seeds", packages)
        self.assertEqual([s["skill"] for s in plan["steps"]], ["seed-stock", "anatomy", "garden-notes"])
        self.assertTrue(plan["steps"][1]["required"])
        blocked = studio.compose("tanpa anatomy lalu plant inventory", packages)
        self.assertEqual(blocked["status"], "clarify")
        self.assertEqual(blocked["steps"], [])
        self.update(requires=["garden-notes"])
        self.assertRaisesRegex(ValueError, "cycle", studio.load, [self.folder])

    def test_ambiguity_and_privacy(self):
        packages = studio.load([self.folder])
        for request in ("plant inventory atau pandoc", "pandoc; unknown", "zotero or pandoc"):
            plan = studio.compose(request, packages)
            self.assertEqual([s["skill"] for s in plan["steps"]], ["pandoc-local"] if request == "pandoc; unknown" else [])
            self.assertEqual(plan["status"], "clarify")
        self.assertNotIn("confidential", str(studio.compose("plant inventory confidential", packages)))
        self.assertIsNone(nein.route("plant inventory")["skill"])

    def test_informal_workflows(self):
        for sep in ("abis itu", "habis itu", "setelah itu", "terus", "trus", "trs", "terus,"):
            result = studio.compose(f"benerin kode {sep} cek DOI", {})
            self.assertEqual([s["role"] for s in result["steps"]], ["Forge", "Kepler"])
        self.assertEqual(len(studio.compose("app gue crash terus", {})["steps"]), 1)
        self.assertEqual(len(studio.compose("cek DOI minggu lalu", {})["steps"]), 1)
        self.assertFalse(studio.compose("debug lalu cek DOI, tunggu dulu", {})["steps"])
        self.assertEqual(studio.compose("debug abis itu zotero ato pandoc", {})["issues"][0]["stage"], 2)

    def test_terminal_modifier(self):
        for prompt in ("tolong putar lagu selanjutnya","tinjau agenda selanjutnya.", "cek DOI berikutnya"):
            self.assertEqual(studio.SEQUENCE.split(prompt), [prompt])
            self.assertFalse(studio.compose(prompt, {})["executed"])
        for sep in ("selanjutnya","selanjutnya,"):
            plan = studio.compose(f"debug {sep} cek DOI", {})
            self.assertEqual([s["role"] for s in plan["steps"]], ["Forge", "Kepler"])

    def test_limits(self):
        for request in ("", "a"*4001, "debug then", "debug;"*12+"debug"):
            self.assertRaises(ValueError, studio.compose, request, {})

    def test_dashboard(self):
        data = dashboard.measure()
        self.assertEqual(data["workflows"]["matched"], 8)
        self.assertEqual(data["history"]["0.1.0"]["challenge"]["correct"], 16)
        for key, size in (("development", 60), ("challenge", 30)):
            for version in data["history"].values():
                self.assertEqual(sum(version[key].values()), size)
        data["challenge"]["errors"].append(["<script>", 1, None, "bad"])
        html = dashboard.render(data)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertIn(nein.VERSION, html)
        self.assertIn("27/30", html)
        self.assertIn("30/30", html)
        self.assertIn("24/24", html)
        self.assertIn("13/24", html)


if __name__ == "__main__":
    unittest.main()
