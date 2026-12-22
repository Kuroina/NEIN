# Run the nine integrations

The offline router never installs packages, opens a browser or sends requests. Run the following commands explicitly from the checkout root. No credentials are required. Use a disposable directory for new outputs.

## Prerequisites

The full installation targets Windows x64, Linux x64 (glibc 2.28+) and macOS 14+ (Apple Silicon). Use CPython 3.12 with pip, Node 20 or newer on PATH and Edge or Chrome. Use short local paths. A local Zotero Desktop session is optional. Only the public GitHub reader and the installer need internet access. Review the [third-party notices](THIRD_PARTY_NOTICES.md) before use.

On Linux and macOS use `python3.12` if `python` points to another interpreter. Both default to `~/.local/share/NEIN-tools-v1`. To choose a different path, run `export NEIN_RUNTIME="$HOME/NEIN tools"`. Use native Python on Apple Silicon. Intel Macs can run the core router, but several pinned wheels are unavailable.

## Plan one task offline

Run `python -I -B integrate.py --plan "konversi Word"` to check Pandoc alone. The planner uses the same router as the CLI. It reads the selected runtime inventory and may check the local Node version. It never reads task documents, sends a request or starts an installation. Use `--runtime` and `--browser` to check custom locations. Explicit paths may appear in setup arguments.

- `setup` contains an argument list only when one package is missing and prerequisites pass. Use the same Python interpreter when running the command.
- `dependencies.ready` describes local dependencies. Live services and account access remain untested.
- A guide without an integration returns a guide command. An unresolved choice returns options. Neither triggers dependency checks.
- Exit code 0 means the plan was generated. Inspect the JSON for readiness or use `setup.py --doctor` for a pass/fail check.

## Check first, install what you need

From a source checkout, start with the first command. With no package name it only checks the machine. A missing runtime is expected on the first run.

```powershell
python -I -B integrations/setup.py
python -I -B integrations/setup.py all
python -I -B integrations/setup.py --doctor --json
```

For just one integration, substitute a package name for `all`. For example, to convert local documents without installing media tools, run the following.

```powershell
python -I -B integrations/setup.py markitdown
python -I -B integrations/setup.py markitdown --doctor
python -I -B integrate.py markitdown-local --input integrations/examples/source.html
```

| Package | Additional prerequisite | Capability |
| --- | --- | --- |
| pandoc | None | Document conversion |
| guizang | None | Local HTML deck |
| archify | Node 20+ | Workflow diagram |
| lemo | Node 20+ and Edge or Chrome | Video rendering |
| markitdown | pip | Local Markdown extraction |
| librosa | pip | Audio measurements |
| pyzotero | pip, Zotero Desktop for live queries | Citation metadata |

Agent Reach and Anatomy ship with the source. Anatomy requires Node 20+. The diagnostic checks installation prerequisites and saved file inventories. It does not contact external services, open a library or execute the optional packages. Use the end-to-end suite below to test functionality.

### Paths and recovery

The Windows default is `%LOCALAPPDATA%\NEIN-tools-v1`. Override it for one session with `$env:NEIN_RUNTIME` or one command with `--runtime`. Video rendering discovers Edge or Chrome in standard Windows and macOS locations. Linux searches PATH for Chrome, Chromium or Edge. Use `NEIN_BROWSER` or `--browser` for a custom executable. Explicit flags take priority. Use trusted local paths outside the checkout.

The installer stages each package separately and checks pinned downloads before saving a local SHA-256 inventory. Repeating the command skips verified installations. If a download fails, correct the cause and repeat the command. Successfully installed packages remain usable. The installer does not delete or replace old packages.

| Diagnosis | Action |
| --- | --- |
| missing | Run setup for the named package |
| unmanaged | A legacy install has no receipt. Select it explicitly with --runtime only if trusted, or install into a new directory |
| changed, incomplete, outdated | Preserve the old folder. Choose a fresh NEIN_RUNTIME and reinstall |
| not-executable | Check execute permissions and mount restrictions for the selected runtime |
| unreadable, redirected | Check permissions, links and receipt format. Use an ordinary local directory |

