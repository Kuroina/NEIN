# Roadmap

[Current release](https://github.com/Kuroina/NEIN/releases/latest) · [Changes](CHANGELOG.md) · [Suggest a use case](https://github.com/Kuroina/NEIN/issues/new/choose)

## Local candidate

| Version | Capability | Evidence |
| --- | --- | --- |
| 0.10.0 | Model-free suggestions, follow-up context and resource fallback | [Local evaluation](LITE.md) |

## Delivered

| Version | Capability | Evidence |
| --- | --- | --- |
| 0.9.1 | Bilingual onboarding and repeatable release checks | [Verification](RELEASING.md) |
| 0.9.0 | Optional CPU E5 suggestions, corrections and bilingual Studio | [Evaluation](EVALUATION.md) · [Semantic mode](SEMANTIC.md) |
| 0.8 / 0.7.1 | Indonesian routing and Studio interface, shipped with 0.9.0 | [Playground](PLAYGROUND.md) |
| 0.7 | Studio, registry and plan inspection | [Browser tests](ui/smoke.mjs) |
| 0.6 | Adaptive decisions and opt-in preferences | [Profiles](ADAPTIVE.md) |
| 0.5 | Custom skill validation and workflow composition | [Skill tooling](STUDIO.md) |
| 0.3–0.4 | Optional runtimes and platform checks | [Integration coverage](INTEGRATIONS.md#ci-coverage) |
| 0.1–0.2 | Offline routing, exclusions and ambiguity | [Regression sets](EVALUATION.md) |

## Proposed milestones

These are proposals. Timing and scope depend on evidence from contributors. Core should keep working offline with the Python standard library.

| Milestone | Goal | How to decide whether it is ready |
| --- | --- | --- |
| 0.10 | Better handling of unfamiliar wording | Compare new paraphrases, incorrect routes, abstentions, latency and peak memory against 0.9 |
| 0.11 | Python SDK | Install in a clean environment and test documented inputs, outputs and errors |
| 0.12 | Optional MCP server | Demonstrate local plan inspection from a compatible client with no implicit execution |
| 0.13 | Community skills | Validate third-party examples, attribution and trigger conflicts |
| 0.14 | Evaluation tools | Separate tuning fixtures from unseen probes and publish reproducible comparisons |
| 0.15 | Studio usability | Test editing and recovery with keyboard, narrow screens and reduced motion |
| 1.0 candidate | Compatibility and maintenance | Publish migration guidance and test existing CLI workflows against the candidate |

A useful proposal includes one synthetic request, the expected result and the cost of a wrong decision.
