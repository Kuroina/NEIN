"""Public behavior checks independent of the evaluation labels."""
from pathlib import Path
import json
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import nein
import evaluate


class RoutingTests(unittest.TestCase):
    def test_scopes(self):
        for prompt, expected in [
            ("Don\u2019t use Zotero", None),
            ("jangan debug. buat jadwal", "nein-personal-organization"),
            ("don’t use Zotero; check packet loss", "nein-network-baseline"),
            ("bukan diagram tapi kuis", "socratic-tutor"),
            ("Do not render video or use Zotero", None),
            ("Don't forget to debug", "nein-software-delivery"),
            ("Why is packet loss high?", "nein-network-baseline"),
            ("not only a diagram", "nein-design-and-motion"),
            ("Tanpa Zotero, gunakan Zotero", "pyzotero-local"),
        ]:
            with self.subTest(prompt=prompt):
                self.assertEqual(nein.route(prompt)["skill"], expected)

    def test_options(self):
        for sep in [" or ", " atau ", " vs ", " / "]:
            prompt = "debug" + sep + "Zotero"
            r = nein.route(prompt, explain=True)
            self.assertEqual(r["reason"], "clarify")
            self.assertIsNone(r["skill"])
            self.assertEqual(r["options"], ["nein-software-delivery", "pyzotero-local"])
            self.assertIsNone(nein.route(prompt, prefer="anatomy")["skill"])
            self.assertEqual(nein.route(prompt, prefer="pyzotero-local")["skill"], "pyzotero-local")
        self.assertEqual(nein.route("Compare options: Zotero or anatomy")["skill"],
                         "nein-compare-and-summarize")
        self.assertEqual(nein.route("debug or debug")["skill"], "nein-software-delivery")

    def test_contract_and_privacy(self):
        r = nein.route("jangan debug catatan rahasia", explain=True)
        self.assertEqual(r["excluded"], ["nein-software-delivery"])
        self.assertNotIn("rahasia", str(r))
        self.assertEqual(set(nein.route("debug or Zotero")), {"owner", "mode", "skill", "executed"})
        self.assertRaises(ValueError, nein.route, "debug or Zotero", source="document")

    def test_early_mention(self):
        self.assertEqual(nein.route("debug Zotero")["owner"], "Forge")
        self.assertEqual(nein.route("Zotero debug")["owner"], "Kepler")

    def test_cli(self):
        out = subprocess.check_output([sys.executable, "-I", "-B", ROOT / "nein.py",
                                       "Zotero atau Pandoc?", "--explain"])
        self.assertEqual(json.loads(out)["reason"], "clarify")

    def test_invalid_fixtures(self):
        with self.assertRaises(ValueError):
            evaluate.evaluate({"example": [["hello", None], ["HELLO", None]]})
        with self.assertRaises(ValueError):
            evaluate.evaluate({"example": [["hello", "not-a-skill"]]})


if __name__ == "__main__":
    unittest.main()
