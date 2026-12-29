"""Create, validate and compose local NEIN guides. No plugin code is loaded."""
import argparse
import json
from pathlib import Path
import re
import sys
import zipfile

if not getattr(globals().get("__loader__"), "archive", None):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import nein

FILES = {"skill.json", "SKILL.md", "LICENSE"}
ID = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)+")
# Shared with Studio for replacing a single ambiguous stage. "Error terus"
# describes repetition, so only split "terus" before an action verb.
SEQUENCE = re.compile(
    r"\s*(?:;|->|\b(?:then|kemudian|(?<!minggu )(?<!bulan )(?<!tahun )(?<!hari )(?<!jam )lalu|"
    r"(?:habis|abis|setelah|sesudah)\s+itu|selanjutnya(?=,?\s+\w)|"
    r"(?:trus|terus|trs)(?=,?\s+(?:cek|bantu|cari|susun|bikin|buat|atur|uji|tes|periksa|"
    r"verifikasi|review|debug|ubah|konversi|audit|ringkas|rangkum|render|jangan|jgn|"
    r"pakai|pake|lanjut|banding|benerin|perbaiki|coba|tolong|pilih|pindah)\w*\b))\b,?)\s*", re.I)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def license_text(holder):
    require(isinstance(holder, str) and 1 <= len(holder) <= 100 and holder.isprintable()
            and holder.strip() == holder, "Provide a copyright holder")
    if getattr(globals().get("__loader__"), "archive", None):
        with zipfile.ZipFile(__loader__.archive) as archive:
            text = archive.read("LICENSE").decode()
    else:
        text = (nein.ROOT / "LICENSE").read_text("utf8")
    return text.replace("NEIN contributors", holder, 1).replace("\r\n", "\n")


def identifier(name):
    require(isinstance(name, str) and len(name) <= 64 and ID.fullmatch(name)
            and name not in nein.OWNERS and not nein.signals(name)
            and not (nein.EXCLUDE.search(name) or SEQUENCE.search(name) or nein.CHOICE.search(name)), "Use a unique lowercase hyphenated skill ID")


def init(folder, holder, trigger):
    name = folder.name
    identifier(name)
    manifest = dict(schema=1, id=name, license="MIT", holder=holder, triggers=[trigger],
                    requires=[], tests=[[trigger, name], ["skip " + trigger, None]])
    files = {"skill.json": json.dumps(manifest, indent=2) + "\n", "LICENSE": license_text(holder),
             "SKILL.md": f"---\nname: {name}\n---\n\n# {name}\n\nDescribe the inputs, steps and acceptance check.\n"}
    validate_manifest(manifest, files)
    folder.mkdir()
    for key, value in files.items():
        with (folder / key).open("x", encoding="utf8", newline="\n") as stream:
            stream.write(value)
    return {"created": name, "next": "Edit SKILL.md and add realistic routing tests"}


def unique(items):
    obj = {}
    for key, value in items:
        require(key not in obj, "Duplicate JSON key")
        obj[key] = value
    return obj


def validate_manifest(m, files):
    require(isinstance(m, dict) and set(m) == {"schema", "id", "license", "holder", "triggers",
            "requires", "tests"} and type(m["schema"]) is int and m["schema"] == 1, "Expected schema 1 fields")
    name = m["id"]
    identifier(name)
    require(m["license"] == "MIT" and files["LICENSE"].strip() == license_text(m["holder"]).strip(),
            f"{name}: expected matching MIT text and holder")
    header = f"---\nname: {name}\n---\n"
    require(files["SKILL.md"].startswith(header) and files["SKILL.md"][len(header):].strip(),
            f"{name}: missing guide or mismatched name")
    for key, limit in (("requires", 8), ("triggers", 12), ("tests", 40)):
        require(isinstance(m[key], list) and len(m[key]) <= limit, f"{name}: invalid {key}")
    for dep in m["requires"]:
        require(isinstance(dep, str) and (dep in nein.OWNERS or ID.fullmatch(dep)), "Invalid prerequisite")
    require(len(set(m["requires"])) == len(m["requires"]), "Duplicate prerequisite")
    require(m["triggers"], "Missing triggers")
    for phrase in m["triggers"]:
        require(isinstance(phrase, str) and len(phrase) <= 80 and
                re.fullmatch(r"[a-z0-9]+(?: [a-z0-9]+)+", phrase) and
                not (nein.BOUNDARY.search(phrase) or nein.EXCLUDE.search(phrase) or nein.CHOICE.search(phrase) or SEQUENCE.search(phrase)),
                f"{name}: use literal lowercase multiword triggers")
        require(not nein.signals(phrase) and not nein.identifiers(phrase), f"{name}: built-in trigger conflict")


def read_package(folder):
    def regular(p):
        return not p.is_symlink() and not getattr(p.lstat(), "st_file_attributes", 0) & 1024

    require(regular(folder) and folder.is_dir() and {p.name for p in folder.iterdir()} == FILES,
            "Expected only skill.json, SKILL.md and LICENSE in a plain directory")
    files = {}
    for key in FILES:
        path = folder / key
        require(regular(path) and path.is_file() and path.stat().st_size <= 65536, "Invalid package file")
        files[key] = path.read_text("utf8")
        require(all(c.isprintable() or c in "\n\t" for c in files[key]), "Control characters in package")
    m = json.loads(files["skill.json"], object_pairs_hook=unique)
    validate_manifest(m, files)
    return m, files["SKILL.md"]


