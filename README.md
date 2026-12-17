# NEIN

[![Offline checks](https://github.com/Kuroina/NEIN/actions/workflows/check.yml/badge.svg)](https://github.com/Kuroina/NEIN/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-276749)](LICENSE)

**NEIN routes English and Indonesian requests to reusable workflows for AI assistants.** Run it locally to get a skill ID and a suggested role, then open the corresponding Markdown guide. The router uses ordered rules and runs without a model, network access, or an API key.

[Skill catalog](SKILLS.md) · [Integrations](INTEGRATIONS.md) · [Architecture](ARCHITECTURE.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Try it in a minute

Use Python 3.10 or later. The core router and ten offline examples use only the standard library.

```sh
git clone https://github.com/Kuroina/NEIN.git
cd NEIN
python -I -B nein.py "security review"
```

```json
{
  "skill": "nein-defensive-code-review",
  "owner": "Veritas",
  "mode": "suggest",
  "executed": false
}
```

Open the [defensive review guide](.agents/skills/nein-defensive-code-review/SKILL.md) to see what the assistant should check. The host decides whether to use it. A role name is a recommendation. Routing alone never starts an agent or runs a tool.

| Try this request | Selected skill | Suggested role |
| --- | --- | --- |
| `Audit Engineering` | [Civil engineering](.agents/skills/nein-civil-engineering/SKILL.md) | Euclid |
| `reproduce a bug` | [Bug diagnosis](.agents/skills/diagnosing-bugs/SKILL.md) | Forge |
| `diagram workflow` | [Workflow diagrams](.agents/skills/archify-local/SKILL.md) | Muse |

An explicit skill ID takes priority over keyword matches. Use `--solo` for direct handling. Unmatched requests return a null skill. Review ambiguous matches before acting.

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

The [Windows setup guide](INTEGRATIONS.md) covers installation, data access, examples, and end-to-end checks. The full suite has been tested on Windows x64 with Python 3.12, Node.js, Edge, and a separate Zotero Desktop test profile. Other platforms have not been verified for the full suite.

## Development and verification

Run the same offline checks used by [CI](.github/workflows/check.yml). The projection test requires Node.js.

```sh
python -I -B test_nein.py
node integrations/anatomy/smoke.mjs
python -I -B integrations/agent-reach/public_reach.py doctor
```

To contribute a skill, add a Markdown guide, a routing rule, and a regression case with synthetic data. Document any external sources and permissions in your pull request. See [contribution guidelines](CONTRIBUTING.md) and [security reporting](SECURITY.md).

## License and citation

Original NEIN contributions are available under the [MIT license](LICENSE). Keep the [third-party notices](THIRD_PARTY_NOTICES.md) with redistributed source. Separately installed tools and templates have their own terms.

Use [CITATION.cff](CITATION.cff) to cite NEIN and include the revision you used. The project follows the [Agent Skills file format](https://agentskills.io/specification) and [Citation File Format](https://citation-file-format.github.io/). CI uses [actions/checkout](https://github.com/actions/checkout/blob/d23441a48e516b6c34aea4fa41551a30e30af803/LICENSE).
