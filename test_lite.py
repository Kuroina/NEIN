"""Offline tests of opt-in Lite routing and semantic fallback."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import lite
import playground
import semantic


def inspect(text):
    plan = playground.inspect_plan(text, {})
    original = json.dumps(plan)
    lite.enhance(text, plan)
    info = plan.pop("intelligence")
    if json.dumps(plan) != original or plan["executed"]:
        raise AssertionError("Suggestion mutated the Core plan")
    return info["stages"]


class LiteTests(unittest.TestCase):
    def test_adjacent_only(self):
        for q in ("diagnosing-bugs lalu cek lagi", "debug login then double check it"):
            item, = inspect(q)
            self.assertEqual((item["previous"], item["proposal"]), (1, [lite.VERIFY]))
        for q in ("cek lagi", "debug login then xyzabc then cek lagi",
                  "pandoc-local lalu cek lagi", "debug login then check furniture"):
            self.assertFalse(any("proposal" in row for row in inspect(q)))

    def test_related_domains(self):
        self.assertEqual(lite.followup("audit privasinya", "nein-software-delivery"), lite.SECURITY)
        self.assertEqual(lite.followup("quiz me on that", "nein-learning-from-sources"), "socratic-tutor")
        self.assertIsNone(lite.followup("audit privasinya", "socratic-tutor"))

    def test_weighted(self):
        item, = inspect("pitch waveform spectrum")
        self.assertEqual(item["proposal"], ["librosa-audio-analysis"])
        self.assertEqual(item["band"], "supported")
        self.assertEqual(lite.rank("waveform waveform waveform")[0][0]["hits"], 1)

    def test_spelling(self):
        rows, size = lite.rank("waveformm pitch")
        self.assertEqual(rows[0]["exact"], 1)
        self.assertEqual(rows[0]["hits"], 2)
        self.assertEqual(lite.assess(rows, size)[1], "supported")

    def test_tie_and_unrelated_object(self):
        item, = inspect("thesis distortion")
        self.assertEqual(item["band"], "close")
        self.assertNotIn("proposal", item)
        self.assertFalse(any("proposal" in r for r in inspect("how to build a wooden guitar pedal shelf")))

    def test_protected(self):
        for q in ("jangan cek keamanan", "Zotero atau Pandoc?", "buat PPT",
                  "debug login lalu tunggu dulu", "diagnosing-bugs", "pitch waveform or spectrum"):
            self.assertEqual(inspect(q), [], q)

    def test_limits(self):
        self.assertEqual(inspect("waveform "*84), [])
        with patch.object(semantic, "Encoder", side_effect=AssertionError):
            inspect("pitch waveform spectrum")

    def test_resource_and_busy(self):
        with tempfile.TemporaryDirectory() as root:
            engine = semantic.Engine(root, playground.registry({}))
            text = "pitch waveform spectrum"
            def run():
                plan = playground.inspect_plan(text, {})
                return engine.enhance(text, plan, "semantic", False, {})["intelligence"]
            with engine.lock:
                self.assertEqual(run()["notice"], "busy")
            with patch.object(engine, "load", side_effect=RuntimeError("resource_limit")):
                info = run()
                self.assertEqual((info["notice"], info["source"]), ("resource_limit", "lite"))
                self.assertTrue(info["stages"][0]["proposal"])
            self.assertIsNone(engine.encoder)
            self.assertFalse(list(Path(root).iterdir()))

    def test_context_needs_no_encoder(self):
        with tempfile.TemporaryDirectory() as root:
            engine = semantic.Engine(root, playground.registry({}))
            text = "diagnosing-bugs lalu cek lagi"
            plan = playground.inspect_plan(text, {})
            with patch.object(engine, "load", side_effect=AssertionError):
                engine.enhance(text, plan, "semantic", False, {})
            self.assertEqual(plan["intelligence"]["stages"][0]["source"], "context")

    def test_probe_separation(self):
        def prompts(name):
            return [" ".join(q.casefold().split()) for q, _ in json.loads((ROOT / name).read_bytes())]
        probes = set(prompts("lite_probes.json"))
        self.assertEqual(len(probes), 40)
        for name in ("semantic_cases.json", "semantic_paraphrases.json", "semantic_holdout.json"):
            self.assertFalse(probes.intersection(prompts(name)), name)


if __name__ == "__main__":
    unittest.main()
