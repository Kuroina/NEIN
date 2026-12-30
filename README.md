# NEIN

[![CI](https://github.com/Kuroina/NEIN/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/Kuroina/NEIN/actions/workflows/check.yml)
[![Release](https://img.shields.io/github/v/release/Kuroina/NEIN)](https://github.com/Kuroina/NEIN/releases/latest)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-306998)](https://github.com/Kuroina/NEIN/releases)
[![MIT](https://img.shields.io/badge/License-MIT-276749)](LICENSE)

**Turn an English or Indonesian request into a reviewable plan for an AI assistant.** NEIN selects skill guides, orders prerequisites and explains uncertain choices. Your host decides what to run. Core works offline with Python 3.10+ and needs no API key, account or model.

[Download NEIN](https://github.com/Kuroina/NEIN/releases/latest/download/nein.pyz) · [Bahasa Indonesia](README.id.md) · [Build a skill](STUDIO.md) · [Contribute](CONTRIBUTING.md) · [Roadmap](ROADMAP.md)

## Choose a router

| Studio mode | Choose it when | Requirements |
| --- | --- | --- |
| **Core** (default) | You want deterministic routing and explicit choices | Python standard library |
| **[Lite](LITE.md)** | You want suggestions for unresolved stages and short follow-ups | Same portable file, no model |
| **[Semantic E5](SEMANTIC.md)** | You want to compare a request with bilingual intent descriptions | Separate CPU runtime and model files |

Try `diagnosing-bugs lalu cek lagi` in Lite. Confirm the verification step, then inspect **JSON**. Studio keeps your words in `request` and records selections separately in `choices`. **Exports include the original text.** Review it before sharing. [See the export format](PLAYGROUND.md#export-a-plan).

## Your first workflow

Save [nein.pyz](https://github.com/Kuroina/NEIN/releases/latest/download/nein.pyz) in an empty directory. [Verify the download](RELEASING.md#verify-a-download), then open a terminal there. Substitute `python3` or `py -3` if needed.

```sh
python -I nein.pyz --doctor
python -I nein.pyz --studio compose "benerin kode abis itu cek keamanan"
```

The first command checks the 36 bundled guides. The second asks for a code change followed by a security review. Here are the key fields from the JSON plan.

```json
{
  "status": "ready",
  "steps": [
    {"skill": "nein-software-delivery", "stage": 1},
    {"skill": "nein-defensive-code-review", "stage": 2}
  ],
  "executed": false
}
```

Try `Zotero atau Pandoc?` to see how NEIN handles a choice. In a longer workflow, review unresolved stages before using the plan. Even a ready plan requires the host to review the guides and obtain any necessary permissions.

## Explore Studio

```sh
python -I nein.pyz --playground --language en
```

Switch to **ID** for Indonesian. Inspect the workflow graph, open a guide or compare the plan with its JSON. The server runs on loopback. Keep the session URL private and press Ctrl+C to stop it.

[![NEIN Studio showing three ordered steps with the release brief example loaded](ui/preview.png)](PLAYGROUND.md)

| I want to… | Start here |
| --- | --- |
| Explore the catalog or inspect a decision | [36 guides](SKILLS.md) · [Studio walkthrough](PLAYGROUND.md) |
| Resolve ties or reuse a local preference | [Adaptive routing](ADAPTIVE.md) |
| Compare semantic suggestions on CPU | [Optional multilingual E5](SEMANTIC.md) · [Evaluation](EVALUATION.md) |
| Build a package or understand the router | [Skill contract](STUDIO.md) · [Architecture](ARCHITECTURE.md) |
| Convert files, analyze audio or render diagrams | [9 optional integrations](INTEGRATIONS.md) |
| Report a problem or check compatibility | [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md) |

## Use the CLI from a host

```sh
python -I nein.pyz "security review of Zotero" --explain
python -I nein.pyz --guide nein-defensive-code-review
python -I nein.pyz "Zotero atau Pandoc?" --explain
```

The first command returns this decision. The score describes rule strength. It is not a probability.

```json
{
  "skill": "nein-defensive-code-review",
  "owner": "Veritas",
  "mode": "suggest",
  "executed": false,
  "reason": "intent",
  "matches": [
    {"skill": "nein-defensive-code-review", "words": 2},
    {"skill": "pyzotero-local", "words": 1}
  ],
  "confidence": {"score": 90, "band": "high", "method": "rule_strength"},
  "explanation": "The action and its context identify this skill."
}
```

The second command prints the selected guide. The third returns a null skill and asks for clarification. Pass `--prefer pandoc-local` after the user chooses Pandoc. Omit `--profile` for stateless routing.

## Develop from source

The portable file includes Studio and the skill tools. Clone the project for example packages, integration scripts and tests.

```sh
git clone https://github.com/Kuroina/NEIN.git
cd NEIN
python -I -B nein.py --studio validate examples/release-brief
python -I -B nein.py --studio compose "reproduce a bug then draft release notes" --discover examples
python -I -B verify.py
```

The example inserts `verification-before-completion` between diagnosis and release notes. [Create your own skill](STUDIO.md#write-a-new-skill) or try one of the [ten offline examples](SKILLS.md). The verification command uses the Python standard library. Optional adapters have [separate requirements](INTEGRATIONS.md).

## How well does routing work?

In a [48-case synthetic comparison](LITE.md#separate-48-case-comparison), Lite and E5 each matched 43 expected plans, including 21 of 24 workflows. Lite made three wrong selections and E5 made four. These measurements compare development builds and assume acceptance of primary proposals. They cover planning only. See the evaluation for limitations and release checks.

[Inspect the fixtures and method](EVALUATION.md) · [Download the offline Core dashboard](https://github.com/Kuroina/NEIN/releases/latest/download/benchmarks.html) · [Reproduce a release](RELEASING.md)

## License and citation

Original NEIN contributions use the [MIT license](LICENSE). Keep the [third-party notices](THIRD_PARTY_NOTICES.md) when redistributing. Optional tools and models retain their own terms. Cite the version and revision using [CITATION.cff](CITATION.cff). See the [Agent Skills specification](https://agentskills.io/specification) for guide structure.
