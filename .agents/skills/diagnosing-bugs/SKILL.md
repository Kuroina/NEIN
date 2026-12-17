---
name: diagnosing-bugs
description: Diagnose a regular functional bug or performance regression with a reproducible test and safe instrumentation.
---

Capture the expected and observed behavior. Create one repeatable test with a synthetic input and a clear failure assertion. Reduce the input until the failure is isolated. Rank two or three plausible causes and choose a measurement that distinguishes them. Confirm the root cause with a small fix and rerun the original path and regression check. Remove temporary instrumentation. Keep request headers and private logs out of handoffs, and avoid credentials or live trace replays. Scope this workflow to ordinary defects and defensive fixes. Seek an authorized synthetic fixture or label uncertainty if the symptom cannot be reproduced.

This portable adaptation uses the available runtime directly. See the pinned [source and license](references/upstream.txt).
