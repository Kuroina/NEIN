# Routing evaluation

Run `python -I -B dashboard.py --html benchmarks.html` and open the file locally. The JSON output without `--html` includes one-based error IDs. The eight workflow cases check ordered steps or abstention separately from routing. CI runs these checks alongside the thresholds below.

[Historical counts](history.json) use each tagged router from v0.1.0 through v0.5.0 with the identical development and challenge labels. For v0.1.0 use the evaluator from v0.2.0. The newest column of results is computed from the checkout each time. The portable file does not bundle the evaluation fixtures.

## Adaptive routing in 0.6.0

The unchanged challenge improved from 27/30 to 30/30. The three previously missed or misrouted cases below informed development. Of the 30 exact decisions, 17 selected a skill and 13 correctly abstained.

A [second bilingual set](transfer.json) was committed in [9a06a8c](https://github.com/Kuroina/NEIN/commit/9a06a8c) before implementation. It covers exclusion scope, task intent, document conversion and ambiguous choices. The v0.5.0 router scored 13/24 and v0.6.0 scored 24/24. Both sets were visible during development and are regression tests. A separate blind evaluation would be needed to estimate generalization.

Run `python -I -B evaluate.py --transfer --check`. To repeat the old score, use the v0.5.0 source in a separate directory and pass the same transfer cases to its evaluate.evaluate function. CI requires exact decisions on all three labeled routing sets. The dashboard groups results by [rule strength](ADAPTIVE.md) and includes correct null decisions. A high score can still be wrong.

## Original routing changes in 0.2.0

The question is whether the router picks the intended skill or correctly withholds a suggestion. No model, personal prompts, network calls or runtime integrations are involved.

| Set | Version | Exact decisions | Wrong skill | Unwanted route | Missed request |
| --- | --- | ---: | ---: | ---: | ---: |
| Development | 0.1.0 | 33/60 | 7 | 15 | 5 |
| Development | 0.2.0 | 60/60 | 0 | 0 | 0 |
| Challenge | 0.1.0 | 16/30 | 4 | 9 | 1 |
| Challenge | 0.2.0 | 27/30 | 1 | 0 | 2 |

A wrong skill selects the wrong non-null ID. An unwanted route assigns an ID where the label calls for no selection. A missed request returns null for a labeled skill. Exact decisions include correct nulls. The challenge reduced incorrect suggestions from 13 to 1 while missing one additional request.

## Reproduce

Run these commands from the source root with Python 3.10+.

```sh
python -I -B benchmark.py
python -I -B evaluate.py --check
python -I -B evaluate.py --challenge --check
```

The [48 original regressions](benchmark.py) remain separate. The [60 development cases](routing_cases.json) were committed in [ad5eb95](https://github.com/Kuroina/NEIN/commit/ad5eb95) before the routing changes and used to refine them. The [30 challenge cases](challenge.json) were written after freezing the [router](https://github.com/Kuroina/NEIN/commit/9584cda). No rules were changed after seeing challenge results. These small synthetic sets share an author and vocabulary with the implementation. They do not establish real-world accuracy or assistant quality.

To repeat the baseline, extract the [v0.1.0 source](https://github.com/Kuroina/NEIN/archive/refs/tags/v0.1.0.zip) into a separate folder. Copy evaluate.py, routing_cases.json and challenge.json from this version into that folder. Run both evaluation commands there without --check. Labels are identical for both versions. The earlier release used a lower challenge threshold.

## Historical challenge errors through v0.5.0

| Case | Behavior | Intended result |
| --- | --- | --- |
| exclusions 6 | Exclusion continues into a request for a quiz | Suggest the tutor |
| context 6 | English practice outranks scheduling | Plan the session |
| positive 6 | Generic Markdown conversion has no matching trigger | Suggest MarkItDown |

The evaluator reports one-based case numbers within each group. Please contribute synthetic counterexamples with the expected skill or a reason to abstain. Future changes should use a fresh challenge set.
