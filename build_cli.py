"""Create a portable, deterministic Python application from an explicit file list."""
import argparse
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import nein


def build(output):
    files = {"nein.py": "nein.py", "studio.py": "studio.py", "adaptive.py": "adaptive.py", "LICENSE": "LICENSE", "CITATION.cff": "CITATION.cff",
             "THIRD_PARTY_NOTICES.md": "THIRD_PARTY_NOTICES.md"}
    for file in ("lite.py", "semantic.py", "intent_profiles.json", "language_rules.py", "skill_labels.json", "playground.py", "evaluate.py", "independent.json", "indonesian.json", "ui/index.html", "ui/app.css", "ui/app.js", "ui/locale.js"):
        files[file] = file
    for name in nein.OWNERS:
        entry = f".agents/skills/{name}/SKILL.md"
        files[entry] = entry
    for name in ("animation-vocabulary", "diagnosing-bugs", "documentation-and-adrs", "ponytail",
                 "socratic-tutor", "verification-before-completion"):
        notice = f".agents/skills/{name}/references/upstream.txt"
        files[notice] = notice
    with zipfile.ZipFile(output, "x") as archive:
        archive.writestr(zipfile.ZipInfo("__main__.py"), b"import nein\nnein.main()\n")
        for dest, src in sorted(files.items()):
            data = (ROOT / src).read_bytes().replace(b"\r\n", b"\n")
            archive.writestr(zipfile.ZipInfo(dest), data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
