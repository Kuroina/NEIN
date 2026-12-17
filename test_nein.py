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


if __name__ == '__main__':
    unittest.main()
