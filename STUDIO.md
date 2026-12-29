# Build and test a skill

Use Python 3.10+ with the source checkout. For the portable CLI replace `nein.py` with `nein.pyz`. No account or package manager is needed.

## Try a package

```sh
python -I nein.py --studio validate examples/release-brief
python -I nein.py --studio guide examples/release-brief
python -I nein.py --studio compose "reproduce a bug then draft release notes" --package examples/release-brief
```

The plan contains `diagnosing-bugs`, `verification-before-completion` and `release-brief`, in that order. The middle step comes from the package's prerequisite. Try `"tanpa verification-before-completion lalu buat catatan rilis"` to see the exclusion block the plan.

## Write a new skill

Choose a new directory. Replace the example holder with the appropriate public attribution. Only use MIT for work you have permission to license under those terms.

```sh
python -I nein.py --studio init garden-notes --trigger "plant inventory" --license MIT --holder "Example contributors"
python -I nein.py --studio validate garden-notes
python -I nein.py --studio compose "plant inventory lalu diagram workflow" --package garden-notes
```

Edit the generated guide to describe the input, an ordered procedure and a specific acceptance check. Replace the starter tests with realistic, synthetic requests. Use the [release brief](examples/release-brief/skill.json) as a complete example. Run validation again after each edit.

## Package contract

A directory has exactly three regular UTF-8 files, at most 64 KiB each. Links and executable additions are rejected.

| File | Checks |
| --- | --- |
| skill.json | Schema 1, unique fields and ID, literal triggers, prerequisites and routing fixtures |
| SKILL.md | Exact generated name header and a nonempty body |
| LICENSE | NEIN's MIT template with the declared holder and 2026 notice |

The validator checks consistency. Review copyright ownership, third-party attribution and all guide instructions before sharing or using a package. This initial schema supports only this MIT template. Never change someone else's license to pass validation.

- Use a unique hyphenated lowercase ID up to 64 characters. Choose 1–12 literal phrases of two or more lowercase ASCII words, up to 80 characters each. Avoid built-in signals, overlapping triggers and routing operators.
- List up to eight prerequisite IDs in `requires`. Supply any referenced packages explicitly. Validate multiple packages together with `validate folder-one folder-two`. Cycles and missing dependencies fail validation.
- Include up to 40 distinct `[request, expected]` pairs with both a positive ID and a negative null. Null means no single skill was selected. Use `compose` to distinguish ambiguity from no match.
- The CLI exits with code 2 for invalid input. A valid plan request returns JSON with exit code 0. Check `status` before consuming steps.

## Compose and inspect

Separate up to twelve stages with `then`, `lalu`, `kemudian`, `->` or a semicolon. Use explicit stages for ordering. Repeat `--package` for up to 24 local packages. NEIN uses the existing router within each stage, expands prerequisites depth-first and includes each skill once. Exclusions apply across the plan. Unknown stages, ambiguous alternatives and excluded prerequisites return `clarify`. The `steps` array can contain a partial preview of resolved stages. Always check `status` before consuming a plan. The one-based `stage` field ties each step or issue to the original request. A blocked dependency excludes its dependent chain. Shared prerequisites appear only once. No plan executes tools. Exclusions alone return `empty`.

The Python API works from a trusted checkout with the project root on the import path.

```python
import studio

packages = studio.load(["examples/release-brief"])
plan = studio.compose("debug then draft release notes", packages)
if plan["status"] == "ready":
    for step in plan["steps"]:
        print(step["skill"], step["requires"])
```

Package guides are untrusted text. The SDK never imports plugin code, changes the built-in catalog or grants permission to run tools. Review each selected guide separately. Use `integrate.py --plan` for local dependency checks on a built-in integration.

## Verify a contribution

```sh
python -I -B test_studio.py
python -I -B dashboard.py --check --html benchmarks.html
```

Open the new HTML file locally. Expand a dataset for group scores and case IDs. Choose a new filename for each export. See [evaluation methodology](EVALUATION.md) for the routing thresholds.
