# Contributing

For UI changes, run `python -I -B test_playground.py` and `python -I -B ui/check.py PATH_TO_RUNTIME` with a verified [Lemo runtime](INTEGRATIONS.md), Node 20+ and Chromium. Use synthetic collections. Preserve the independent benchmark labels and report changed decisions.

Start with the [skill SDK](STUDIO.md). Run `python -I -B test_studio.py` and `python -I -B dashboard.py --check`. The repository tracks an explicit file list. For a new example, allow only its directory and three reviewed files in .gitignore.

Use synthetic fixtures. Run `python -I -B test_nein.py` and `git diff --cached --check`. Inspect every staged path. Include a minimal example, the expected behavior and the test result. Document source URLs, revisions and redistribution terms for borrowed work. Wait for license approval before offering third-party material. Keep generated files out of version control. See SECURITY.md for sensitive reports.
