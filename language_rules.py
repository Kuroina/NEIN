"""Offline intent signals shared by CLI and Studio. No benchmark data is loaded."""
import json
from pathlib import Path
import re
import zipfile


def read_labels():
    name = "skill_labels.json"
    if getattr(__loader__, "archive", None):
        with zipfile.ZipFile(__loader__.archive) as archive:
            return json.loads(archive.read(name))
    return json.loads(Path(__file__).with_name(name).read_bytes())


LABELS = read_labels()
ALIASES = {label.casefold(): key for key, (label, _) in LABELS.items()}
ALIASES.update({key.removeprefix("nein-").replace("-", " "): key for key in LABELS})


def display_name(text):
    return ALIASES.get(text.strip(" \t\n.!?,:").casefold())


def phrase(pattern):
    return re.compile(r"\b(?:" + pattern + r")\b", re.I)


# Match related concepts within one clause, independently of their order.
CONCEPTS = {
    "animation-vocabulary": (
        r"called|call|term|name|what.s|nama(?:nya)?|istilah",
        r"animations?|effects?|transitions?|parallax|motion|animasi|efek|transisi|gerakan"),
    "nein-defensive-code-review": (
        r"security|privacy|privasi|keamanan|keamanannya|data leaks?",
        r"check|review|audit|assess|inspect|risks?|implications?|patch|cek|tinjau|periksa"),
    "socratic-tutor": (
        r"quiz(?:zing)?|teach|tutor|practice|master|latihan|ajari(?:n)?|belajar|uji",
        r"one (?:question|problem|exercise) at a time|hints?|petunjuk|soal bertahap|satu per satu|bertahap"),
    "publication-writing-intelligence": (
        r"claims?|statements?|assertions?|klaim|pernyataan|argumen",
        r"citations?|cited|sources?|references?|evidence|kutipan|dikutip|sumber|rujukan|referensi"),
    "book-to-skill": (
        r"manual|handbook|guide|book|textbook|document|buku|panduan|modul|materi|turn|convert|transform|ubah",
        r"reusable (?:assistant |agent )?skills?|(?:into|as|jadi|menjadi) (?:an? )?(?:assistant |agent )?skill"),
    "verification-before-completion": (
        r"verify|retest|re-test|rerun|re-run|validate|confirm|check (?:the |my |this )?(?:fix|repair|correction)|"
        r"uji ulang|tes ulang|cek lagi|cek ulang|verifikasi|pastikan|periksa ulang",
        r"fix(?:es)?|patch|correction|repair|tests? pass(?:ed)?|checks|perbaikan(?:nya)?|diperbaiki|hasil(?:nya)?|berhasil"),
    "diagnosing-bugs": (
        r"cause|why|diagnose|investigate|trace|diagnosis|penyebab(?:nya)?|telusuri|cariin",
        r"bugs?|crash(?:es)?|errors?|failures?|fails?|failed|freezes?|hangs?|exceptions?|masalah|gagal|macet"),
}
CONCEPTS = {name: tuple(map(phrase, terms)) for name, terms in CONCEPTS.items()}
DELIVERABLES = {
    "verification-before-completion": phrase(
        r"(?:make sure|ensure)(?: that)? (?:the |this |my |our )?"
        r"(?:fix|patch|repair|correction|changes?|tests?|checks?) "
        r"(?:works?|worked|holds?|passes|pass|passed|succeeds?|is valid|is correct|did|does)"),
    "guizang-ppt-local": phrase(
        r"(?:buat|bikin|susun|rancang|siapkan)(?:kan|in)? (?:sebuah )?(?:slide(?: presentasi)?|presentasi|salindia)"
        r"|(?:make|build|create|prepare|draft|design) (?:an? )?(?:html )?(?:slides?|slide deck|presentation)"
        r"|presentasi html|slide presentasi|deck html|html (?:slides?|presentation)"),
    "nein-software-delivery": phrase(
        r"(?:buat|bikin|bangun|kembangkan|mengembangkan|implementasikan|build|create|implement|code|make)"
        r"(?:in|kan)? (?:(?:a|an|sebuah|simple|responsive|portfolio|personal|sederhana) ){0,4}"
        r"(?:web(?:site)?|situs|landing page|halaman web|aplikasi web)"
        r"|(?:website|situs|web) (?:portofolio|portfolio)|(?:tulis|kembangkan|mengembangkan) kode"),
    "nein-design-and-motion": phrase(
        r"(?:rancang|desain|design|redesign) (?:desain )?(?:antarmuka|tampilan|ui|layout|interface)"),
}
POWERPOINT = re.compile(r"(?<![\w-])(?:pptx?|power[ -]?point)(?![\w-])", re.I)
EXTRACT = phrase(r"(?:to|into|ke|jadi) (?:markdown|md)|markdown dari")
SLIDES = "guizang-ppt-local"
CHECK = "verification-before-completion"


