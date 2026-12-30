# Changelog

## 0.10.0 (Intelligence 2.0 and Lite)

- Preserve the original request when confirming a skill. Studio exports now include request text and stage choices. Review files before sharing.
- Improve Indonesian summary requests and exclusions. Distinguish security explanations from code reviews.

- Improve runtime diagnosis and verification stages. Ask for clarification on unsupported actions and vague continuations. Add a separate 48-case evaluation.
- Add opt-in Lite routing in Studio with a cached bilingual vocabulary, spelling evidence and clarification choices.
- Interpret short follow-ups using the immediately preceding resolved step. Confirm suggestions before applying them.
- Fall back to Lite when E5 is busy or below the resource threshold. Keep Core as the default.
- Add offline tests and a separate 40-case routing evaluation. See [limitations](LITE.md).

## 0.9.1 (Open Source Foundation)

- Add an Indonesian quick start, refresh the Studio screenshot and link directly to release assets.
- Test the README examples against the portable app and check local documentation links in CI.
- Add one offline verification command and a repeatable release build with SHA-256 checksums.
- Add contributor templates, community standards and monthly GitHub Actions dependency checks.
- Keep the 0.9.0 routing behavior, model settings and runtime requirements.

## 0.9.0

- Calibrate suggestions using the existing bilingual vectors and term evidence. Keep ambiguous choices explicit and include 60 additional routing checks.

- Refine E5 ranking with compact bilingual intent profiles and capped term weights. Reuse the catalog matrix between requests and add 50 separate synthetic paraphrases.

- Add optional E5 suggestions, validated workflow proposals, score explanations and opt-in local corrections.
- Keep the standard-library Core as the default and release E5 after 40 seconds of inactivity.
- Add 200 synthetic routing probes. The experimental Qwen adapter is disabled by default. Live GPU validation remains incomplete.

## 0.8.0 (included in 0.9.0)

- Switch Studio between Indonesian and English. Select a starting language with `--playground --language id` or use the browser default.
- Recognize conversational Indonesian, mixed-language tasks, exclusions and pauses. Treat “terus” as a separator before task verbs.
- Replay 60 Indonesian development cases separately from the 40-case snapshot. The latter scores 40/40 after tuning on known examples.
- Recognize bilingual catalog names and task intent. Retain matched stages as a draft when a stage needs clarification.
- Ask before substituting HTML for PowerPoint. The slide integration exports HTML only.
- Check custom packages for trigger conflicts with the expanded built-in vocabulary.

## 0.7.1 (included in 0.9.0)

- Navigate Studio with keyboard search, a role graph and a responsive workspace.
- Inspect numbered workflow steps, adjust the canvas and review the benchmark outcome distribution.

## 0.7.0

- Open a local playground from the portable CLI or source with `--playground`.
- Search built-in guides and validated local collections, inspect prerequisites and export plans.
- Replay 40 independently authored synthetic cases. The unchanged router scored 18/40.
- Run browser interactions at five viewport widths in integration CI.

## 0.6.0

- Explain rule strength and tie decisions. Discover validated package collections in the router and composer.
- Save or forget a local preference for tied built-in skills without retaining prompts.
- Improve bilingual exclusion boundaries, scheduling intent and Markdown conversion while preserving Pandoc for Word, DOCX and EPUB.
- Add 24 bilingual regression cases and per-band counts to the offline dashboard.

## 0.5.0

- Create and validate local skill packages from source or the portable CLI.
- Compose ordered plans with prerequisites, exclusions and clarification on ambiguous steps.
- Add a bilingual release brief example and verify its MIT text and routing cases in CI.
- Generate an offline HTML or JSON report with historical routing scores and eight separate workflow checks.

## 0.4.0

- Plan a task offline with `integrate.py --plan`. Check only the suggested integration and review the setup it needs.
- Add hash-pinned Linux x64 and macOS arm64 dependencies to the CPython 3.12 installer. Preserve Windows runtime receipts.
- Discover Chromium browsers on Linux and macOS and verify native executable permissions.
- Run nine integrations on Windows and Linux, plus Apple Silicon on manual runs, with per-check summaries, a live public GitHub read and a synthetic Zotero HTTP endpoint.

## 0.3.0

- Run the portable CLI with --doctor to verify Python and embedded guides.
- Diagnose optional Windows dependencies locally, including per-package prerequisites, with human-readable and JSON output.
- Discover runtime and browser paths automatically. Install one package or all seven and reuse verified installs.
- Stage each package separately. Preserve legacy and changed folders and report how to recover.
- Exercise fresh install, repeat install and document generation on Windows CI. Add offline tests for interrupted setup and modified files.
- Fix negation with typographic apostrophes.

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
