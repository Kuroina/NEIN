---
name: anatomy
description: Plan an isometric illustration.
---

# Plan an isometric illustration

List the solids, dimensions, origin and visible faces. Choose one projection for all objects. Sketch occlusion order, then label the units. Inspect alignment at final size. Deliver a scene description if a renderer is unavailable.

Related software: [anatomy](https://github.com/wheresryan22/anatomy/tree/1482e8469b0a9e0d8cc18ea2740a01423d29ae80).


## Run explicitly

See [runtime requirements and example inputs](../../../INTEGRATIONS.md). Run from the checkout root after reviewing data and permissions.

```powershell
python -I -B integrate.py anatomy --input integrations/examples/block.json --output block.svg
```
