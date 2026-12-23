"""Offline contract checks for routing explanations, discovery and local feedback."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import build_cli
import nein
import studio

DEBUG = "nein-software-delivery"
ZOTERO = "pyzotero-local"


class AdaptiveTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.profile = self.root / "example preferences"
        self.collection = self.root / "collection"
        self.collection.mkdir()

    def test_scores(self):
        for prompt, band in [("unknown", "abstain"), ("skip Zotero", "abstain"),
                             ("Zotero or Pandoc", "abstain"), ("debug Zotero", "low"),
                             ("debug", "medium"), ("security review", "high"), ("anatomy", "high")]:
            result = nein.route(prompt, explain=True)
            self.assertEqual(result["confidence"]["band"], band)
            self.assertIn(result["confidence"]["score"], range(101))
            self.assertTrue(result["explanation"])
            self.assertFalse(result["executed"])
            self.assertEqual(set(nein.route(prompt)), {"executed", "mode", "skill", "owner"})

    def test_score_breakdown(self):
        import evaluate
        result = evaluate.evaluate({"sample": [["debug Zotero", DEBUG], ["no debug", None],
                                              ["zotero", ZOTERO], ["anatomy", "anatomy"]]})
        for counts in result["bands"].values():
            self.assertEqual(counts, {"correct": 1, "total": 1})

    def test_conversions(self):
        for prompt in ("Convert Word to Markdown", "Convert a DOCX into Markdown",
                       "Convert my EPUB to Markdown", "Konversi Word ke Markdown"):
            self.assertEqual(nein.route(prompt)["skill"], "pandoc-local")
        for prompt in ("convert the page into markdown", "ubah tabel ke markdown"):
            self.assertEqual(nein.route(prompt)["skill"], "markitdown-local")

    def test_tie_feedback(self):
        self.assertEqual(nein.route("debug Zotero", profile=self.profile)["skill"], DEBUG)
        self.assertFalse(self.profile.exists())
        result = nein.route("debug Zotero confidential", profile=self.profile, learn=ZOTERO, explain=True)
        self.assertEqual(result["skill"], ZOTERO)
        self.assertEqual(result["reason"], "local_feedback")
        saved = (self.profile / "nein-feedback-v1.json").read_text()
        self.assertNotIn("confidential", saved + str(result))
        self.assertEqual(nein.route("debug another Zotero task", profile=self.profile)["skill"], ZOTERO)
        self.assertEqual(nein.route("debug Zotero", profile=self.profile, prefer=DEBUG)["skill"], DEBUG)
        self.assertEqual(nein.route("debug Zotero")["skill"], DEBUG)
        self.assertEqual(nein.route("debug Zotero", profile=self.profile, forget=True)["skill"], DEBUG)
        self.assertEqual(nein.route("debug Zotero", profile=self.profile)["skill"], DEBUG)

    def test_feedback_boundaries(self):
        nein.route("debug Zotero", profile=self.profile, learn=ZOTERO)
        for text, expected in [("debug or Zotero", None), ("skip Zotero, debug", DEBUG),
                               ("debug Zotero latency", DEBUG), ("security review of Zotero", "nein-defensive-code-review"),
                               ("nein-software-delivery Zotero", DEBUG), ("no debug or Zotero", None)]:
            self.assertEqual(nein.route(text, profile=self.profile)["skill"], expected)
            self.assertRaises(ValueError, nein.route, text, profile=self.profile, learn="anatomy")

    def test_no_implicit_updates(self):
        for args in (dict(learn=DEBUG), dict(learn=DEBUG, profile=self.profile, prefer=DEBUG),
                     dict(profile=self.profile, learn=DEBUG, source="document"),
                     dict(profile=self.profile, learn=DEBUG, forget=True)):
            self.assertRaises(ValueError, nein.route, "debug Zotero", **args)
        self.assertFalse(self.profile.exists())

    def test_corrupt_profile_preserved(self):
        self.profile.mkdir()
        path = self.profile / "nein-feedback-v1.json"
        for original in (b"broken", b'{"nein_feedback_v1":{"debug|other":"debug"}}'):
            path.write_bytes(original)
            self.assertRaises(ValueError, nein.route, "debug Zotero", profile=self.profile, learn=DEBUG)
            self.assertEqual(path.read_bytes(), original)
        self.assertFalse((self.profile / ".nein-feedback.lock").exists())

    def test_discovery_is_scoped(self):
        studio.init(self.collection / "seed-count", "Example", "count seeds")
        name = "seed-count"
        self.assertIsNone(nein.route("count seeds")["skill"])
        result = nein.route("count seeds", discover=self.collection, explain=True)
        self.assertEqual(result["skill"], name)
        self.assertEqual(result["discovery"]["matched"], [name])
        self.assertEqual(result["reason"], "package_trigger")
        self.assertIsNone(nein.route("skip count seeds", discover=self.collection)["skill"])
        self.assertIsNone(nein.route("count seeds or debug", discover=self.collection)["skill"])
        self.assertEqual(nein.route("count seeds or debug", discover=self.collection, prefer=name)["skill"], name)
        self.assertIsNone(nein.route("count seeds")["skill"])

    def test_prerequisite_exclusion(self):
        result = nein.route("skip verification-before-completion; draft release notes",
                            discover=ROOT / "examples", explain=True)
        self.assertEqual(result["reason"], "blocked_prerequisite")
        self.assertIsNone(result["skill"])
        self.assertEqual(result["confidence"]["score"], 0)

    def test_invalid_collection(self):
        self.assertRaises(ValueError, nein.route, "debug", discover=self.collection)
        folder = self.collection / "seed-count"
        studio.init(folder, "Example", "count seeds")
        (folder / "main.py").write_text("raise AssertionError")
        self.assertRaises(ValueError, nein.route, "count seeds", discover=self.collection)

    def test_portable_adaptive(self):
        app = self.root / "app.pyz"
        build_cli.build(app)

        def cli(*args):
            return json.loads(subprocess.check_output([sys.executable, "-I", app, *args], cwd=self.root))

        folder = ROOT / "examples"
        self.assertEqual(len(cli("--list", "--discover", folder)), 37)
        plan = cli("--studio", "compose", "draft release notes", "--discover", folder)
        self.assertEqual(len(plan["steps"]), 2)
        cli("debug Zotero", "--learn", ZOTERO, "--profile", self.profile)
        result = cli("debug Zotero", "--profile", self.profile, "--explain")
        self.assertEqual(result["skill"], ZOTERO)
        self.assertEqual(result["confidence"]["score"], 75)


if __name__ == "__main__":
    unittest.main()
