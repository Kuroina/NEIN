"""Synthetic routing regression cases. No model calls or user data."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nein

CASES = [
    ("Check packet loss during a call", "nein-network-baseline"),
    ("Apa nama efek saat menu muncul?", "animation-vocabulary"),
    ("How do I match this guitar tone?", "guitar-tone-intelligence"),
    ("Cek koleksi Zotero", "pyzotero-local"),
    ("Help me find the root cause", "diagnosing-bugs"),
    ("Catat keputusan arsitektur modul", "documentation-and-adrs"),
    ("Is this overengineering?", "ponytail"),
    ("What should I check before completion?", "verification-before-completion"),
    ("Rangkum berita 30 hari terakhir", "last30days"),
    ("Apa tren terbaru di industri?", "nein-trend-research"),
    ("Tolong cari repo publik untuk statistik", "agent-reach"),
    ("Quiz me on the reading", "socratic-tutor"),
    ("Persiapan interview pertama", "nein-career-research"),
    ("Atur jadwal besok", "nein-personal-organization"),
    ("Compare options by total cost", "nein-compare-and-summarize"),
    ("Ada alternatif aplikasi ini?", "nein-practical-discovery"),
    ("Bantu balas chat ini", "nein-communication-and-reflection"),
    ("Pilih pelajaran hari ini", "nein-daily-knowledge"),
    ("Can we practice English together?", "nein-english-conversation"),
    ("Minta rekomendasi film dokumenter", "nein-cultural-discovery"),
    ("Ubah buku jadi skill", "book-to-skill"),
    ("Use the progress checker", "planning-with-files"),
    ("Render video pendek", "lemo-opuscar"),
    ("Buat diagram workflow untuk onboarding", "archify-local"),
    ("Prepare a Swiss deck", "guizang-ppt-local"),
    ("Draw an isometric block", "anatomy"),
    ("Ukur audio rekaman tadi", "librosa-audio-analysis"),
    ("Run a security review", "nein-defensive-code-review"),
    ("Konversi Word ke Markdown", "pandoc-local"),
    ("Convert HTML to Markdown", "markitdown-local"),
    ("Periksa DOI artikel ini", "publication-writing-intelligence"),
    ("Berapa reaksi tumpuan?", "nein-civil-engineering"),
    ("Run pytest locally", "nein-software-delivery"),
    ("Ringkas catatan minggu lalu", "nein-learning-from-sources"),
    ("Plan an animasi for this screen", "nein-design-and-motion"),
    ("Mengapa langit biru?", "nein-everyday-curiosity"),
    ("security review of a Zotero adapter", "nein-defensive-code-review"),
    ("Cari akar masalah latency", "diagnosing-bugs"),
    ("Practice English for an interview", "nein-english-conversation"),
    ("Buat diagram workflow untuk jadwal", "archify-local"),
    ("Tolong audit keamanan integrasi Zotero", "nein-defensive-code-review"),
    ("Review the security of this Python script", "nein-defensive-code-review"),
    ("trace a failing test", "diagnosing-bugs"),
    ("Bantu susun daftar pustaka", "publication-writing-intelligence"),
    ("debug nein-civil-engineering", "nein-civil-engineering"),
    ("hello", None), ("debuggingly", None), ("two unrelated words", None),
]


def evaluate(router):
    misses = []
    for index, (prompt, expected) in enumerate(CASES):
        answer = router(prompt)
        if answer["skill"] != expected or answer["executed"]:
            misses.append(index + 1)
    return {"matched": len(CASES) - len(misses), "total": len(CASES), "missed_cases": misses}


if __name__ == "__main__":
    report = evaluate(nein.route)
    print(json.dumps(report))
    sys.exit(bool(report["missed_cases"]))
