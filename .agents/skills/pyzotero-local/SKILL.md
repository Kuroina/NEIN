---
name: pyzotero-local
description: Review citation-library metadata.
---

# Review citation-library metadata

Use an authorized export or approved read-only connection. Compare title, year, authors and normalized DOI. Flag conflicting matches for manual review. Never merge records or include attachments, keys or private notes in output.

Related software: [pyzotero](https://github.com/urschrei/pyzotero/tree/77f9d6b7e7d3e1e8a9f18b9d2640cea8298f8dc5).


## Run explicitly

See [runtime requirements and example inputs](../../../INTEGRATIONS.md). Run from the checkout root after reviewing data and permissions.

```powershell
python -I -B integrate.py pyzotero-local --runtime "$rt" --doctor
```
