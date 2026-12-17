"""Run locally installed MarkItDown or Librosa against user-authorized files."""
import argparse
import json
import math
import os
from pathlib import Path
import sys


def markdown(path):
    from markitdown import MarkItDown
    return MarkItDown(enable_plugins=False).convert_local(str(path)).text_content


def audio_summary(path, duration):
    import librosa
    import numpy as np

    signal, rate = librosa.load(path, sr=22050, mono=True, duration=duration)
    if not signal.size:
        raise ValueError("Empty audio stream.")
    if not np.isfinite(signal).all():
        raise ValueError("Audio contains non-finite samples.")
    window = signal * np.hanning(signal.size)
    amplitude = np.abs(np.fft.rfft(window))
    amplitude[0] = 0
    peak = None if not np.max(amplitude) else float(np.argmax(amplitude)*rate/signal.size)
    return {"seconds_analyzed": round(signal.size/rate, 4),
            "analysis_sample_rate_hz": rate, "dominant_bin_hz": round(peak, 2) if peak is not None else None,
            "rms": round(float(math.sqrt(np.mean(signal**2))), 6)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation",choices=("markdown","audio"))
    p.add_argument("--runtime",type=Path,required=True)
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--seconds",type=int,default=20,choices=range(1,61))
    args = p.parse_args()
    root = args.runtime.resolve(strict=True)
    packages = root/"packages"
    source = args.input.resolve(strict=True)
    allowed = {".txt",".md",".html",".htm",".csv",".json"} if args.operation=="markdown" else {".wav",".flac",".ogg",".aiff"}
    if not packages.is_dir() or not source.is_file() or source.suffix.lower() not in allowed:
        p.error("Missing isolated runtime or unsupported local input.")
    if source.stat().st_size > (10_000_000 if args.operation=="markdown" else 100_000_000):
        p.error("File exceeds the local processing limit.")
    sys.path.insert(0,str(packages))
    if args.operation=="markdown":
        sys.stdout.write(markdown(source))
    else:
        os.environ["NUMBA_CACHE_DIR"]=str(root/"numba-cache")
        print(json.dumps(audio_summary(source,args.seconds),ensure_ascii=True,allow_nan=False))
