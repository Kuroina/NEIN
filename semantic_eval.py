"""Score known synthetic cases without updating preferences or launching a GPU."""
import argparse
import json
from pathlib import Path
import statistics
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import playground
import semantic


def measure(directory, paraphrases=False, holdout=False):
    import psutil
    process = psutil.Process()
    name, size = ("semantic_paraphrases.json", 50) if paraphrases else ("semantic_cases.json", 200)
    if holdout:
        name, size = "semantic_holdout.json", 60
    rows = json.loads((ROOT / name).read_bytes())
    assert len(rows) == len({p.casefold() for p, _ in rows}) == size
    engine = semantic.Engine(directory, playground.registry({}))
    timings, errors = [], []
    scores = dict(core=0, proposed=0, top3=0, indexed=0, exact_controls=0, control_proposals=0,
                  workflows=0, workflow_proposed=0, fallbacks=0)
    peak = 0
    before = process.cpu_times()
    with tempfile.TemporaryDirectory() as tmp:
        engine.memory = Path(tmp) / "unused.json"
        for n, (prompt, expected) in enumerate(rows, 1):
            plan = playground.inspect_plan(prompt, {})
            assert plan["executed"] is False
            direct = [s["skill"] for s in plan["steps"]]
            correct = direct == expected and (not expected or plan["status"] == "ready")
            scores["core"] += correct
            info = engine.enhance(prompt, plan, "semantic", False, {})["intelligence"]
            if info.get("notice"):
                scores["fallbacks"] += info["notice"] != "protected"
            stages = {i["stage"]: i for i in info["stages"]}
            if stages:
                timings.append(info["ms"])
            if len(expected) == 1 and 1 in stages:
                scores["indexed"] += 1
                scores["top3"] += expected[0] in [r["skill"] for r in stages[1]["ranked"][:3]]
            candidate = list(direct)
            if len(stages)==1 and 1 in stages and stages[1].get("proposal") and len(semantic.studio.SEQUENCE.split(prompt))==1:
                candidate = stages[1]["proposal"]
            if candidate != direct:
                accepted = playground.inspect_plan(" then ".join(candidate), {})
                assert accepted["status"] == "ready" and not accepted["executed"]
                assert [step["skill"] for step in accepted["steps"]] == candidate
            scores["proposed"] += candidate == expected
            if len(expected)>1:
                scores["workflows"] += correct
                scores["workflow_proposed"] += candidate == expected
            if not expected:
                scores["exact_controls"] += correct
                scores["control_proposals"] += bool(candidate)
            if candidate != expected:
                errors.append(n)
            peak = max(peak, process.memory_info().rss)
            time.sleep(.06)
    after = process.cpu_times()
    scores["cpu_seconds"] = round(after.user + after.system - before.user - before.system, 2)
    engine.unload()
    scores.update(cases=len(rows), missed_ids=errors, peak_sampled_mib=round(peak/1048576),
                  released_mib=round(process.memory_info().rss/1048576), measured=len(timings))
    if len(timings)>2:
        scores.update(cold_ms=timings[0], median_ms=statistics.median(timings[1:]),
                      p95_ms=sorted(timings[1:])[int(.95*(len(timings)-1))])
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--paraphrases", action="store_true")
    group.add_argument("--holdout", action="store_true")
    args = parser.parse_args()
    print(json.dumps(measure(args.directory, args.paraphrases, args.holdout)))
