# NEIN

[![Core and integrations](https://github.com/Kuroina/NEIN/actions/workflows/check.yml/badge.svg)](https://github.com/Kuroina/NEIN/actions/workflows/check.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-306998)](https://github.com/Kuroina/NEIN/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-276749)](LICENSE)

**Choose a workflow for an AI assistant from an English or Indonesian request.** NEIN ranks matching skill guides locally, explains its choice, and leaves execution to the host. The router needs only Python. It makes no network calls and requires no API key.

[Download](https://github.com/Kuroina/NEIN/releases/latest) · [Build a skill](STUDIO.md) · [36 skills](SKILLS.md) · [9 integrations](INTEGRATIONS.md) · [Architecture](ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md)

## Try the 0.9.0 source preview

Run `python -I -B nein.py --playground --language id` from this checkout for bilingual Studio. Core starts without model weights. [Enable local E5 suggestions](SEMANTIC.md) to compare candidates and confirm a proposed workflow. See [evaluation results and limitations](EVALUATION.md). The stable download below may predate these features.

## Open NEIN Studio

[Download nein.pyz](https://github.com/Kuroina/NEIN/releases/latest) and run it with Python 3.10 or newer.

```sh
python -I nein.pyz --playground
```

Inspect a routing decision, search 36 guides, or visualize a multi-step plan. Select any step for the matching rule and guide. The interface runs on your machine. Press Ctrl+C to stop it.

[![NEIN Studio with the optional release brief example loaded](ui/preview.png)](PLAYGROUND.md)

In the bilingual source preview, try `benerin kode abis itu cek keamanan`.

[Optional local semantic routing](SEMANTIC.md) · [Playground guide](PLAYGROUND.md) · [Add local packages](STUDIO.md) · [Inspect benchmark cases](EVALUATION.md)

## Adaptive Intelligence Engine

See why NEIN made a choice, discover local skills and teach it how to resolve a tie.

```sh
python -I nein.pyz "debug Zotero" --explain
python -I nein.pyz "debug Zotero" --profile "~/.nein-demo" --learn pyzotero-local
python -I nein.pyz "debug another Zotero task" --profile "~/.nein-demo" --explain
```

The first request has two equally specific matches. The second saves your choice locally. The third reuses it for the same tied skills. Omit the profile to keep routing stateless. [Inspect scoring rules, discover packages or forget a choice](ADAPTIVE.md).

## Compose a workflow

From a source checkout, try the example contributed skill.

```sh
python -I nein.py --studio validate examples/release-brief
python -I nein.py --studio compose "reproduce a bug then draft release notes" --discover examples
```

| Step | Selected guide | Why |
| --- | --- | --- |
| 1 | `diagnosing-bugs` | The request starts with reproduction |
| 2 | `verification-before-completion` | The release guide requires evidence |
| 3 | `release-brief` | The local package matches the second task |

The result is a JSON plan. You choose which steps to run. [Create your own package](STUDIO.md) or download the [offline benchmark dashboard](https://github.com/Kuroina/NEIN/releases/download/v0.7.0/benchmarks.html).

## Quick start

Download **nein.pyz** from [Releases](https://github.com/Kuroina/NEIN/releases/latest) and run it with Python 3.10 or later. The portable file contains the router, the skill development tools and all 36 Markdown guides. Use the source checkout for helper scripts, examples and external integrations.

```sh
python -I nein.pyz "security review of Zotero" --explain
python -I nein.pyz --guide nein-defensive-code-review
python -I nein.pyz --list
python -I nein.pyz --doctor
```

The first command returns the following decision.

```json
{
  "skill": "nein-defensive-code-review",
  "owner": "Veritas",
  "mode": "suggest",
  "executed": false,
  "reason": "phrase_length",
  "matches": [
    {"skill": "nein-defensive-code-review", "words": 2},
    {"skill": "pyzotero-local", "words": 1}
  ],
  "confidence": {"score": 85, "band": "high", "method": "rule_strength"},
  "explanation": "The most specific matching phrase wins."
}
```

The two-word phrase *security review* outranks the single word *Zotero*. A role is a suggestion. Read the [selected guide](.agents/skills/nein-defensive-code-review/SKILL.md) before deciding what the host should do.

## Work from source

```sh
git clone https://github.com/Kuroina/NEIN.git
cd NEIN
python -I -B nein.py "cek beban balok" --solo
python -I -B nein.py "debug Zotero" --prefer nein-software-delivery --explain
```

| Try this request | Selected skill | Suggested role |
| --- | --- | --- |
| `Audit Engineering` | [Civil engineering](.agents/skills/nein-civil-engineering/SKILL.md) | Euclid |
| `reproduce a bug` | [Bug diagnosis](.agents/skills/diagnosing-bugs/SKILL.md) | Forge |
| `diagram workflow` | [Workflow diagrams](.agents/skills/archify-local/SKILL.md) | Muse |

## Handling uncertainty

```sh
python -I nein.pyz "Zotero atau Pandoc?" --explain
python -I nein.pyz "Zotero atau Pandoc?" --prefer pandoc-local --explain
python -I nein.pyz "Jangan pakai Pandoc, cek keamanan saja" --explain
```

The first request returns a null skill and `reason: clarify`. The second picks the offered preference. The third excludes Pandoc and selects the security guide. Ask the user to choose when the reason is `clarify`.

An explicit skill ID in an affirmative instruction takes priority over phrases. Among equally specific phrases, the preferred skill wins, then the earliest mention. `--prefer` applies to one request. Use `--solo` for direct handling. Saved preferences are opt-in. Confidence is a rule score, not a probability.

## Offline examples

The [catalog](SKILLS.md) lists 36 guides across software, engineering, research, learning, media, and everyday tasks. Ten include executable examples with synthetic inputs.

```sh
python -I -B example_runner.py nein-learning-from-sources
python -I -B example_runner.py nein-trend-research
```

The first example separates notes with source locators from claims that still need evidence. Inspect [the input](example.json) alongside the output. A locator helps a reviewer find a source. It does not establish that the claim is correct.

## Optional integrations

| Task | Tools | Output |
| --- | --- | --- |
| Read a public repository or search an authorized citation library | Agent Reach, Pyzotero | Repository information or citation metadata |
| Convert documents and process references | MarkItDown, Pandoc | Markdown, HTML, or DOCX |
| Draw a block, map a workflow, or prepare slides | Anatomy, Archify, Guizang | SVG or HTML |
| Analyze audio or render a reviewed scene | Librosa, Lemo-Opuscar | Audio measurements or MP4 |

### Find the smallest setup for a task

From a source checkout, describe your task in English or Indonesian.

```sh
python -I -B integrate.py --plan "HTML to Markdown"
python -I -B integrate.py --plan "analisis frekuensi"
```

The first command checks MarkItDown alone. The second checks Librosa. Both return JSON with local requirements, expected data access and any setup arguments to review. An ambiguous choice such as `pandoc or librosa` returns options. Planning never installs a package or runs a workflow.

From a source checkout on **Windows x64, Linux x64 or macOS Apple Silicon with CPython 3.12**, check prerequisites, then install one package or all seven. A diagnostic requires no downloads. Existing verified packages are reused.

```powershell
python -I -B integrations/setup.py --doctor
python -I -B integrations/setup.py all
python -I -B integrate.py markitdown-local --input integrations/examples/source.html
```

The [setup guide](INTEGRATIONS.md) covers platform requirements, data access and examples. Each [CI run](https://github.com/Kuroina/NEIN/actions/workflows/check.yml) tests all nine tools on Windows and Ubuntu. Manual runs also test macOS 26 on Apple Silicon. Open the integration job summaries for individual results. Pyzotero uses a synthetic library on loopback.

## Routing benchmark

On a separate set of 40 new requests, the unchanged router made **18 exact decisions**. It missed 18 requests, chose the wrong skill twice and suggested a skill twice when it should have abstained. The biggest gap is recognizing unfamiliar wording. Open **Benchmarks** in Studio to inspect each case.

Run `python -I -B dashboard.py --html benchmarks.html` to compare release history and inspect missed cases. Omit `--html` for JSON. The eight workflow examples are scored separately from single-skill routing.

| Synthetic set | v0.5.0 | v0.6.0 |
| --- | ---: | ---: |
| Challenge | 27/30 | 30/30 |
| Additional bilingual cases | 13/24 | 24/24 |
| Original regressions | 48/48 | 48/48 |
| Development | 60/60 | 60/60 |

The challenge guided these changes. The additional cases were also visible during development. Exact decisions include correct abstentions. See [methods and limitations](EVALUATION.md).

## Development and verification

Run the same offline checks used by [CI](.github/workflows/check.yml). CI targets Linux, Windows and macOS 15 (Intel) with Python 3.10 and 3.14. The integration jobs use Python 3.12. The projection test requires Node.js.

```sh
python -I -B test_nein.py
python -I -B test_release.py
python -I -B benchmark.py
python -I -B test_routing.py
python -I -B test_setup.py
python -I -B test_studio.py
python -I -B test_adaptive.py
python -I -B test_playground.py
python -I -B evaluate.py --independent --check
python -I -B evaluate.py --transfer --check
python -I -B dashboard.py --check
python -I -B evaluate.py --check
python -I -B evaluate.py --challenge --check
node integrations/anatomy/smoke.mjs
python -I -B integrations/agent-reach/public_reach.py doctor
```

To contribute a skill, add a Markdown guide, a routing rule, and a regression case with synthetic data. Document any external sources and permissions in your pull request. Build a fresh portable file with `python -I -B build_cli.py nein.pyz`. See [contribution guidelines](CONTRIBUTING.md) and [security reporting](SECURITY.md).

## License and citation

Original NEIN contributions are available under the [MIT license](LICENSE). Keep the [third-party notices](THIRD_PARTY_NOTICES.md) with redistributed source. Separately installed tools and templates have their own terms.

Use [CITATION.cff](CITATION.cff) to cite NEIN and include the revision you used. The project follows the [Agent Skills file format](https://agentskills.io/specification) and [Citation File Format](https://citation-file-format.github.io/). CI uses [actions/setup-python](https://github.com/actions/setup-python) and [actions/checkout](https://github.com/actions/checkout/blob/d23441a48e516b6c34aea4fa41551a30e30af803/LICENSE).
