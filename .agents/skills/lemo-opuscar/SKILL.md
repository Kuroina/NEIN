---
name: lemo-opuscar
description: Prepare a video render brief.
---

# Prepare a video render brief

Specify aspect ratio, frame rate, duration, ordered scenes and authorized assets. Check that scene durations match the target. Provide a frame-level review plan including subtitles and audio. Request separate approval before rendering or publishing.

Related software: [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar/tree/439b98af08b04400f8fd8a8dd19cd773c0c96532).


## Run explicitly

See [runtime requirements and example inputs](../../../INTEGRATIONS.md). Run from the checkout root after reviewing data and permissions.

```powershell
python -I -B integrate.py lemo-opuscar --runtime "$rt" --browser "$edge" --input integrations/lemo-opuscar/examples/balok-sederhana.html --output beam.mp4 --reviewed
```
