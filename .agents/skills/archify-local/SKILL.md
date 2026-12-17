---
name: archify-local
description: Specify a workflow diagram.
---

# Specify a workflow diagram

Give each process a stable identifier and each decision labeled exits. Separate data movement from control flow. Trace a successful path and a failure path. Output nodes and edges with a legend and flag disconnected steps.

Related software: [archify](https://github.com/tt-a1i/archify/tree/0533457447cf40c351ac2a1744ab642053b88a01).


## Run explicitly

See [runtime requirements and example inputs](../../../INTEGRATIONS.md). Run from the checkout root after reviewing data and permissions.

```powershell
python -I -B integrate.py archify-local --runtime "$rt" --input integrations/examples/flow.json --output flow.html
```
