# Contributing

Start with the [skill SDK](STUDIO.md). Run `python -I -B test_studio.py` and `python -I -B dashboard.py --check`. The repository tracks an explicit file list. For a new example, allow only its directory and three reviewed files in .gitignore.

Use synthetic fixtures. Run `python -I -B test_nein.py` and `git diff --cached --check`. Inspect every staged path. Include a minimal example, the expected behavior and the test result. Document source URLs, revisions and redistribution terms for borrowed work. Wait for license approval before offering third-party material. Keep generated files out of version control. See SECURITY.md for sensitive reports.
