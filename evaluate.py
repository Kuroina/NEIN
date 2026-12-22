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
    for group, rows in cases.items():
        counts = dict(correct=0, wrong=0, missed=0, false_route=0)
        for index, (prompt, expected) in enumerate(rows, 1):
            if prompt.casefold() in seen or (expected is not None and expected not in nein.OWNERS):
                raise ValueError("Duplicate prompt or unknown expected skill")
            seen.add(prompt.casefold())
            response = nein.route(prompt)
            if response["executed"] is not False:
                raise RuntimeError("Unexpected execution")
            actual = response["skill"]
            issue = ("correct" if actual == expected else "missed" if actual is None else
                     "false_route" if expected is None else "wrong")
            counts[issue] += 1
            if issue != "correct":
                errors.append([group, index, expected, actual])
        results[group] = counts
    total = {k: sum(group[k] for group in results.values()) for k in counts}
    return {"version": nein.VERSION, "total": total, "groups": results, "errors": errors}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--challenge", action="store_true", help="Score the post-freeze set")
    args = parser.parse_args()
    filename = "challenge.json" if args.challenge else "routing_cases.json"
    report = evaluate(json.loads((ROOT / filename).read_bytes()))
    print(json.dumps(report, indent=2))
    if args.check:
        t = report["total"]
        if args.challenge:
            if sum(t.values()) != 30 or t["correct"] < 27 or t["wrong"] + t["false_route"] > 1 or t["missed"] > 2:
                sys.exit("Challenge threshold failed")
        elif sum(t.values()) != 60 or t["correct"] < 60:
            sys.exit("Routing evaluation failed")
