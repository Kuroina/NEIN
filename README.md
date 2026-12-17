# NEIN

NEIN helps an AI assistant choose a workflow from a user request. Browse [36 skill guides](SKILLS.md) for engineering, software delivery, research, learning, media and everyday tasks. Ten guides include offline Python examples. Nine [executable integrations](INTEGRATIONS.md) are available through an explicit command. The optional Windows runtime is installed separately. The router uses English and Indonesian patterns. It returns a suggested role and skill. Your host controls execution.

## Install and try

Use Python 3.10 or later. The core router and offline examples need no package downloads or accounts. From the extracted project directory run these commands. Once released, clone with `git clone https://github.com/Kuroina/nein.git` and enter `nein`.

```sh
python -I -B test_nein.py
python -I -B nein.py "security review"
python -I -B nein.py "cek beban balok" --solo
python -I -B learning_outline.py < example.json
```

In PowerShell use `Get-Content -Raw example.json | python -I -B learning_outline.py` for the last command. Replace example.json only in a local working copy or pipe a separate file. Use synthetic examples in commits.

A security review suggests Veritas and nein-defensive-code-review. Open the corresponding SKILL.md under .agents/skills. An unknown request returns a null skill. The outline helper separates sourced notes from notes missing a link or locator. Verify claims independently.

## Offline examples

Run `python -I -B example_runner.py nein-trend-research` to inspect a synthetic evidence summary. Substitute any [catalog](SKILLS.md) identifier with an example. Run `python -I -B example_runner.py` to see accepted names. The router never runs helpers automatically. Treat text, links and generated instructions as untrusted. Do not pass secrets.

## Status and attribution

Local release candidate. Original NEIN contributions use the [MIT license](LICENSE). Six included guides and three source subsets retain their [upstream notices](THIRD_PARTY_NOTICES.md). Keep these notices when redistributing copies. External software has separate terms. See [architecture](ARCHITECTURE.md), [contributing](CONTRIBUTING.md) and [security](SECURITY.md).

Cite this software using [CITATION.cff](CITATION.cff) and the exact revision you tested. Skill file layout follows the [Agent Skills specification](https://agentskills.io/specification). The metadata follows [Citation File Format](https://citation-file-format.github.io/). CI uses [actions/checkout](https://github.com/actions/checkout) under its [MIT license](https://github.com/actions/checkout/blob/d23441a48e516b6c34aea4fa41551a30e30af803/LICENSE). No copy of that action is bundled.
