"""Suggest a NEIN skill without running it."""
import argparse
import json
from pathlib import Path
import re
import sys
import zipfile

VERSION = "0.1.0"

ROOT = Path(__file__).resolve().parent
RULES = [
    ('latensi|latency|packet loss|jitter|kualitas wi-?fi', 'nein-network-baseline', 'Forge'),
    ('name the motion effect|nama efek|nama animasi|istilah animasi|what.s this animation called', 'animation-vocabulary', 'Muse'),
    ('tone gitar|guitar tone|rantai efek', 'guitar-tone-intelligence', 'Muse'),
    ('zotero', 'pyzotero-local', 'Kepler'),
    ('reproduce a bug|diagnosis bug|reproduksi bug|akar masalah|root cause|trace a failing test', 'diagnosing-bugs', 'Forge'),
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
    ('review security|review the security|security review|cek keamanan|audit keamanan|review keamanan|verifikasi independen', 'nein-defensive-code-review', 'Veritas'),
    ('docx|pandoc|konversi word|citeproc', 'pandoc-local', 'Kepler'),
    ('markitdown|(?:html|csv|json|teks|text) (?:ke|to) markdown|ekstrak tabel', 'markitdown-local', 'Sage'),
    ('doi|sitasi|citation|literatur|slr|bibliografi|daftar pustaka', 'publication-writing-intelligence', 'Kepler'),
    ('simply supported|vertical reactions|audit engineering|engineering audit|beam loading|balok|beban|reaksi tumpuan|tegangan|konversi satuan', 'nein-civil-engineering', 'Euclid'),
    ('debug|bug|refactor|pytest|kode python|coding|ruff', 'nein-software-delivery', 'Forge'),
    ('materi kuliah|tugas kuliah|belajar dari|ringkas catatan', 'nein-learning-from-sources', 'Sage'),
    ('diagram|desain|visual|animasi|video|ffmpeg', 'nein-design-and-motion', 'Muse'),
    ('kenapa|mengapa|apa artinya', 'nein-everyday-curiosity', 'NEIN'),
]


OWNERS = {name: role for _, name, role in RULES}
MATCHERS = [(re.compile(r"\b(?:" + pattern + r")\b", re.I), name)
            for pattern, name, _ in RULES]


def guide(name):
    if name not in OWNERS:
        raise ValueError("Unknown skill")
    relative = f".agents/skills/{name}/SKILL.md"
    if getattr(globals().get("__loader__"), "archive", None):
        with zipfile.ZipFile(__loader__.archive) as package:
            return package.read(relative).decode("utf8")
    path = ROOT / relative
    if not path.is_file():
        raise ValueError("Skill contract missing")
    return path.read_text("utf8")


def route(request, *, source="user", solo=False, prefer=None, explain=False):
    if source != "user" or not isinstance(request, str) or not 1 <= len(request) <= 4000 or not request.strip():
        raise ValueError("Expected a bounded user request")
    if prefer is not None and prefer not in OWNERS:
        raise ValueError("Unknown preferred skill")
    text = " ".join(request.split())
    explicit = next((word for word in re.findall(r"[a-z0-9-]+", text.lower()) if word in OWNERS), None)
    candidates = []
    for matcher, name in MATCHERS:
        words = max((len(m.group().split()) for m in matcher.finditer(text)), default=0)
        if words:
            candidates.append((name, words))
    # Stable sort preserves catalog order on ties. Preference only breaks equal scores.
    candidates.sort(key=lambda row: (row[1], row[0] == prefer), reverse=True)
    skill = explicit or (candidates[0][0] if candidates else None)
    if skill:
        guide(skill)
    owner = OWNERS.get(skill, "NEIN")
    result = {"skill": skill, "owner": owner, "mode": "direct" if solo or owner == "NEIN" else "suggest",
              "executed": False}
    if explain:
        reason = "explicit_id" if explicit else "phrase_length" if candidates else "no_match"
        if not explicit and skill == prefer and len(candidates) > 1 and candidates[0][1] == candidates[1][1]:
            reason = "preferred_tie"
        result["reason"] = reason
        result["matches"] = [{"skill": name, "words": words} for name, words in candidates]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version="NEIN " + VERSION)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("request", nargs="?")
    action.add_argument("--list", action="store_true", help="List skill IDs and suggested roles")
    action.add_argument("--guide", metavar="ID", help="Print a skill guide as Markdown")
    parser.add_argument("--solo", action="store_true")
    parser.add_argument("--explain", action="store_true", help="Include the selection rule and ranked matches")
    parser.add_argument("--prefer", metavar="ID", help="Break ties between equally specific skills")
    args = parser.parse_args()
    if not args.request and (args.solo or args.explain or args.prefer is not None):
        parser.error("Routing options require a request")
    try:
        if args.list:
            print(json.dumps(OWNERS, indent=2))
        elif args.guide is not None:
            sys.stdout.buffer.write(guide(args.guide).encode("utf8"))
        else:
            print(json.dumps(route(args.request, solo=args.solo, prefer=args.prefer, explain=args.explain)))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
