"""Suggest a NEIN skill without running it."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
RULES = [
    ('latensi|latency|packet loss|jitter|kualitas wi-?fi', 'nein-network-baseline', 'Forge'),
    ('name the motion effect|nama efek|nama animasi|istilah animasi|what.s this animation called', 'animation-vocabulary', 'Muse'),
    ('tone gitar|guitar tone|rantai efek', 'guitar-tone-intelligence', 'Muse'),
    ('zotero', 'pyzotero-local', 'Kepler'),
    ('reproduce a bug|diagnosis bug|reproduksi bug|akar masalah|root cause', 'diagnosing-bugs', 'Forge'),
    ('adr|keputusan arsitektur', 'documentation-and-adrs', 'Forge'),
    ('simplify an implementation|sederhanakan implementasi|overengineering', 'ponytail', 'NEIN'),
    ('verifikasi sebelum|before completion', 'verification-before-completion', 'Veritas'),
    ('30 hari terakhir|last 30 days', 'last30days', 'Kepler'),
    ('tren terbaru|kabar terbaru|rumor', 'nein-trend-research', 'Kepler'),
    ('cari repo publik|v2ex|github publik', 'agent-reach', 'Kepler'),
    ('quiz me|kuis|ajari bertahap', 'socratic-tutor', 'NEIN'),
    ('internship|magang|lowongan|interview|lamaran kerja', 'nein-career-research', 'Kepler'),
    ('jadwal|pengaturan tugas|kalender|handoff', 'nein-personal-organization', 'NEIN'),
    ('bandingkan opsi|compare options|ringkas operasi', 'nein-compare-and-summarize', 'NEIN'),
    ('pilihan aplikasi|alternatif aplikasi|rekomendasi aplikasi', 'nein-practical-discovery', 'NEIN'),
    ('cerita personal|etiket|balas chat|draft chat|curhat|pesan singkat', 'nein-communication-and-reflection', 'Echo'),
    ('daily knowledge|pelajaran hari ini', 'nein-daily-knowledge', 'NEIN'),
    ('latihan english|practice english|latihan bahasa inggris', 'nein-english-conversation', 'Echo'),
    ('rekomendasi film|rekomendasi buku|budaya internet', 'nein-cultural-discovery', 'NEIN'),
    ('jadikan buku ini skill|buku jadi skill', 'book-to-skill', 'Sage'),
    ('proyek lintas sesi|progress checker', 'planning-with-files', 'NEIN'),
    ('render video|lemo-opuscar', 'lemo-opuscar', 'Muse'),
    ('diagram workflow|archify', 'archify-local', 'Muse'),
    ('swiss deck|guizang|deck html', 'guizang-ppt-local', 'Muse'),
    ('isometrik|isometric', 'anatomy', 'Muse'),
    ('ukur audio|analisis frekuensi|librosa', 'librosa-audio-analysis', 'Muse'),
    ('review security|security review|cek keamanan|audit keamanan|review keamanan|verifikasi independen', 'nein-defensive-code-review', 'Veritas'),
    ('docx|pandoc|konversi word|citeproc', 'pandoc-local', 'Kepler'),
    ('markitdown|(?:html|csv|json|teks|text) (?:ke|to) markdown|ekstrak tabel', 'markitdown-local', 'Sage'),
    ('doi|sitasi|citation|literatur|slr|bibliografi', 'publication-writing-intelligence', 'Kepler'),
    ('simply supported|vertical reactions|beam loading|balok|beban|reaksi tumpuan|tegangan|konversi satuan', 'nein-civil-engineering', 'Euclid'),
    ('debug|bug|refactor|pytest|kode python|coding|ruff', 'nein-software-delivery', 'Forge'),
    ('materi kuliah|tugas kuliah|belajar dari|ringkas catatan', 'nein-learning-from-sources', 'Sage'),
    ('diagram|desain|visual|animasi|video|ffmpeg', 'nein-design-and-motion', 'Muse'),
    ('kenapa|mengapa|apa artinya', 'nein-everyday-curiosity', 'NEIN'),
]


def route(request, *, source="user", solo=False):
    if source != "user" or not isinstance(request, str) or not 1 <= len(request) <= 4000 or not request.strip():
        raise ValueError("Expected a bounded user request")
    owners = {name: role for _, name, role in RULES}
    explicit = next((s for s in re.findall(r"[a-z0-9-]+", request.lower()) if s in owners), None)
    skill = explicit or next((name for pattern, name, _ in RULES
                              if re.search(r"\b(?:" + pattern + r")\b", request, re.I)), None)
    owner = owners.get(skill, "NEIN")
    if skill and not (ROOT / ".agents" / "skills" / skill / "SKILL.md").is_file():
        raise ValueError("Skill contract missing")
    return {"skill": skill, "owner": owner, "mode": "direct" if solo or owner == "NEIN" else "suggest",
            "executed": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request")
    parser.add_argument("--solo", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(route(args.request, solo=args.solo)))
    except ValueError as exc:
        parser.error(str(exc))
