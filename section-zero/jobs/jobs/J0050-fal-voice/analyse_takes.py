#!/usr/bin/env python3
"""J0050: measure pace / pauses / pitch range of delivered Chatterbox takes (read-only).
Usage: whisper-venv/bin/python analyse_takes.py <wav...>  -> prints markdown table + JSON lines."""
import sys, json, subprocess, wave, numpy as np
from faster_whisper import WhisperModel

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32), 16000

def pitch_track(x, sr, hop=0.01, win=0.04, fmin=70, fmax=300):
    n, h = int(win*sr), int(hop*sr); out = []
    for i in range(0, len(x)-n, h):
        f = x[i:i+n] * np.hanning(n)
        if np.sqrt(np.mean(f**2)) < 0.02: continue
        ac = np.correlate(f, f, 'full')[n-1:]
        lo, hi = int(sr/fmax), int(sr/fmin)
        if hi >= len(ac): continue
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] / (ac[0] + 1e-9) > 0.45: out.append(sr / k)
    return np.array(out)

m = WhisperModel("small.en", device="cpu", compute_type="int8", local_files_only=True)
rows = []
for p in sys.argv[1:]:
    x, sr = load(p)
    segs, _ = m.transcribe(x, word_timestamps=True, language="en")
    words = [w for s in segs for w in s.words]
    if not words: continue
    span = words[-1].end - words[0].start
    gaps = [b.start - a.end for a, b in zip(words, words[1:])]
    pauses = [round(g, 2) for g in gaps if g >= 0.15]
    f0 = pitch_track(x, sr)
    st = 12*np.log2(np.percentile(f0, 95)/np.percentile(f0, 5)) if len(f0) > 10 else float('nan')
    r = dict(file=p.split('/')[-1], dur=round(len(x)/sr, 2), head=round(words[0].start, 2),
             tail=round(len(x)/sr - words[-1].end, 2), words=len(words),
             wps=round(len(words)/span, 2), wps_net=round(len(words)/(span - sum(pauses)), 2),
             pauses=pauses, f0_med=round(float(np.median(f0)), 1) if len(f0) else None,
             f0_range_st=round(float(st), 1), text=" ".join(w.word.strip() for w in words))
    rows.append(r); print(json.dumps(r), flush=True)
print("\n| take | dur s | words | w/s (span) | w/s (excl. pauses) | pauses ≥0.15 s | F0 median Hz | F0 range p5–p95 (semitones) |")
print("|---|---|---|---|---|---|---|---|")
for r in rows:
    print(f"| {r['file']} | {r['dur']} | {r['words']} | {r['wps']} | {r['wps_net']} | {', '.join(map(str, r['pauses'])) or '—'} | {r['f0_med']} | {r['f0_range_st']} |")
