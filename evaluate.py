"""Evaluate labeled requests without downloading or executing external code."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import nein


def evaluate(cases):
    results = {}
    errors = []
    seen = set()
    bands = {band: {"correct": 0, "total": 0} for band in ("high", "medium", "low", "abstain")}
    for group, rows in cases.items():
        counts = dict(correct=0, wrong=0, missed=0, false_route=0)
        for index, (prompt, expected) in enumerate(rows, 1):
            if prompt.casefold() in seen or (expected is not None and expected not in nein.OWNERS):
                raise ValueError("Duplicate prompt or unknown expected skill")
            seen.add(prompt.casefold())
            response = nein.route(prompt, explain=True)
            if response["executed"] is not False:
                raise RuntimeError("Unexpected execution")
            actual = response["skill"]
            bucket = bands[response["confidence"]["band"]]
            bucket["total"] += 1
            bucket["correct"] += int(actual == expected)
            issue = ("correct" if actual == expected else "missed" if actual is None else
                     "false_route" if expected is None else "wrong")
            counts[issue] += 1
            if issue != "correct":
                errors.append([group, index, expected, actual])
        results[group] = counts
    total = {k: sum(group[k] for group in results.values()) for k in counts}
    return {"version": nein.VERSION, "total": total, "groups": results, "errors": errors, "bands": bands}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--independent", action="store_true", help="Score the independent snapshot")
    selection.add_argument("--indonesian", action="store_true", help="Score Indonesian conversation regression cases")
    selection.add_argument("--transfer", action="store_true", help="Score additional bilingual requests")
    selection.add_argument("--challenge", action="store_true", help="Score the post-freeze set")
    args = parser.parse_args()
    filename = "transfer.json" if args.transfer else "challenge.json" if args.challenge else "routing_cases.json"
    if args.independent:
        filename = "independent.json"
    if args.indonesian:
        filename = "indonesian.json"
    report = evaluate(json.loads((ROOT / filename).read_bytes()))
    print(json.dumps(report, indent=2))
    if args.check:
        t = report["total"]
        target = 60 if args.indonesian else 24 if args.transfer else 30 if args.challenge else 60
        if args.independent:
            if sum(t.values()) != 40 or t["correct"] != 40:
                sys.exit("Independent snapshot regression")
        elif sum(t.values()) != target or t["correct"] != target:
            sys.exit("Routing evaluation failed")
