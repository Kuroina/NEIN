---
name: pandoc-local
description: Prepare a cited document conversion.
---

# Prepare a cited document conversion

Check the document, bibliography and requested output. Map headings and citation keys before conversion. Avoid executable filters from untrusted sources. Compare citations, equations and captions against the input and flag unresolved keys.

Related software: [pandoc](https://github.com/jgm/pandoc/tree/b1cce4404b8c66bebe391a4e341204e1255bb039).


## Run explicitly

See [runtime requirements and example inputs](../../../INTEGRATIONS.md). Run from the checkout root after reviewing data and permissions.

```powershell
python -I -B integrate.py pandoc-local --runtime "$rt" --input README.md --output article.docx
```
