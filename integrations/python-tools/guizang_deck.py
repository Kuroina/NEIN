"""Create a local Swiss-style HTML deck from the audited Guizang template."""
import argparse
import hashlib
from html import escape
import json
from pathlib import Path
import re


TEMPLATE_SHA256 = "7e3d89f3f7f3fc2ae214e6505622917200d53bbe18de2c8b11530cabb0fdbdb0"
CSP = (
    '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
    'script-src \'unsafe-inline\'; style-src \'unsafe-inline\'; img-src data:; frame-src \'self\'">'
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    template = (args.runtime / "assets/template-swiss.html").read_bytes()
    if hashlib.sha256(template).hexdigest() != TEMPLATE_SHA256:
        parser.error("Guizang template did not match the pinned upstream source.")
    if args.input.stat().st_size > 100_000 or args.output.suffix.lower() != ".html":
        parser.error("Use a compact JSON input and a new .html output.")
    deck = json.loads(args.input.read_bytes())
    title, slides = deck["title"], deck["slides"]
    if not title or not 1 <= len(slides) <= 24:
        parser.error("Give the deck a title and 1 to 24 slides.")

    sections, notes = [], []
    for index, slide in enumerate(slides, 1):
        heading, points = slide["heading"], slide.get("points", [])
        if not heading or len(heading) > 90 or len(points) > 5 or any(len(p) > 140 for p in points):
            parser.error("Use a short heading and at most five brief points per slide.")
        replacement = "".join(f"<li>{escape(point)}</li>" for point in points)
        style = "accent" if index == 1 else "light"
        sections.append(
            f'<section class="slide {style}" data-slide-id="slide-{index}">'
            '<div class="canvas-card"><div style="margin:auto 0;max-width:68ch">'
            f'<h1 style="font-size:clamp(2rem,7vw,5rem);line-height:1.04">{escape(heading)}</h1>'
            f'<ul style="font-size:clamp(1rem,3vw,2rem);line-height:1.4">{replacement}</ul>'
            "</div></div></section>"
        )
        notes.append({"id": f"slide-{index}", "title": heading, "talk": points})
    result = template.decode("utf-8")
    result = re.sub(r"<title>.*?</title>", lambda _: f"<title>{escape(title)}</title>", result, count=1)
    result = result.replace("<head>", "<head>\n" + CSP, 1)
    result = re.sub(r'<link\b[^>]*\bhref="https?://[^"]+"[^>]*>\s*', "", result)
    result = re.sub(r'<script\b[^>]*\bsrc="https?://[^"]+"[^>]*></script>\s*', "", result)
    result = result.replace("<script>lucide.createIcons();</script>", "")
    result = re.sub(r'<script type="module">.*?</script>', "", result, flags=re.S)
    result, count = re.subn(r'<section class="slide accent".*?</section>\s*<!--.*?<section class="slide split".*?</section>',
                           lambda _: "\n".join(sections), result, count=1, flags=re.S)
    if count != 1:
        parser.error("Guizang slide template layout changed.")
    notes_json = json.dumps(notes, ensure_ascii=True).replace("<", "\\u003c")
    result, count = re.subn(r"const SPEAKER_NOTES = \[.*?\n\];",
                            lambda _: f"const SPEAKER_NOTES = {notes_json};", result, count=1, flags=re.S)
    if count != 1:
        parser.error("Guizang notes template layout changed.")
    attribution = (
        "<!-- Modified slide deck using the Guizang Swiss template. Source and license: "
        "https://github.com/op7418/guizang-ppt-skill/tree/93d21bf4a73a851907a6eb00acbf30618236667a "
        "GNU AGPL v3. Changes: slide content, presenter notes and offline loading. -->"
    )
    result = result.replace("<head>", "<head>" + attribution, 1)
    with args.output.open("x", encoding="utf-8", newline="\n") as output:
        output.write(result)
    print(str(args.output.resolve()))


if __name__ == "__main__":
    main()
