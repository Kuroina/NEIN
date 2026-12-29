"""Contracts that run offline without installing optional model runtimes."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import playground
import semantic


class EngineTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.engine = semantic.Engine(tmp.name, playground.registry({}))
        self.addCleanup(self.engine.unload)
        self.engine.load = lambda: None
        self.engine.rank = lambda *args: [{"skill":"diagnosing-bugs","similarity":.91},
                                          {"skill":"nein-software-delivery","similarity":.82}]

    def run_plan(self, text, mode="semantic"):
        plan = playground.inspect_plan(text, {})
        return self.engine.enhance(text, plan, mode, False, {})

    def test_ranking(self):
        result = self.run_plan("screen turns blank on startup")
        self.assertEqual(result["intelligence"]["stages"][0]["proposal"], ["diagnosing-bugs"])
        self.assertFalse(result["executed"])
        self.assertEqual(result["status"], "clarify")

    def test_memory(self):
        phrase = "screen turns blank on startup"
        self.run_plan(phrase)
        key = semantic.memory_key(phrase, False)
        self.assertRaises(ValueError, self.engine.feedback, key, "not-real")
        self.engine.feedback(key, "nein-software-delivery")
        self.assertNotIn(phrase, self.engine.memory.read_text("utf8"))
        self.assertEqual(self.run_plan(phrase)["intelligence"]["source"], "memory")
        self.engine.feedback(None,None)
        self.assertEqual(self.engine.saved(), {})

    def test_guard(self):
        for prompt in ["jgn debug", "Zotero atau Pandoc", "buat PPT", "debug, tunggu dulu", "skip verification-before-completion; debug"]:
            self.assertEqual(self.run_plan(prompt)["intelligence"]["notice"], "protected")
        self.assertEqual(self.run_plan("diagnosing-bugs")["intelligence"]["stages"], [])

    def test_missing_models(self):
        engine = semantic.Engine(self.engine.root, [])
        self.assertEqual(engine.modes(), [])
        result = engine.enhance("hello",playground.single("hello"),"semantic",True,{})
        self.assertIn(result["intelligence"]["notice"], ("unavailable","resource_limit"))

    def test_resource_limit(self):
        with patch.object(self.engine, "load", side_effect=RuntimeError("resource_limit")):
            self.assertEqual(self.run_plan("cek DOI")["intelligence"]["notice"], "resource_limit")

    def test_no_gpu_without_opt_in(self):
        with patch("semantic.qwen") as model:
            self.run_plan("screen turns blank and stalls", "intelligent")
            model.assert_not_called()

    def test_plan_validation(self):
        self.assertEqual(semantic.decompose("hitung lendutan dan susun slide presentasi",{}),
                         ["nein-civil-engineering","guizang-ppt-local"])
        self.assertEqual(semantic.decompose("hitung lendutan dan buat ppt",{}),[])
        self.assertEqual(self.run_plan("hitung lendutan dan susun slide presentasi")["intelligence"]["stages"][0]["source"], "planner")

    def test_qwen_adapter_mock(self):
        self.engine.allow_qwen = True
        with patch.object(self.engine,"check"), patch("semantic.qwen",return_value=["diagnosing-bugs"]) as model:
            result = self.run_plan("screen turns blank and stalls", "intelligent")
            model.assert_called_once()
            self.assertEqual(result["intelligence"]["source"], "qwen")
            self.assertFalse(result["executed"])

    def test_catalog_profiles(self):
        profiles = semantic.profiles()
        self.assertEqual(set(profiles), set(semantic.nein.OWNERS))
        for pair in profiles.values():
            self.assertEqual(len(pair), 2)
            self.assertTrue(all(isinstance(text, str) and text.strip() for text in pair))

    def test_support_is_bounded(self):
        docs = semantic.vocabulary(["shared rare special independent", "shared other"])
        self.assertLess(docs[0]["shared"], docs[0]["rare"])
        self.assertEqual(semantic.overlap(semantic.terms("rare rare rare"), docs[0]), 1)
        self.assertEqual(semantic.overlap(set(docs[0]), docs[0]), 1.5)
        self.assertFalse(semantic.confident({"similarity":.805,"support":.045,"rank":.85}, .06))
        self.assertFalse(semantic.confident({"similarity":.89,"support":.03,"rank":.92}, .002))

    def test_rank_never_overrides_choices(self):
        evidence = ("nein-network-baseline", {"packet": 1})
        self.assertEqual(semantic.decompose("packet mystery and cek DOI", {}, evidence),
                         ["nein-network-baseline","publication-writing-intelligence"])
        self.assertFalse(semantic.decompose("packet mystery and packet mystery", {}, evidence))
        self.assertFalse(semantic.decompose("packet PPTX and cek DOI", {}, evidence))
        self.assertFalse(semantic.decompose("packet Zotero or Pandoc and cek DOI", {}, evidence))

    def test_separate_paraphrases(self):
        probes = json.loads((ROOT / "semantic_paraphrases.json").read_bytes())
        original = json.loads((ROOT / "semantic_cases.json").read_bytes())
        self.assertEqual(len({p.casefold() for p, _ in probes}), 50)
        self.assertFalse({p.casefold() for p, _ in probes} & {p.casefold() for p, _ in original})
        self.assertTrue(all(k in semantic.nein.OWNERS for _, target in probes for k in target))

    def test_agreement_cannot_promote_ties_or_weak_vectors(self):
        row = dict(similarity=.84, support=.03, contrast=.09)
        self.assertTrue(semantic.consensus(row, .01))
        self.assertFalse(semantic.consensus(row, 0))
        self.assertFalse(semantic.consensus(dict(row, similarity=.72), .03))
        self.assertFalse(semantic.consensus(dict(row, contrast=-.01), .01))
        self.assertTrue(semantic.consensus(dict(row, contrast=-.01, support=.045, term_lead=.02), .01))

    def test_compound_respects_another_resolved_task(self):
        self.engine.rank = lambda *args: [dict(skill="diagnosing-bugs", similarity=.88, support=.045,
                                               rank=.925, term_lead=.03),
                                         dict(skill="nein-software-delivery", similarity=.83, rank=.83)]
        def proposed(text):
            return self.run_plan(text)["intelligence"]["stages"][0].get("proposal")
        self.assertEqual(proposed("white screen, noxious flickering"), ["diagnosing-bugs"])
        self.assertIsNone(proposed("white screen and cek DOI"))
        self.assertIsNone(proposed("white screen or sound failure"))
        self.assertIsNone(proposed("a, b, c, d"))

    def test_holdout_kept_separate(self):
        def read(name):
            return json.loads((ROOT / name).read_bytes())
        probes = read("semantic_holdout.json")
        previous = read("semantic_cases.json") + read("semantic_paraphrases.json")
        phrases = {p.casefold().strip() for p, _ in probes}
        self.assertEqual(len(phrases), 60)
        self.assertTrue(phrases.isdisjoint(p.casefold().strip() for p, _ in previous))
        self.assertEqual(sum(not answer for _, answer in probes), 12)
        self.assertTrue(all(s in semantic.nein.OWNERS for _, answer in probes for s in answer))

    def test_synthetic_counts(self):
        rows = json.loads((ROOT / "semantic_cases.json").read_text("utf8"))
        self.assertEqual(len({text for text, _ in rows}),200)
        self.assertEqual(sum(not expected for _, expected in rows),10)
        self.assertTrue(all(s in semantic.nein.OWNERS for _, expected in rows for s in expected))


if __name__ == "__main__":
    unittest.main()
