# Changelog

## 0.2.0

- Recognize common English and Indonesian exclusions before matching skill IDs.
- Ask for clarification through a null skill and an optional explanation when alternative skills compete. A matching preference can resolve the choice.
- **Behavior change** — equal phrase lengths now favor earlier mentions over catalog order after applying preferences. A null skill can indicate ambiguity or exclusion as well as no match.
- Publish [two evaluation sets](EVALUATION.md) with an error breakdown against 0.1.0 and CI regression checks.

## 0.1.0

First tagged release of the English and Indonesian workflow router.

- Browse 36 skill guides with `--list` and `--guide` in the portable Python application.
- Inspect competing matches with `--explain` and break ties with `--prefer`.
- Longer phrases now outrank shorter matches. Explicit IDs retain priority. Existing callers keep the original four JSON fields by default.
- Run ten offline examples and nine optional integrations from the source checkout.
- Check routing behavior with 48 synthetic fixtures and a cross-platform CI matrix.

### Compatibility

The core requires Python 3.10+. Full integration setup targets Windows x64 and Python 3.12. The portable application contains the guides and router only.