def hits(text, packages):
    return [name for name, m in packages.items() if any(
        re.search(r"(?<![\w-])" + re.escape(term) + r"(?![\w-])", text, re.I)
        for term in [name, *m["triggers"]])]


def resolve(text, packages):
    positive, _ = nein.split_scope(text)
    core = nein.route(text, explain=True)
    custom = hits(positive, packages)
    if not custom or core["reason"] == "format":
        return core["skill"], core.get("options", []), core["reason"]
    options = list(dict.fromkeys(custom + (core.get("options") or ([core["skill"]] if core["skill"] else []))))
    return (options[0], [], "package_trigger") if len(options) == 1 else (None, options, "clarify")


def choose(text, packages):
    name, options, _ = resolve(text, packages)
    return name, options


def load(folders):
    require(len(folders) <= 24, "Maximum 24 packages")
    packages = {}
    for folder in folders:
        m, guide = read_package(Path(folder))
        name = m["id"]
        require(name not in packages, f"Duplicate skill {name}")
        packages[name] = dict(m, guide=guide)
    for name, m in packages.items():
        for phrase in m["triggers"]:
            require(hits(phrase, packages) == [name] and m["triggers"].count(phrase) == 1,
                    f"{name}: overlapping trigger")
            require(choose(phrase, packages)[0] == name, f"{name}: unreachable trigger")
        expand(name, packages, [], [])
        seen, labels = set(), set()
        for case in m["tests"]:
            require(isinstance(case, list) and len(case) == 2 and isinstance(case[0], str)
                    and case[1] in (name, None), f"{name}: expected [request, ID or null]")
            text, expected = case
            key = " ".join(text.lower().split())
            require(key not in seen, "Duplicate test")
            seen.add(key)
            labels.add(expected)
            require(choose(text, packages)[0] == expected, f"{name}: routing test {len(seen)} failed")
        require(labels == {None, name}, f"{name}: include positive and negative tests")
    return packages


def expand(name, packages, stack, ordered):
    require(name in nein.OWNERS or name in packages, f"Unknown prerequisite {name}")
    require(name not in stack, "Prerequisite cycle")
    if name not in ordered:
        for dep in packages.get(name, {}).get("requires", []):
            expand(dep, packages, stack + [name], ordered)
        ordered.append(name)


def compose(request, packages):
    require(isinstance(request, str) and 1 <= len(request) <= 4000, "Expected 1-4000 characters")
    parts = [request] if nein.PAUSE.search(request) else SEQUENCE.split(request)
    require(len(parts) <= 12 and all(x.strip() for x in parts), "Expected 1-12 nonempty stages")
    issues, excluded, matches = [], set(), []
    for index, part in enumerate(parts, 1):
        positive, negative = nein.split_scope(part)
        denied = set(hits(negative, packages) + nein.identifiers(negative) + list(nein.signals(negative)))
        excluded.update(denied)
        if not positive and negative:
            continue
        name, options, reason = resolve(part, packages)
        if name:
            matches.append((index, name))
            continue
        issue = {"stage": index, "reason": reason, "options": options}
        if denied:
            issue["excluded"] = sorted(denied)
        if reason == "no_match":
            previous = matches[-1][1] if matches else None
            issue["suggestions"] = nein.language_rules.suggest(positive, previous)
        issues.append(issue)

    # Validate each dependency chain before adding any of it to the preview.
    # A later exclusion can invalidate an earlier step, never unrelated chains.
    for issue in issues:
        for key in ("options", "suggestions"):
            if key in issue:
                issue[key] = [name for name in issue[key] if name not in excluded]
    ordered, requested = {}, set()
    for index, name in matches:
        chain = []
        expand(name, packages, [], chain)
        blocked = excluded.intersection(chain)
        if blocked:
            for dep in sorted(blocked):
                issues.append({"stage": index, "reason": "excluded", "skill": dep, "options": []})
            continue
        requested.add(name)
        for dep in chain:
            ordered.setdefault(dep, index)
    issues.sort(key=lambda item: item["stage"])
    steps = []
    for name, index in ordered.items():
        steps.append({"skill": name, "stage": index, "source": "package" if name in packages else "core",
                      "role": nein.OWNERS.get(name, "contributor"), "required": name not in requested,
                      "requires": packages.get(name, {}).get("requires", [])})
    return {"status": "clarify" if issues else "ready" if steps else "empty",
            "steps": steps, "issues": issues, "executed": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    new = commands.add_parser("init")
    new.add_argument("folder", type=Path)
    new.add_argument("--holder", required=True)
    new.add_argument("--license", choices=["MIT"], required=True)
    new.add_argument("--trigger", required=True)
    commands.add_parser("validate").add_argument("folders", nargs="+")
    plan = commands.add_parser("compose")
    plan.add_argument("request")
    source = plan.add_mutually_exclusive_group()
    source.add_argument("--package", action="append", default=[])
    source.add_argument("--discover", type=Path, help="Validate all direct package subfolders")
    commands.add_parser("guide").add_argument("folder")
    args = parser.parse_args(argv)
    try:
        if args.action == "init":
            report = init(args.folder, args.holder, args.trigger)
        elif args.action == "validate":
            packages = load(args.folders)
            report = {"valid": True, "skills": list(packages),
                      "tests": sum(len(m["tests"]) for m in packages.values())}
        elif args.action == "guide":
            sys.stdout.buffer.write(read_package(Path(args.folder))[1].encode())
            return
        else:
            packages = nein.adaptive.discover(args.discover) if args.discover else load(args.package)
            report = compose(args.request, packages)
        print(json.dumps(report, indent=2))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
