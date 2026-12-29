# Contributing to NEIN

Start with a small, reproducible example. English and Indonesian reports are welcome. Read the [code of conduct](CODE_OF_CONDUCT.md) and use [security reporting](SECURITY.md) for sensitive findings.

## First contribution

| If you noticed… | Start with | Evidence to include |
| --- | --- | --- |
| A request selected the wrong guide | [Routing report](https://github.com/Kuroina/NEIN/issues/new?template=routing.md) | Synthetic prompt, mode, expected skill or abstention, actual result |
| An installation or UI failure | [Bug report](https://github.com/Kuroina/NEIN/issues/new?template=bug.md) | Version, platform and minimal reproduction |
| A missing skill or feature | [Proposal](https://github.com/Kuroina/NEIN/issues/new?template=proposal.md) | Use case, expected output and dependency cost |
| A confusing example | [Quick start](README.md) or [Indonesian guide](README.id.md) | The exact command you tested and a short correction |

## Run a local check

Fork the project, clone your fork and create a topic branch. With Python 3.10+ in the repository root, run the full offline Python checks or a focused suite.

```sh
git switch -c fix/clarify-routing
python -I -B test_routing.py
python -I -B test_docs.py
python -I -B verify.py
```

No model download or account is needed for these checks. The suite uses a temporary loopback server. Node and browser checks run separately in [CI](.github/workflows/check.yml).

- **Routing** — reproduce the issue before editing. Add a regression and a counterexample. Preserve benchmark labels and describe any changed decisions. Keep real prompts out of fixtures.
- **Skills** — follow [the skill guide](STUDIO.md). Start with `python -I -B nein.py --studio validate examples/release-brief`. Check triggers, exclusions and prerequisites. Add only the reviewed package directory and its three files to the allowlist. Include source URLs, versions, permissions and notices for borrowed material.
- **UI** — run `python -I -B test_playground.py` and `python -I -B ui/check.py PATH_TO_RUNTIME` with a verified Lemo runtime, Node 20+ and Chromium. Check keyboard navigation, both languages and narrow screens. Hide session URLs.
- **Integrations** — review [data access and runtime requirements](INTEGRATIONS.md) before running any online test. Keep the runtime outside the checkout.

## Before opening a pull request

The repository ignores unlisted paths. If a new file is missing, use `git check-ignore -v PATH` and allow only the intended file in `.gitignore`. Stage individual files, inspect `git diff --cached` and run `git diff --cached --check`. Explain the user-visible behavior, tests run and any skipped checks. Leave publishing to maintainers. See [release verification](RELEASING.md).
