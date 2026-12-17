import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import nein
import learning_outline as outline


class Checks(unittest.TestCase):
    def test_routes(self):
        for prompt, role in [('debug', 'Forge'), ('cek keamanan', 'Veritas'), ('materi kuliah', 'Sage'),
                             ('beban', 'Euclid'), ('compare options', 'NEIN')]:
            answer = nein.route(prompt)
            self.assertEqual(answer['owner'], role)
            self.assertIsNotNone(answer['skill'])
            self.assertFalse(answer['executed'])

    def test_explicit_and_solo(self):
        answer = nein.route('debug nein-civil-engineering', solo=True)
        self.assertEqual((answer['owner'], answer['mode']), ('Euclid', 'direct'))

    def test_unknown(self):
        self.assertIsNone(nein.route('hello')['skill'])

    def test_boundary(self):
        for prompt in ('', ' ', 'x' * 4001, None):
            self.assertRaises(ValueError, nein.route, prompt)
        self.assertRaises(ValueError, nein.route, 'debug', source='document')

    def test_outline(self):
        result = outline.run(json.loads((ROOT / 'example.json').read_bytes()))
        self.assertEqual([len(result[k]) for k in ('evidence_outline', 'unlinked')], [1, 1])

    def test_urls(self):
        for link in ('http://example.org', 'https://example.org/?a=b', 'https://example.org/#x',
                     'https://user@example.org', 'https://127.0.0.1'):
            self.assertRaises(ValueError, outline.public_link, link)

    def test_invalid_input(self):
        for raw in (b'{"goal":"a","goal":"b","notes":[]}', b'x' * 131073):
            p = subprocess.run([sys.executable, '-I', '-B', ROOT / 'learning_outline.py'],
                               input=raw, capture_output=True)
            self.assertEqual((p.returncode, p.stdout), (2, b''))


class Catalog(unittest.TestCase):
    def test_coverage(self):
        names = {folder.name for folder in (ROOT / '.agents/skills').iterdir() if folder.is_dir()}
        self.assertEqual(len(names), 36)
        self.assertEqual(len(nein.RULES), len(names))
        self.assertEqual(names, {name for _, name, _ in nein.RULES})
        catalog = (ROOT / 'SKILLS.md').read_text('utf8')
        for pattern, name, owner in nein.RULES:
            with self.subTest(skill=name):
                guide = ROOT / '.agents/skills' / name / 'SKILL.md'
                self.assertIn('name: ' + name, guide.read_text('utf8'))
                self.assertIn(guide.relative_to(ROOT).as_posix(), catalog)
                for prompt in (name, pattern.split('|')[0]):
                    result = nein.route(prompt)
                    self.assertEqual((result['skill'], result['owner']), (name, owner))
                    self.assertFalse(result['executed'])

    def test_real_requests(self):
        for prompt, expected in [
            ('How do I reproduce a bug?', 'diagnosing-bugs'),
            ('tolong jelaskan istilah animasi ini', 'animation-vocabulary'),
            ('Buat diagram workflow aplikasi', 'archify-local'),
            ('Ukur audio dari rekaman ini', 'librosa-audio-analysis'),
            ('Jelaskan perbedaan sitasi dan bibliografi', 'publication-writing-intelligence'),
            ('help me with a security review', 'nein-defensive-code-review'),
            ('Can you quiz me on my notes?', 'socratic-tutor'),
            ('Help me practice English today', 'nein-english-conversation'),
        ]:
            self.assertEqual(nein.route(prompt)['skill'], expected)

    def test_license_notices(self):
        index = (ROOT / 'THIRD_PARTY_NOTICES.md').read_text('utf8')
        notices = list(ROOT.glob('.agents/skills/*/references/upstream.txt'))
        self.assertEqual(len(notices), 6)
        for path in notices:
            self.assertIn(path.relative_to(ROOT).as_posix(), index)
            body = path.read_text('utf8').lower()
            self.assertIn('copyright', body)
            self.assertIn('permission is hereby granted', body)
        self.assertIn('NEIN contributors', (ROOT / 'LICENSE').read_text('utf8'))

    def test_examples(self):
        import example_runner
        self.assertEqual(len(example_runner.EXAMPLES), 10)
        for skill in example_runner.EXAMPLES:
            with self.subTest(skill=skill):
                result = subprocess.run([sys.executable, '-I', '-B', ROOT / 'example_runner.py', skill],
                                        capture_output=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(json.loads(result.stdout))
                program, _ = example_runner.paths(skill)
                invalid = subprocess.run([sys.executable, '-I', '-B', program],
                                         input=b'x' * 131073, capture_output=True, timeout=10)
                self.assertNotEqual(invalid.returncode, 0)
                self.assertFalse(invalid.stdout)


class Integrations(unittest.TestCase):
    def test_command_contracts(self):
        import integrate
        self.assertEqual(len(set(integrate.IDS)), 9)
        for name in integrate.IDS:
            self.assertEqual(nein.route(name)["skill"], name)
            self.assertFalse(nein.route(name)["executed"])
            guide = ROOT / ".agents" / "skills" / name / "SKILL.md"
            self.assertIn("integrate.py " + name, guide.read_text("utf8"))

    def test_pinned_renderer(self):
        import hashlib
        base = ROOT / "integrations/lemo-opuscar"
        for name, digest in json.loads((base / "upstream-files.json").read_bytes()).items():
            self.assertEqual(hashlib.sha256((base / "upstream" / name).read_bytes()).hexdigest(), digest)

    def test_public_repository_input(self):
        cmd = [sys.executable, "-I", "-B", ROOT / "integrate.py", "agent-reach", "--query"]
        result = subprocess.run([*cmd, "https://example.org/"], capture_output=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)


if __name__ == '__main__':
    unittest.main()
