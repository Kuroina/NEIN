---
name: guizang-ppt-local
description: Plan a slide sequence.
---

# Plan a slide sequence

Write the audience decision first. Give each slide one claim, an evidence reference and an original visual direction. Check readability and narrative order. Deliver a storyboard without copying third-party templates or assets.

Related software: [guizang-ppt-skill](https://github.com/op7418/guizang-ppt-skill/tree/93d21bf4a73a851907a6eb00acbf30618236667a).


## Run explicitly

See [runtime requirements and example inputs](../../../INTEGRATIONS.md). Run from the checkout root after reviewing data and permissions.

```powershell
python -I -B integrate.py guizang-ppt-local --runtime "$rt" --input integrations/examples/deck.json --output deck.html
```
