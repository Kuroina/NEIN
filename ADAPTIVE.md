# Adaptive routing

The CLI and Python API use the same local rules. Routing never runs an integration. The default response still has four fields. Use `--explain` for details and `--discover` or `--profile` only when needed.

## Inspect a decision

```sh
python -I nein.pyz "debug Zotero" --explain
python -I nein.pyz "Zotero or Pandoc" --explain
python -I nein.pyz "Buat jadwal untuk latihan English" --explain
```

The first request has two equally specific matches. The second asks for a choice, so NEIN abstains. The last asks to schedule an activity. The scheduling action takes priority over the subject.

`confidence.score` measures the strength of a routing rule on an ordinal 0–100 scale. It has no probabilistic interpretation. The score does not authorize execution. The dashboard groups labeled decisions by band so contributors can inspect the rule on small synthetic sets.

| Band | Score | Deciding evidence |
| --- | ---: | --- |
| High | 100 | Explicit skill ID |
| High | 95 | One-time preference among alternatives |
| High | 90 | Comparison or scheduling intent |
| High | 85 | Multiword match or one-time tie preference |
| High | 80 | Validated package trigger |
| Medium | 75 | Saved choice among equally specific built-in skills |
| Medium | 65 | Single-word rule |
| Low | 50 | First mention breaks a tie |
| Abstain | 0 | No match, exclusion, blocked prerequisite or unresolved choice |

Inspect `reason` and `explanation` for the deciding rule. `matches` lists built-in signals and phrase lengths. `tied` identifies eligible choices for feedback. `options`, `excluded` and `blocked` appear when relevant. A scheduling verb or an explicit ID can outrank the longest phrase. Rules can misread ambiguous grammar.

## Discover a collection

From a source checkout, try the bundled sample.

```sh
python -I nein.py --list --discover examples
python -I nein.py "buat catatan rilis" --discover examples --explain
python -I nein.py --studio compose "debug then draft release notes" --discover examples
```

Select a parent directory with up to 256 entries and 24 immediate package folders. NEIN validates each folder containing skill.json with the [Studio contract](STUDIO.md). Invalid packages, links, cycles and conflicting triggers stop discovery. Review the package contents and permissions separately. No plugin code is imported. No global installation or background indexing occurs.

A local trigger competing with a built-in match normally returns options. Use an explicit ID or `--prefer` to resolve a choice. A denied prerequisite blocks selection. The composer expands prerequisites into ordered steps. The portable application supports external collections but does not include the examples directory.

## Teach a tie preference

Choose a private directory outside your checkout. The following commands use a path under your home directory.

```sh
python -I nein.pyz "debug Zotero" --profile "~/.nein-demo" --learn pyzotero-local --explain
python -I nein.pyz "debug another Zotero task" --profile "~/.nein-demo" --explain
python -I nein.pyz "debug Zotero" --profile "~/.nein-demo" --forget --explain
```

The second request reuses the choice because it has the same set of tied built-in IDs. The third removes that choice. A different tied set, a more specific rule, an explicit ID or an unresolved alternative will not inherit it. Use `--prefer` for a single call. Learning and forgetting require an eligible tie and cannot be combined with a one-time preference.

Only explicit edits write `nein-feedback-v1.json`. It stores sorted candidate IDs and a selected ID. Treat skill preferences as private. Raw requests, file contents, credentials and timestamps are excluded. The shell may keep command history. Keep the directory on a trusted local filesystem and out of sync folders. A lock prevents simultaneous edits and a temporary file is replaced atomically. If an edit is interrupted, inspect the folder and confirm no writer is running before removing a stale .nein-feedback.lock.

## Python API

```python
from pathlib import Path
import nein

result = nein.route("debug Zotero", explain=True, profile=Path.home() / ".nein-demo")
if result["confidence"]["band"] in {"low", "abstain"}:
    print(result["explanation"])
```

Only pass actual user requests. The host must keep retrieved text separate. Calling with `source="document"` fails before discovery or profile edits. The dashboard and default benchmarks run without preferences or external collections.