def needs_format(text):
    return any(POWERPOINT.search(line) and not EXTRACT.search(line) for line in text.splitlines())


# Debugging a user-facing interaction or runtime symptom is diagnostic.
# Preserve generic code editing, tool names and explicit alternatives.
DEBUG_ACTION = phrase(r"debug(?:ging)?|troubleshoot(?:ing)?|diagnose|diagnosa")
RUNTIME = phrase(
    r"sign[ -]?(?:in|out)|log[ -]?(?:in|out)|authentication|autentikasi|registrasi|"
    r"upload|download|unggah(?:an)?|unduh(?:an)?|redirects?|"
    r"crash(?:es)?|exceptions?|hangs?|freez(?:e|es|ing)|timeouts?|timed out|"
    r"fail(?:s|ure|ed|ing)|stuck|blank|gagal|macet|lambat|lamban")
CODE_OBJECT = phrase(r"script|skrip|code|kode|function|fungsi|class|modul|module|implementation")


def security_concept(text):
    return (re.search(r"\b(?:jelas(?:kan|in)|apa itu|terangkan|explain|what is|pengertian)\b", text, re.I)
            and re.search(r"\b(?:keamanan|security|privasi|privacy)\b", text, re.I)
            and not re.search(r"\b(?:audit|review|periksa|risiko|risks?|cek|check|inspect|assess|kodeku|my|our)\b", text, re.I))


def intent_matches(text):
    for line in text.splitlines():
        if security_concept(line):
            yield "nein-everyday-curiosity", 0
        action = DEBUG_ACTION.search(line)
        if action and RUNTIME.search(line) and not CODE_OBJECT.search(line):
            yield "diagnosing-bugs", action.start()
        for name, patterns in CONCEPTS.items():
            matches = [p.search(line) for p in patterns]
            if all(matches):
                yield name, min(m.start() for m in matches)
        for name, pattern in DELIVERABLES.items():
            match = pattern.search(line)
            if match:
                yield name, match.start()


# A topic without a clear action may justify a suggestion, never an automatic step.
HINTS = [
    (phrase(r"slides?|presentasi|deck|salindia|paparan"), SLIDES),
    (phrase(r"tes|tests?|verify|recheck|cek|ulang|lagi|hasil|pastikan|beres|validasi"), CHECK),
    (phrase(r"error|crash|login|masalah|rusak|failures?|penyebab"), "diagnosing-bugs"),
    (phrase(r"web|website|coding|kode|code|html|css"), "nein-software-delivery"),
    (phrase(r"aman|security|privasi|risks?"), "nein-defensive-code-review"),
    (phrase(r"sources?|paper|essay|esai|artikel|pustaka|klaim|rujukan"), "publication-writing-intelligence"),
    (phrase(r"notes?|lecture|materi|catatan|kuliah"), "nein-learning-from-sources"),
    (phrase(r"teach|tutor|latihan|soal|belajar"), "socratic-tutor"),
]


def suggest(text, previous=None):
    names = [name for pattern, name in HINTS if pattern.search(text)]
    if previous in ("nein-software-delivery", "diagnosing-bugs"):
        names.extend([CHECK, "nein-defensive-code-review"])
    if previous == "nein-learning-from-sources":
        names.extend([SLIDES, "socratic-tutor"])
    return list(dict.fromkeys(names))[:3]