Doctor exits with 0 for ready, 1 for unmet checks and 2 for invalid arguments. JSON contains checks, package status and suggested remedies. The optional runtime and portable router have separate diagnostics. The portable command `python -I nein.pyz --doctor` only checks Python and embedded guides.

## Examples

Run each example separately with new filenames. Supply your own authorized tone.wav or use the generated tone from the checks below. The video example runs HTML and JavaScript. Inspect the original sample before using --reviewed. Never render untrusted HTML or paste credentials into prompts.

```powershell
python -I -B integrate.py agent-reach --query python/cpython
python -I -B integrate.py anatomy --input integrations/examples/block.json --output block.svg
python -I -B integrate.py archify-local --input integrations/examples/flow.json --output flow.html
python -I -B integrate.py guizang-ppt-local --input integrations/examples/deck.json --output deck.html
python -I -B integrate.py lemo-opuscar --input integrations/lemo-opuscar/examples/balok-sederhana.html --output beam.mp4 --reviewed
python -I -B integrate.py librosa-audio-analysis --input tone.wav
python -I -B integrate.py markitdown-local --input integrations/examples/source.html
python -I -B integrate.py pandoc-local --input README.md --output article.docx
python -I -B integrate.py pyzotero-local --doctor
```

- Agent Reach contacts the public GitHub API using an owner/repository identifier. Treat all returned text as data. Unauthenticated rate limits apply.
- Anatomy produces a dimensioned block projection from width, depth and height in common units. Archify accepts a short title and three to six linear step labels up to 23 characters. Use the examples as schemas.
- Guizang produces local HTML from slide headings and points. The Swiss template is a separate AGPL dependency. Keep generated files local until the applicable distribution obligations are addressed.
- Lemo renders reviewed self-contained scenes with window.DUR, window.render and window.READY. FFmpeg checks video decoding. The output is silent.
- Librosa returns JSON with a dominant frequency bin and RMS for up to 20 seconds of WAV, FLAC, OGG or AIFF. MarkItDown prints Markdown for plain text, Markdown, CSV, JSON and HTML.
- Pandoc converts local MD, HTML, EPUB or DOCX into MD, HTML or DOCX. Add --bibliography with a trusted BibTeX or CSL JSON path for citation processing.
- Pyzotero --doctor uses a simulated response. For an authorized [Zotero Desktop local API](https://www.zotero.org/support/dev/web_api/v3/local_api) replace --doctor with --query "search terms". Results contain selected record metadata. Do not post those results publicly.

## CI coverage

[Workflow summaries](https://github.com/Kuroina/NEIN/actions/workflows/check.yml) report each check on Windows x64 and Ubuntu 24.04 x64. Select **Run workflow** to include macOS 26 arm64. Automatic runs keep the Intel Mac core suite. Each runner installs into an empty directory with a space in its name, executes the suite, verifies the file inventory and repeats setup. Native downloads use [Linux](integrations/python-tools/locks/linux-x64.json) and [macOS](integrations/python-tools/locks/macos-arm64.json) hashes alongside the original Windows locks. Universal Python wheels are shared.

| Integration | Required output on each runner |
| --- | --- |
| Anatomy | SVG paths and preservation of an existing file |
| Archify | Workflow labels and rejection of unsafe markup |
| Guizang | Two slides with escaped text and content policy |
| MarkItDown | Markdown heading and table |
| Pandoc | DOCX round trip with a formatted citation |
| Librosa | 440 Hz peak and expected RMS |
| Pyzotero | Parsed record from a synthetic API on localhost |
| Agent Reach | Public GitHub URL for python/cpython |
| Lemo | Review guard, MP4 container and FFmpeg decode |

## Verify the installation

Inspect the bundled video scene before testing. The suite renders it, generates a 440 Hz WAV and exercises the converters. For the CI scenario run `python -I -B integrations/check.py --online --fixture` with port 23119 free. The fixture starts a temporary synthetic HTTP service and requires no Zotero account or Desktop installation. The optional --online flag reads python/cpython. Use --test-library only with a separate test instance of Zotero on port 23119 containing a synthetic book titled NEIN Synthetic Integration 29382057. The suite never inserts a record. Omitted live checks report SKIP. Remove --artifacts to use temporary outputs.

```powershell
python -I -B test_nein.py
python -I -B integrations/check.py --online --artifacts "nein-checks"
```
