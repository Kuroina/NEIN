"""Build a self-contained routing report with no scripts or remote resources."""
import argparse
from html import escape
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import benchmark
import evaluate
import nein
import studio


def measure():
    scores = {}
    for key, filename in (("development", "routing_cases.json"), ("challenge", "challenge.json"),
                          ("transfer", "transfer.json"), ("independent", "independent.json")):
        scores[key] = evaluate.evaluate(json.loads((ROOT / filename).read_bytes()))
    cases = [
        ("debug then draft release notes", ["nein-software-delivery", "verification-before-completion", "release-brief"]),
        ("analisis frekuensi lalu buat catatan rilis", ["librosa-audio-analysis", "verification-before-completion", "release-brief"]),
        ("skip zotero; pandoc", ["pandoc-local"]),
        ("pandoc then pandoc", ["pandoc-local"]),
        ("zotero atau pandoc", "clarify"),
        ("draft release notes or pandoc", "clarify"),
        ("skip verification-before-completion; draft release notes", "clarify"),
        ("jangan buat catatan rilis", "empty"),
    ]
    packages = studio.load([ROOT / "examples/release-brief"])
    failed = []
    for index, (request, expected) in enumerate(cases, 1):
        result = studio.compose(request, packages)
        actual = ([s["skill"] for s in result["steps"]] if result["status"] == "ready" else result["status"])
        if result["executed"] or actual != expected:
            failed.append(index)
    return dict(version=nein.VERSION, regression=benchmark.evaluate(nein.route), **scores,
                workflows=dict(matched=len(cases)-len(failed), total=len(cases), missed_cases=failed),
                history=json.loads((ROOT / "history.json").read_bytes()))


HEADER = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>NEIN / Routing benchmarks</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f2;color:#152e30;font:16px/1.55 system-ui,sans-serif}
main{width:min(1040px,92%);margin:4vw auto}header,section,article{border-radius:15px;padding:clamp(16px,3vw,32px)}
header{background:#10363a;color:white}small,code{font:14px ui-monospace,monospace;overflow-wrap:anywhere}
header small{letter-spacing:.1em;color:#a5ecd1}h1{font-size:clamp(30px,5vw,52px);line-height:1.1;letter-spacing:-.04em;margin:22px 0 8px}
h2{margin:0 0 8px;font-size:22px}p{margin:8px 0}section,article{background:white;border:1px solid #dae3dd}
section,.cards{margin-top:16px}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
strong{display:block;font-size:clamp(25px,4vw,38px);letter-spacing:-.04em;font-variant-numeric:tabular-nums}
article{padding:18px}article:last-child{background:#d5f5e5}summary{cursor:pointer;font-weight:650;padding:14px 0}
details{border-top:1px solid #dce5e2}table{border-collapse:collapse;width:100%;text-align:right;font-variant-numeric:tabular-nums}
th,td{padding:10px 7px;border-bottom:1px solid #edf0ed}th:first-child{text-align:left}td{white-space:nowrap}
.bar{display:inline-block;width:12vw;max-width:160px;background:#e3eae6;height:9px;margin-right:12px}
i{display:block;background:#10785f;height:100%}aside{overflow:auto}footer{padding:20px;color:#455f60}
@media(max-width:680px){.cards{grid-template-columns:1fr 1fr}.bar{display:none}table{font-size:14px}}
</style><main>"""


def row(name, counts):
    score, total = counts["correct"], sum(counts.values())
    return (f'<tr><th scope="row">{escape(name)}</th><td><span class="bar"><i style="width:{100*score/total:.2f}%">'
            f'</i></span>{score}/{total}</td><td>{counts["wrong"]}</td><td>{counts["false_route"]}</td>'
            f'<td>{counts["missed"]}</td></tr>')


def table(rows):
    return ('<aside><table><thead><tr><th>Sample</th><th>Exact</th><th>Wrong</th><th>Unwanted</th>'
            '<th>Missed</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></aside>')


def render(data):
    version = escape(data["version"])
    html = [HEADER, f"<header><small>NEIN &nbsp; / &nbsp; v{version}</small><h1>Routing benchmarks</h1>"
            "<p>Offline decisions on bilingual, synthetic requests. Each set is scored separately.</p></header>",
            '<div class="cards">']
    for key in ("regression", "development", "challenge", "transfer", "workflows", "independent"):
        record = data[key]
        if "groups" in record:
            score, total = record["total"]["correct"], sum(record["total"].values())
        else:
            score, total = record["matched"], record["total"]
        html.append(f'<article>{key.title()}<strong>{score} / {total}</strong></article>')
    html.append("</div><section><h2>Release history</h2><p>Expand a set to inspect group scores and case IDs.</p>")
    for key in ("independent", "challenge", "transfer", "development"):
        record = data[key]
        rows = [row("v" + v, snapshot[key]) for v, snapshot in data["history"].items() if key in snapshot]
        rows.append(row("v" + version, record["total"]))
        html.append(f'<h3>{key.title()}</h3>' + table(rows))
        html.append(f'<details><summary>Inspect {key} cases in v{version}</summary>')
        html.append(table(row(group, values) for group, values in record["groups"].items()))
        html.append("<h4>Exact decisions by rule strength</h4><p>" + " &middot; ".join(
            f'{band.title()} {counts["correct"]}/{counts["total"]}'
            for band, counts in record["bands"].items() if counts["total"]) + "</p>")
        for group, index, expected, actual in record["errors"]:
            html.append(f'<p><code>{escape(group)} #{index}</code> expected <b>{escape(expected or "none")}</b>'
                        f' &middot; selected {escape(actual or "none")}</p>')
        html.append("</details>")
    html.append("</section><footer>Rule strength is a heuristic. Exact includes correct abstentions. The workflow set checks ordered plans, "
                "prerequisites and exclusions. These fixtures do not measure real-world accuracy or model quality. "
                "Independent cases were scored separately from development. Historical scores use the same development and challenge labels. See EVALUATION.md.</footer></main></html>")
    return "".join(html)


if __name__ == "__main__":
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--html", type=Path)
    command.add_argument("--check", action="store_true")
    args = command.parse_args()
    report = measure()
    if args.html:
        with args.html.open("x", encoding="utf8", newline="\n") as dest:
            dest.write(render(report))
    else:
        print(json.dumps(report, indent=2))
    if args.check and any(report[k]["total"]["correct"] != n for k, n in
                          (("challenge", 30), ("transfer", 24), ("development", 60))):
        sys.exit("Routing checks failed")
    if args.check and any(report[key]["missed_cases"] for key in ("workflows", "regression")):
        sys.exit("Regression or workflow checks failed")
