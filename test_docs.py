"""Check developer docs offline against the shipped zipapp."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import build_cli
import nein


def read(name):
    return (ROOT / name).read_text("utf8")


class DocumentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.app = Path(tmp.name) / "nein.pyz"
        build_cli.build(cls.app)

    def cli(self, *args):
        return json.loads(subprocess.check_output(
            [sys.executable, "-I", "-B", self.app, *args], cwd=self.app.parent))

    def test_readme_output(self):
        doc = read("README.md")
        plan, decision = map(json.loads, re.findall(r"```json\n(.*?)\n```", doc, re.S))
        prompt, = re.findall(r'python -I nein.pyz --studio compose "([^"]+)"', doc)
        result = self.cli("--studio", "compose", prompt)
        result["steps"] = [{k: step[k] for k in ("skill", "stage")} for step in result["steps"]]
        self.assertEqual(plan, {k: result[k] for k in ("status", "steps", "executed")})
        self.assertFalse(result["issues"])
        query = re.search(r'python -I nein.pyz "([^"]+)" --explain', doc)[1]
        self.assertEqual(decision, self.cli(query, "--explain"))

    def test_indonesian_walkthrough(self):
        prompts = re.findall(r"^\| `([^`]+)` \|", read("README.id.md"), re.M)
        self.assertEqual(len(prompts), 3)
        for prompt, skills in zip(prompts, [
            ["nein-software-delivery", "nein-defensive-code-review"],
            ["diagnosing-bugs", "verification-before-completion"], []]):
            plan = self.cli("--studio", "compose", prompt)
            self.assertEqual(plan["status"], "ready" if skills else "clarify")
            self.assertFalse(plan["executed"])
            self.assertEqual([step["skill"] for step in plan["steps"]], skills)

    def test_local_links(self):
        for doc in ROOT.glob("*.md"):
            for link in re.findall(r"\]\(([^)\s]+)\)", doc.read_text("utf8")):
                path, _, anchor = link.partition("#")
                if ":" in path:
                    continue
                target = doc.parent / path if path else doc
                with self.subTest(page=doc.name, link=link):
                    self.assertTrue(target.exists())
                    if anchor and target.suffix == ".md":
                        headings = re.findall(r"^#+ (.+)$", target.read_text("utf8"), re.M)
                        self.assertIn(anchor, [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                                               for h in headings])

    def test_release_references(self):
        self.assertTrue(read("CHANGELOG.md").startswith(f"# Changelog\n\n## {nein.VERSION} "))
        self.assertIn(f"| {nein.VERSION} |", read("ROADMAP.md"))
        for doc in ("README.md", "README.id.md"):
            self.assertIn("/releases/latest/download/nein.pyz", read(doc))
            self.assertNotIn("/releases/download/v", read(doc))
        self.assertIn("/releases/latest/download/benchmarks.html", read("README.md"))


if __name__ == "__main__":
    unittest.main()
