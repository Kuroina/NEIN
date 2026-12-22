"""Run the pinned Pandoc converter or use Pyzotero with an authorized local library."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import native


HERE = Path(__file__).resolve().parent
PANDOC_FORMATS = {".md": "markdown", ".html": "html", ".docx": "docx", ".epub": "epub"}
PANDOC_OUTPUTS = {key: PANDOC_FORMATS[key] for key in (".md", ".html", ".docx")}


def convert(args):
    lock = native.resolve("pandoc", HERE / "locks/pandoc.json")
    executable = args.runtime.resolve(strict=True) / f"pandoc-{lock['version']}{native.SUFFIX}"
    if executable.is_symlink():
        raise ValueError("The pinned Pandoc executable must be a regular file.")
    with executable.open("rb") as binary:
        if hashlib.file_digest(binary, "sha256").hexdigest() != lock["executable_sha256"]:
            raise ValueError("Pandoc executable does not match the verified release.")

    source = args.input.resolve(strict=True)
    output = args.output
    input_format = PANDOC_FORMATS.get(source.suffix.lower())
    output_format = PANDOC_OUTPUTS.get(output.suffix.lower())
    if not input_format or not output_format or not source.is_file() or source.stat().st_size > 50_000_000:
        raise ValueError("Use an authorized MD, HTML, DOCX or EPUB input up to 50 MB and a MD, HTML or DOCX output.")
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        raise ValueError("Use a new output name in an existing folder.")

    options = ["--sandbox", "--from", input_format, "--to", output_format, "--standalone", "--wrap=none"]
    if args.citeproc:
        options.append("--citeproc")
    if args.bibliography:
        bibliography = args.bibliography.resolve(strict=True)
        if not args.citeproc or not bibliography.is_file() or bibliography.suffix.lower() not in {".bib", ".json"}:
            raise ValueError("Use --citeproc with an authorized local .bib or CSL JSON file.")
        options.extend(["--bibliography", str(bibliography)])
    with TemporaryDirectory(prefix="nein-pandoc-", dir=output.parent) as temp:
        temporary = Path(temp) / f"out{output.suffix}"
        subprocess.run([str(executable), *options, "--output", str(temporary), str(source)],
                       cwd=temp, check=True, timeout=90)
        with output.open("xb") as final:
            final.write(temporary.read_bytes())
    print(str(output.resolve()))


def zotero_search(args):
    from importlib.metadata import version

    packages = args.runtime.resolve(strict=True) / "packages"
    if not packages.is_dir():
        raise ValueError("Restore the pinned Pyzotero runtime before use.")
    sys.path.insert(0, str(packages))
    import httpx2
    from pyzotero import zotero

    lock = json.loads((HERE / "locks/pyzotero.json").read_bytes())
    installed = version("pyzotero")
    if installed != lock["version"]:
        raise ValueError("Installed Pyzotero version differs from the lock.")

    def search(client, query, limit):
        library = zotero.Zotero("0", "user", local=True, client=client)
        records = library.top(q=query, limit=limit)
        return [{field: row["data"].get(field) for field in ("key", "title", "date", "itemType")}
                for row in records[:limit]]

    if args.doctor:
        def fixture(request):
            if request.method != "GET" or request.url.host != "127.0.0.1" or request.url.port != 23119:
                raise ValueError("Pyzotero attempted an unexpected request.")
            return httpx2.Response(200, json=[{"data": {"key": "NEINFIX1", "title": "Synthetic NEIN citation",
                                                       "date": "2026", "itemType": "book"}}])

        with httpx2.Client(transport=httpx2.MockTransport(fixture), trust_env=False) as client:
            rows = search(client, "synthetic", 1)
        if not rows or rows[0]["title"] != "Synthetic NEIN citation":
            raise ValueError("Pyzotero did not parse the synthetic API result.")
        print(json.dumps({"version": installed, "synthetic_local_api": "passed"}))
        return
    query = (args.query or "").strip()
    if not 1 <= len(query) <= 160:
        raise ValueError("Supply one authorized and specific Zotero search.")
    with httpx2.Client(trust_env=False, timeout=5, follow_redirects=False) as client:
        rows = search(client, query, args.limit)
    print(json.dumps(rows, ensure_ascii=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="tool", required=True)
    pandoc = commands.add_parser("pandoc", help="Convert authorized local documents with the pinned executable.")
    pandoc.add_argument("--runtime", type=Path, required=True)
    pandoc.add_argument("--input", type=Path, required=True)
    pandoc.add_argument("--output", type=Path, required=True)
    pandoc.add_argument("--citeproc", action="store_true")
    pandoc.add_argument("--bibliography", type=Path)
    zotero = commands.add_parser("zotero", help="Run a synthetic diagnostic or a scoped local Zotero read.")
    zotero.add_argument("--runtime", type=Path, required=True)
    options = zotero.add_mutually_exclusive_group(required=True)
    options.add_argument("--doctor", action="store_true")
    options.add_argument("--query")
    zotero.add_argument("--limit", type=int, choices=range(1, 21), default=5)
    args = parser.parse_args()
    if args.tool == "pandoc":
        convert(args)
    else:
        zotero_search(args)


if __name__ == "__main__":
    main()
