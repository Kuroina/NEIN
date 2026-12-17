# NEIN

NEIN helps an AI assistant choose a workflow from a user request. Five editable skill guides cover software delivery, defensive review, source-based learning, engineering calculations and comparison. The router uses English and Indonesian patterns. It returns a suggested role and skill. Your host controls execution.

## Install and try

Use Python 3.10 or later. There are no package downloads or account requirements. From the extracted project directory run these commands. Once released, clone with `git clone https://github.com/Kuroina/nein.git` and enter `nein`.

```sh
python -I -B test_nein.py
python -I -B nein.py "security review"
python -I -B nein.py "cek beban balok" --solo
python -I -B learning_outline.py < example.json
```

In PowerShell use `Get-Content -Raw example.json | python -I -B learning_outline.py` for the last command. Replace example.json only in a local working copy or pipe a separate file. Use synthetic examples in commits.

A security review suggests Veritas and nein-defensive-code-review. Open the corresponding SKILL.md under .agents/skills. An unknown request returns a null skill. The outline helper separates sourced notes from notes missing a link or locator. Verify claims independently.

## Status and attribution

Local release candidate. License pending maintainer approval. No permission to redistribute is granted here. See [architecture](ARCHITECTURE.md), [contributing](CONTRIBUTING.md) and [security](SECURITY.md).

Cite this software using [CITATION.cff](CITATION.cff) and the exact revision you tested. Skill file layout follows the [Agent Skills specification](https://agentskills.io/specification). The metadata follows [Citation File Format](https://citation-file-format.github.io/). CI uses [actions/checkout](https://github.com/actions/checkout) under its [MIT license](https://github.com/actions/checkout/blob/d23441a48e516b6c34aea4fa41551a30e30af803/LICENSE). No copy of that action is bundled.
