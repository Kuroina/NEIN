"""Replay Studio proposals on synthetic prompts, without applying changes to user data."""
import argparse
import json
from pathlib import Path
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import lite
import playground
import studio


def assess(prompt, expected, mode, engine=None):
    plan = playground.inspect_plan(prompt, {})
    if mode == "lite":
        lite.enhance(prompt, plan)
    elif mode == "semantic":
        engine.enhance(prompt, plan, mode, False, {})
    info = plan.get("intelligence", {})
    parts = studio.SEQUENCE.split(prompt)
    proposals = [s for s in info.get("stages", []) if s.get("proposal")]
    for row in proposals:
        parts[row["stage"]-1] = " then ".join(row["proposal"])
    if proposals:
        plan = playground.inspect_plan(" then ".join(parts), {})
    assert not plan["executed"]
    actual = [s["skill"] for s in plan["steps"]]
    if expected == actual and (not expected or plan["status"] == "ready"):
        outcome = "correct"
    elif actual and (not expected or plan["status"] == "ready" or any(s not in expected for s in actual)):
        outcome = "wrong"
    else:
        outcome = "unresolved"
    return outcome, len(proposals), info.get("notice")


def measure(rows, mode, models=None):
    try:
        import psutil
        process = psutil.Process()
    except ImportError:
        process = None
    engine = None
    if mode == "semantic":
        import semantic
        engine = semantic.Engine(models, playground.registry({}))
        engine.saved = lambda: {}
    results = dict(correct=0, wrong=0, unresolved=0, invalid=0, proposals=0,
                   control_errors=0, workflows_correct=0, fallbacks=0,
                   workflow_total=sum(len(expected)>1 for _, expected in rows),
                   controls=sum(not expected for _, expected in rows))
    timings, peak = [], 0
    for prompt, expected in rows:
        start = time.perf_counter()
        try:
            outcome, count, notice = assess(prompt, expected, mode, engine)
        except ValueError:
            results["invalid"] += 1
            continue
        timings.append((time.perf_counter()-start)*1000)
        results[outcome] += 1
        results["proposals"] += count
        results["control_errors"] += not expected and outcome == "wrong"
        results["workflows_correct"] += len(expected) > 1 and outcome == "correct"
        results["fallbacks"] += notice in ("busy", "resource_limit", "unavailable", "integrity")
        if process:
            peak = max(peak, process.memory_info().rss)
        if engine:
            time.sleep(.06)
    if engine:
        engine.unload()
    results.update(cases=len(rows), first_ms=round(timings[0], 2),
                   median_ms=round(statistics.median(timings[1:]), 2),
                   peak_sampled_mib=round(peak/1048576, 1) if process else None)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["core", "lite", "semantic"])
    parser.add_argument("--models", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--development", action="store_true")
    group.add_argument("--workflows", action="store_true")
    args = parser.parse_args()
    if args.mode == "semantic" and not args.models:
        parser.error("Semantic mode requires --models")
    name = "semantic_cases.json" if args.development else "lite_probes.json"
    rows = json.loads((ROOT / ("workflow_probes.json" if args.workflows else name)).read_bytes())
    print(json.dumps(measure(rows, args.mode, args.models)))
