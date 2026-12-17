---
name: agent-reach
description: Find public repository evidence.
---

# Find public repository evidence

Narrow the question to a public repository, branch and time range. Use a public source only with authorization. Record the revision and link each claim to a file or issue. Distinguish project claims from observed behavior. Stop on a login wall.

Related software: [Agent-Reach](https://github.com/Panniantong/Agent-Reach/tree/8d9ecc1f5521fe7d223cde782aaa4005695e2671).


## Run explicitly

See [runtime requirements and example inputs](../../../INTEGRATIONS.md). Run from the checkout root after reviewing data and permissions.

```powershell
python -I -B integrate.py agent-reach --query python/cpython
```
