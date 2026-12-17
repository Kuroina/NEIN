"""Suggest a NEIN skill without running it."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
RULES = [('bandingkan opsi|compare options|ringkas operasi', 'nein-compare-and-summarize', 'NEIN'),
         ('review security|security review|cek keamanan|audit keamanan|review keamanan|verifikasi independen', 'nein-defensive-code-review', 'Veritas'),
         ('simply supported|vertical reactions|beam loading|balok|beban|reaksi tumpuan|tegangan|konversi satuan', 'nein-civil-engineering', 'Euclid'),
         ('debug|bug|refactor|pytest|kode python|coding|ruff', 'nein-software-delivery', 'Forge'),
         ('materi kuliah|tugas kuliah|belajar dari|ringkas catatan', 'nein-learning-from-sources', 'Sage')]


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
