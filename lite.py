"""Model-free, request-scoped evidence for unresolved Studio stages."""
from collections import defaultdict
from functools import lru_cache
import re
import time

import nein
import semantic
import studio

VERIFY = "verification-before-completion"
SECURITY = "nein-defensive-code-review"
SOFTWARE = {"diagnosing-bugs", "nein-software-delivery", SECURITY}
# Only accept short references whose object is supplied by the adjacent stage.
FOLLOW = (
    (SOFTWARE, VERIFY, r"(?:cek|tes|uji|periksa)(?: ulang| lagi)(?: hasilnya| itu)?|"
     r"(?:double[ -]?check|recheck|retest|verify)(?: it| that| the result)?|"
     r"(?:pastikan|konfirmasi) (?:berhasil|sudah beres|hasilnya)|make sure it works"),
    (SOFTWARE, SECURITY, r"(?:cek|audit|periksa) (?:privasi|keamanan|risiko)(?:nya)?|"
     r"(?:check|review) (?:it|that) for (?:security|privacy|risks)"),
    ({"nein-learning-from-sources", "publication-writing-intelligence"}, "socratic-tutor",
     r"quiz me(?: on (?:it|that))?|(?:tanya|tes) aku(?: soal itu)?"),
)


def followup(text, previous):
    phrase = " ".join(text.casefold().strip(" .?!").split())
    for origins, target, pattern in FOLLOW:
        if previous in origins and target != previous and re.fullmatch(pattern, phrase):
            return target


def grams(word):
    return {word[i:i+3] for i in range(len(word)-2)}


@lru_cache(maxsize=1)
def catalog():
    profiles = semantic.profiles()
    docs = semantic.vocabulary(" ".join(pair) for pair in profiles.values())
    index, fragments = defaultdict(dict), defaultdict(set)
    for skill, doc in zip(profiles, docs):
        for word, weight in doc.items():
            index[word][skill] = weight
            if len(word) >= 6:
                for fragment in grams(word):
                    fragments[fragment].add(word)
    return index, fragments


def rank(text):
    index, fragments = catalog()
    words = semantic.terms(text)
    evidence = defaultdict(dict)
    for word in sorted(words):
        key, scale = word, 1.0
        if word not in index and 6 <= len(word) <= 32:
            parts = grams(word)
            candidates = set().union(*(fragments.get(p, ()) for p in parts))
            # A unique near spelling can support an exact term, never win alone.
            close = [w for w in candidates if abs(len(w)-len(word)) <= 1
                     and 2*len(parts & grams(w)) >= .7*(len(parts)+len(grams(w)))]
            if len(close) != 1:
                continue
            key, scale = close[0], .65
        for skill, weight in index.get(key, {}).items():
            evidence[skill][key] = max(evidence[skill].get(key, 0), weight*scale)
    rows = [{"skill": skill, "similarity": round(sum(values.values()), 4),
             "hits": len(values), "exact": len(words.intersection(values))}
            for skill, values in evidence.items()]
    rows.sort(key=lambda r: (-r["similarity"], r["skill"]))
    return rows[:3], len(words)


def assess(rows, size):
    best = rows[0]
    runner = rows[1]["similarity"] if len(rows) > 1 else 0
    gap = round(best["similarity"]-runner, 4)
    # Require more separation for sparse or noisy requests.
    minimum = .85 if best["hits"]*2 < size or best["exact"] < 2 else .55
    offer = (best["exact"] and best["hits"] >= 2 and best["similarity"] >= 1.5
             and best["hits"]*2 >= size and gap >= minimum and runner < .7*best["similarity"])
    return gap, "supported" if offer else "close" if runner and gap < minimum else "weak"


def enhance(request, plan, single=False, packages=None, notice=None):
    start = time.perf_counter()
    info = plan["intelligence"] = dict(mode="semantic" if notice else "lite",
                                      source="lite", stages=[], ms=0)
    if notice:
        info["notice"] = notice
    if (nein.PAUSE.search(request) or nein.EXCLUDE.search(request) or semantic.CHECK.search(request)
            or any(i["reason"] != "no_match" for i in plan["issues"])):
        info.update(source="core", notice="protected")
        return plan
    parts = [request] if single else studio.SEQUENCE.split(request)
    known = {s.get("stage", 1): s["skill"] for s in plan["steps"] if not s["required"]}
    for issue in plan["issues"]:
        stage = issue["stage"]
        text = parts[stage-1]
        if (len(text) > 700 or nein.CHOICE.search(text) or nein.identifiers(text)
                or studio.hits(text, packages or {}) or nein.language_rules.needs_format(text)):
            continue
        if semantic.needs_clarification(text):
            info.setdefault("clarify_actions", []).append(stage)
            continue
        target = followup(text, known.get(stage-1))
        if target:
            info["stages"].append(dict(stage=stage, source="context", previous=stage-1,
                                       ranked=[], proposal=[target], band="context"))
            continue
        rows, size = rank(text)
        if not rows:
            continue
        gap, band = assess(rows, size)
        entry = dict(stage=stage, source="lite", ranked=rows, gap=gap, band=band)
        if band == "supported" and semantic.COMPOUND.search(text):
            entry["band"] = "compound"
        elif band == "supported":
            entry["proposal"] = [rows[0]["skill"]]
        info["stages"].append(entry)
    info["ms"] = round((time.perf_counter()-start)*1000, 2)
    return plan
