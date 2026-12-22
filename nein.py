"""Suggest a NEIN skill without running it."""
import argparse
import json
from pathlib import Path
import re
import sys
import zipfile

VERSION = "0.5.0"

ROOT = Path(__file__).resolve().parent
RULES = [
    ('latensi|latency|packet loss|jitter|kualitas wi-?fi', 'nein-network-baseline', 'Forge'),
    ('name the motion effect|nama efek|nama animasi|istilah animasi|what.s this animation called', 'animation-vocabulary', 'Muse'),
    ('tone gitar|guitar tone|rantai efek', 'guitar-tone-intelligence', 'Muse'),
    ('zotero', 'pyzotero-local', 'Kepler'),
    ('reproduce a bug|diagnosis bug|reproduksi bug|akar masalah|root cause|fail(?:ed|ing) (?:unit )?tests?|trace a failing test', 'diagnosing-bugs', 'Forge'),
    ('adr|architecture decision records?|keputusan arsitektur', 'documentation-and-adrs', 'Forge'),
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
    ('latihan english|belajar bahasa inggris|practice english|latihan bahasa inggris', 'nein-english-conversation', 'Echo'),
    ('rekomendasi film|rekomendasi buku|budaya internet', 'nein-cultural-discovery', 'NEIN'),
    ('jadikan buku ini skill|buku jadi skill', 'book-to-skill', 'Sage'),
    ('proyek lintas sesi|progress checker', 'planning-with-files', 'NEIN'),
    ('render video|lemo-opuscar', 'lemo-opuscar', 'Muse'),
    ('diagram workflow|archify', 'archify-local', 'Muse'),
    ('swiss deck|guizang|deck html', 'guizang-ppt-local', 'Muse'),
    ('isometrik|isometric', 'anatomy', 'Muse'),
    ('ukur audio|analisis frekuensi|audio analysis|librosa', 'librosa-audio-analysis', 'Muse'),
    ('review security|review the security|security review|cek keamanan|audit keamanan|review keamanan|verifikasi independen', 'nein-defensive-code-review', 'Veritas'),
    ('docx|pandoc|konversi word|citeproc', 'pandoc-local', 'Kepler'),
    ('markitdown|(?:html|csv|json|teks|text) (?:ke|to) markdown|ekstrak tabel', 'markitdown-local', 'Sage'),
    ('doi|sitasi|citation|literatur|slr|bibliografi|daftar pustaka', 'publication-writing-intelligence', 'Kepler'),
    ('simply supported|vertical reactions|beam reactions?|audit engineering|engineering audit|beam loading|balok|beban|reaksi tumpuan|tegangan|konversi satuan', 'nein-civil-engineering', 'Euclid'),
    ('debug|bug|refactor|pytest|kode python|coding|ruff', 'nein-software-delivery', 'Forge'),
    ('materi kuliah|tugas kuliah|belajar dari|ringkas catatan', 'nein-learning-from-sources', 'Sage'),
    ('diagram|desain|visual|animasi|video|ffmpeg', 'nein-design-and-motion', 'Muse'),
    ('kenapa|why (?:is|are|does|do)|mengapa|apa artinya', 'nein-everyday-curiosity', 'NEIN'),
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


# Exclusions last through a coordinated list, until punctuation or a new intent.
BOUNDARY = re.compile(
    r"[,;.!?\n]+|\b(?:but|instead|rather|tapi|tetapi|melainkan|namun|lalu|then)\b|"
    r"\b(?:and|dan)\s+(?=(?:please|run|use|debug|check|show|buatkan|tolong|cek|gunakan)\b)", re.I)
EXCLUDE = re.compile(
    r"\b(?:do not|don't|dont|never|skip|avoid|without|exclude|no|not|"
    r"jangan(?:lah)?|bukan|tanpa|hindari|tidak (?:perlu|usah|mau)|ga(?:k)? usah)\b"
    r"(?!\s+(?:only|just|forget|more than|less than|cuma|hanya|lupa)\b)", re.I)
CHOICE = re.compile(r"\b(?:or|atau|vs|versus)\b|\s+/\s+", re.I)
IDENTIFIER = re.compile(r"[a-z0-9-]+")


def signals(text):
    """Return the best phrase per skill, in request order for equal lengths."""
    scores = {}
    for matcher, name in MATCHERS:
        for match in matcher.finditer(text):
            key = (-len(match.group().split()), match.start())
            if name not in scores or key < scores[name]:
                scores[name] = key
    return scores


def split_scope(request):
    positive, negative = [], []
    for part in BOUNDARY.split(request.replace("\u2019", "'")):
        clause = " ".join(part.split())
        marker = EXCLUDE.search(clause)
        if marker:
            negative.append(clause[marker.end():])
            clause = clause[:marker.start()]
        if clause:
            positive.append(clause)
    return "\n".join(positive), "\n".join(negative)


def identifiers(text):
    return [word for word in IDENTIFIER.findall(text.lower()) if word in OWNERS]


def alternatives(text):
    text = re.sub(r"\b(between|antara)\b([^\n]*?)\b(and|dan)\b", r"\1\2 or ", text, flags=re.I)
    parts = CHOICE.split(text)
    if len(parts) < 2:
        return []
    options = []
    for part in parts:
        ids = identifiers(part)
        ranked = signals(part)
        if ids or ranked:
            options.append(ids[0] if ids else min(ranked, key=ranked.get))
    return list(dict.fromkeys(options))


def route(request, *, source="user", solo=False, prefer=None, explain=False):
    if source != "user" or not isinstance(request, str) or not 1 <= len(request) <= 4000 or not request.strip():
        raise ValueError("Expected a bounded user request")
    if prefer is not None and prefer not in OWNERS:
        raise ValueError("Unknown preferred skill")
    text, excluded = split_scope(request)
    ids = identifiers(text)
    scores = signals(text)
    if len(scores) > 1:
        scores.pop("nein-everyday-curiosity", None)
    ranked = sorted(scores, key=lambda k: (scores[k][0], k != prefer, scores[k][1]))
    candidates = [(k, -scores[k][0]) for k in ranked]
    options = alternatives(text)
    reason = "no_match"
    skill = None
    if len(options) > 1 and "nein-compare-and-summarize" in scores:
        skill, reason = "nein-compare-and-summarize", "comparison"
    elif len(options) > 1:
        reason = "clarify"
        if prefer in options:
            skill, reason = prefer, "preferred_option"
    elif ids:
        skill, reason = ids[0], "explicit_id"
    elif ranked:
        skill, reason = ranked[0], "phrase_length"
        if len(ranked) > 1 and scores[skill][0] == scores[ranked[1]][0]:
            reason = "preferred_tie" if skill == prefer else "first_mention"
    elif excluded:
        reason = "excluded"
    if skill:
        guide(skill)
    owner = OWNERS.get(skill, "NEIN")
    result = {"skill": skill, "owner": owner, "mode": "direct" if solo or owner == "NEIN" else "suggest",
              "executed": False}
    if explain:
        if excluded:
            result["excluded"] = sorted(set(signals(excluded)) | set(identifiers(excluded)))
        if len(options) > 1:
            result["options"] = options
        result["reason"] = reason
        result["matches"] = [{"skill": name, "words": words} for name, words in candidates]
    return result


def main():
    if sys.argv[1:2] == ["--studio"]:
        if not getattr(globals().get("__loader__"), "archive", None):
            sys.path.insert(0, str(ROOT))
        import studio
        return studio.main(sys.argv[2:])
    parser = argparse.ArgumentParser(description=__doc__, epilog="Developer tools: --studio --help")
    parser.add_argument("--version", action="version", version="NEIN " + VERSION)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("request", nargs="?")
    action.add_argument("--doctor", action="store_true", help="Check Python and embedded skill guides offline")
    action.add_argument("--list", action="store_true", help="List skill IDs and suggested roles")
    action.add_argument("--guide", metavar="ID", help="Print a skill guide as Markdown")
    parser.add_argument("--solo", action="store_true")
    parser.add_argument("--explain", action="store_true", help="Include the selection rule and ranked matches")
    parser.add_argument("--prefer", metavar="ID", help="Resolve an offered choice or break a phrase tie")
    args = parser.parse_args()
    if not args.request and (args.solo or args.explain or args.prefer is not None):
        parser.error("Routing options require a request")
    try:
        if args.doctor:
            invalid = []
            for name in OWNERS:
                try:
                    if f"name: {name}" not in guide(name).splitlines():
                        invalid.append(name)
                except (KeyError, OSError, ValueError, zipfile.BadZipFile):
                    invalid.append(name)
            ok = sys.version_info >= (3, 10) and not invalid
            print(json.dumps({"ready": ok, "version": VERSION, "python": sys.version.split()[0],
                              "scope": "core", "guides": len(OWNERS), "invalid": invalid}))
            if not ok:
                sys.exit(1)
        elif args.list:
            print(json.dumps(OWNERS, indent=2))
        elif args.guide is not None:
            sys.stdout.buffer.write(guide(args.guide).encode("utf8"))
        else:
            print(json.dumps(route(args.request, solo=args.solo, prefer=args.prefer, explain=args.explain)))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
