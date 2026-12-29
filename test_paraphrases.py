"""Separate synthetic paraphrase check. Never loaded by the router."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import playground

PROBES = [
    ("What is this scrolling effect called when two layers travel at different speeds?", "animation-vocabulary"),
    ("Review this change for privacy risks before release.", "nein-defensive-code-review"),
    ("Teach me fractions with one question at a time and a hint if needed.", "socratic-tutor"),
    ("Do the references support the claims in my article?", "publication-writing-intelligence"),
    ("Convert this handbook into a reusable skill for the team.", "book-to-skill"),
    ("Retest the patch and confirm the tests pass.", "verification-before-completion"),
    ("Cari akar masalah di halaman masuk, habis itu uji ulang perbaikannya", "diagnosing-bugs verification-before-completion"),
    ("Tolong rangkumin materi ini, trus susun slide untuk kelas", "nein-learning-from-sources guizang-ppt-local"),
    ("Bikinin situs profil saya pakai CSS lalu periksa keamanannya", "nein-software-delivery nein-defensive-code-review"),
    ("Tolong periksa apakah kutipan mendukung pernyataan dalam artikel", "publication-writing-intelligence"),
    ("Ajari saya pecahan pakai soal bertahap dan petunjuk", "socratic-tutor"),
    ("Jangan audit keamanan, cukup kembangkan kode ini", "nein-software-delivery"),
    ("Build a portfolio website then check the fix", "nein-software-delivery verification-before-completion"),
    ("Bikin file .pptx buat kelas", "clarify"),
    ("Tolong buat presentasi HTML tanpa PowerPoint", "guizang-ppt-local"),
    ("Tahan dulu", "empty"),
]


class Paraphrases(unittest.TestCase):
    def test_phrasing(self):
        for prompt, expected in PROBES:
            with self.subTest(prompt=prompt):
                plan = playground.inspect_plan(prompt, {})
                actual = " ".join(s["skill"] for s in plan["steps"]) if plan["status"]=="ready" else plan["status"]
                self.assertFalse(plan["executed"])
                self.assertEqual(expected, actual)


if __name__ == "__main__":
    unittest.main()
