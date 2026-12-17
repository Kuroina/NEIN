---
name: librosa-audio-analysis
description: Interpret local audio measurements.
---

# Interpret local audio measurements

Check sample rate, channels and duration of authorized audio. Pick a window and hop length appropriate to the event. Report frequency in Hz and time in seconds with resolution limits. Validate against a known test tone before interpreting peaks.

Related software: [librosa](https://github.com/librosa/librosa/tree/684ed31e256f7584154687fbb03f40cd1ae7a996).


## Run explicitly

See [runtime requirements and example inputs](../../../INTEGRATIONS.md). Run from the checkout root after reviewing data and permissions.

```powershell
python -I -B integrate.py librosa-audio-analysis --runtime "$rt" --input tone.wav
```
