import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cli
import nein


class ReleaseTests(unittest.TestCase):
    def test_tie_break(self):
        prompt = "Zotero debug"
        self.assertEqual(nein.route(prompt)["skill"], "pyzotero-local")
        r = nein.route(prompt, prefer="nein-software-delivery", explain=True)
        self.assertEqual(r["reason"], "preferred_tie")
        self.assertEqual(r["skill"], "nein-software-delivery")
        self.assertEqual(nein.route("hello", prefer="anatomy")["skill"], None)
        self.assertRaises(ValueError, nein.route, "hello", prefer="invalid")

    def test_readme_examples(self):
        for text, role in [("Audit Engineering", "Euclid"), ("cek beban balok", "Euclid"),
                           ("reproduce a bug", "Forge"), ("diagram workflow", "Muse")]:
            self.assertEqual(nein.route(text)["owner"], role)

    def test_priority(self):
        self.assertEqual(nein.route("security   review of Zotero", prefer="pyzotero-local")["owner"], "Veritas")
        self.assertEqual(nein.route("anatomy security review", explain=True)["reason"], "explicit_id")
        self.assertEqual(nein.route("hello", explain=True)["matches"], [])
        self.assertNotIn("confidential", str(nein.route("debug confidential", explain=True)))
        self.assertRaises(ValueError, nein.guide, "../LICENSE")

    def test_citation_versions(self):
        citation = (Path(__file__).parent / "CITATION.cff").read_text("utf8")
        self.assertIn(f"title: NEIN\nversion: {nein.VERSION}\n", citation)
        self.assertIn("title: imageio-ffmpeg\n  version: 0.6.0", citation)

    def test_portable(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            app = folder / "nein.pyz"
            build_cli.build(app)
            build_cli.build(folder / "other.pyz")
            self.assertEqual(app.read_bytes(), (folder / "other.pyz").read_bytes())
            with self.assertRaises(FileExistsError):
                build_cli.build(app)
            with zipfile.ZipFile(app) as z:
                self.assertEqual(sum(x.endswith("upstream.txt") for x in z.namelist()), 6)
                self.assertEqual(sum(x.endswith("SKILL.md") for x in z.namelist()), 36)
            def cli(*args):
                return subprocess.check_output([sys.executable, "-I", "-B", app, *args], cwd=temp)
            report = json.loads(cli("--doctor"))
            self.assertTrue(report["ready"])
            self.assertEqual(report["guides"], 36)
            self.assertEqual(json.loads(cli("--list")), nein.OWNERS)
            self.assertEqual(cli("--guide", "anatomy").decode(), nein.guide("anatomy"))
            self.assertEqual(json.loads(cli("cek keamanan")), nein.route("cek keamanan"))
            self.assertIn(nein.VERSION, cli("--version").decode())


if __name__ == "__main__":
    unittest.main()
