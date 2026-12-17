---
name: markitdown-local
description: Plan a document to Markdown conversion.
---

# Plan a document to Markdown conversion

Identify the source format and desired structure. Work on a copy and disable external retrieval. Preserve headings, tables and source locations. Compare a representative page with the result. Flag missed figures, merged cells and uncertain OCR.

Related software: [markitdown](https://github.com/microsoft/markitdown/tree/06dd724d5ea980f03a25de87a02f5d25c68addd3).


## Run explicitly

See [runtime requirements and example inputs](../../../INTEGRATIONS.md). Run from the checkout root after reviewing data and permissions.

```powershell
python -I -B integrate.py markitdown-local --runtime "$rt" --input integrations/examples/source.html
```
