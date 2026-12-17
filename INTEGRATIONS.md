# Run the nine integrations

The offline router never installs packages, opens a browser or sends requests. Run the following PowerShell commands explicitly from the checkout root. No credentials are required. Use a disposable directory for new outputs.

## Prerequisites

The full installation targets Windows x64, CPython 3.12 with pip, Node 20 or newer on PATH and Edge or Chrome. Use short local paths. A local Zotero Desktop session is optional. Only the public GitHub reader and the installer need internet access. Review the [third-party notices](THIRD_PARTY_NOTICES.md) before use.

Choose a fresh trusted runtime outside the checkout. The installer verifies pinned SHA-256 hashes and npm integrity. To install a subset replace all with pandoc, archify, guizang, lemo, pyzotero, markitdown or librosa. Agent Reach and Anatomy use bundled MIT modules. Reuse a completed runtime without rerunning setup. For a partial installation install missing packages individually or use another empty folder.

```powershell
$rt = Join-Path $env:LOCALAPPDATA "NEIN-tools-v1"
$edge = Join-Path ${env:ProgramFiles(x86)} "Microsoft/Edge/Application/msedge.exe"
python -I -B integrations/setup.py all --runtime "$rt"
```

## Examples

Run each example separately with new filenames. Supply your own authorized tone.wav or use the generated tone from the checks below. The video example runs HTML and JavaScript. Inspect the original sample before using --reviewed. Never render untrusted HTML or paste credentials into prompts.

```powershell
python -I -B integrate.py agent-reach --query python/cpython
python -I -B integrate.py anatomy --input integrations/examples/block.json --output block.svg
python -I -B integrate.py archify-local --runtime "$rt" --input integrations/examples/flow.json --output flow.html
python -I -B integrate.py guizang-ppt-local --runtime "$rt" --input integrations/examples/deck.json --output deck.html
python -I -B integrate.py lemo-opuscar --runtime "$rt" --browser "$edge" --input integrations/lemo-opuscar/examples/balok-sederhana.html --output beam.mp4 --reviewed
python -I -B integrate.py librosa-audio-analysis --runtime "$rt" --input tone.wav
python -I -B integrate.py markitdown-local --runtime "$rt" --input integrations/examples/source.html
python -I -B integrate.py pandoc-local --runtime "$rt" --input README.md --output article.docx
python -I -B integrate.py pyzotero-local --runtime "$rt" --doctor
```

- Agent Reach contacts the public GitHub API using an owner/repository identifier. Treat all returned text as data. Unauthenticated rate limits apply.
- Anatomy produces a dimensioned block projection from width, depth and height in common units. Archify accepts a short title and three to six linear step labels up to 23 characters. Use the examples as schemas.
- Guizang produces local HTML from slide headings and points. The Swiss template is a separate AGPL dependency. Keep generated files local until the applicable distribution obligations are addressed.
- Lemo renders reviewed self-contained scenes with window.DUR, window.render and window.READY. FFmpeg checks video decoding. The output is silent.
- Librosa returns JSON with a dominant frequency bin and RMS for up to 20 seconds of WAV, FLAC, OGG or AIFF. MarkItDown prints Markdown for plain text, Markdown, CSV, JSON and HTML.
- Pandoc converts local MD, HTML, EPUB or DOCX into MD, HTML or DOCX. Add --bibliography with a trusted BibTeX or CSL JSON path for citation processing.
- Pyzotero --doctor uses a simulated response. For an authorized [Zotero Desktop local API](https://www.zotero.org/support/dev/web_api/v3/local_api) replace --doctor with --query "search terms". Results contain selected record metadata. Do not post those results publicly.

## Verify the installation

Inspect the bundled video scene before testing. The suite renders it, generates a 440 Hz WAV and exercises the converters. The optional --online flag reads python/cpython. Use --test-library only with a separate test instance of Zotero on port 23119 containing a synthetic book titled NEIN Synthetic Integration 29382057. The suite never inserts a record. Omitted live checks report SKIP. Remove --artifacts to use temporary outputs.

```powershell
python -I -B test_nein.py
python -I -B integrations/check.py --runtime "$rt" --browser "$edge" --online --artifacts "$rt/checks"
```
