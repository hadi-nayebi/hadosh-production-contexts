#!/usr/bin/env python3
"""Audio checks on the mix stems (STANDARDS A1-A6, explainer-audio-mix §2). Video-agnostic.

    python3 tools/mix.py out.wav --stems stems/      # writes the stems and stems.json
    python3 tools/audioqa.py stems/ [final.mp4]      # thresholds from video.json standards.audio

Checks, each separately per voice or agent clip (voiced 50 ms frames only: above the clip's peak
minus `gateBelowPeak` dB and above `gateFloor`):
  A3 separation: speech level minus each other stem (music, fx, ...) over the same frames is at
     least `separationMin` dB. Each stem is measured on its own; measuring music alone isn't compliance.
  A4 music: reports music's distance from `musicTarget` dB under speech.
  A5 effect onsets: every onset in the fx stem within `effectGap` s of voiced speech must also keep
     `separationMin` dB under that speech.
  A5 gap effects: in the gaps (farther than `effectGap` s from voiced speech), the fx stem's short-term
     level (400 ms) stays at least `gapUnder` dB under the loudest short-term level of the nearest
     voice clip (an effect at speech level competes with the voice even in a gap: Hadi, r3 sound review S1).
  A6 beds: any stretch of `bed.minSeconds` or longer where a non-voice stem's floor (its minimum
     level over a `bed.window` s sliding window) stays above `bed.floor` dBFS: a continuous drone,
     room tone or noise under everything, even with effects on top.
  A1 loudness: if a final file is given, integrated loudness within `lufs` ± tolerance and true
     peak at or below `truePeakMax` (ffmpeg ebur128).
Levels are RMS over 50 ms frames after a 100 Hz high-pass (an approximation of short-term speech
loudness). Exit code 1 on any failure.
"""
import json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent.parent
S = json.loads((root / 'video.json').read_text())['standards']['audio']
d = Path(sys.argv[1]); meta = json.loads((d / 'stems.json').read_text()); SR = meta['sr']; HOP = int(0.05 * SR)

def read(p):
    with wave.open(str(p)) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int32).astype(np.float64) / 2147483648
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (100 / np.maximum(f, 1)) ** 4); return np.fft.irfft(X, len(x))
def frames_db(x):
    n = len(x) // HOP; y = x[:n * HOP].reshape(n, HOP); return 10 * np.log10((y * y).mean(1) + 1e-14)

stems = {b: read(d / f'{b}.wav') for b in meta['buses']}
lev = {b: frames_db(x) for b, x in stems.items()}
fails, notes = [], []
voiced_any = np.zeros(len(next(iter(lev.values()))), bool)
for c in meta['clips']:
    a, b = c['from'] // HOP, c['to'] // HOP
    v = lev[c['bus']][a:b]; gate = max(v.max() - S['gateBelowPeak'], S['gateFloor']); m = v > gate
    if not m.any(): continue
    voiced_any[a:b] |= m
    sp = 10 * np.log10(np.mean(10 ** (v[m] / 10)))
    for bus, L in lev.items():
        if bus in (c['bus'],) or bus in ('voice', 'agents'): continue
        o = 10 * np.log10(np.mean(10 ** (L[a:b][m] / 10)))
        sep = sp - o
        if sep < S['separationMin']: fails.append(f"A3 {c['id']}: speech − {bus} = {sep:.1f} dB (minimum {S['separationMin']})")
        if bus == 'music': notes.append(f"{c['id']} music {sep:.1f} dB under speech (target {S['musicTarget']})")
# A5: effect onsets near speech
if 'fx' in lev:
    fx = lev['fx']; t = np.arange(len(fx)) * 0.05
    speech = np.zeros(len(fx))
    for c in meta['clips']:
        a, b = c['from'] // HOP, c['to'] // HOP; speech[a:b] = np.maximum(speech[a:b], lev[c['bus']][a:b])
    near = np.convolve(voiced_any.astype(float), np.ones(int(2 * S['effectGap'] / 0.05) + 1), 'same') > 0
    for k in range(4, len(fx)):
        if fx[k] > -60 and fx[k] - fx[k - 4:k].min() > 10 and near[k]:
            win = slice(max(0, k - 2), min(len(fx), k + 6)); sp = speech[win].max(); sep = sp - fx[win].max()
            if sep < S['separationMin']: fails.append(f"A5 effect onset at {t[k]:.2f} s within {S['effectGap']} s of speech: {sep:.1f} dB under speech")
# A5 (gap effects, S1): away from speech an effect still stays `gapUnder` dB under the narration's loudest short-term level
if 'fx' in lev and 'gapUnder' in S:
    st = lambda L: 10 * np.log10(np.convolve(10 ** (L / 10), np.ones(8) / 8, 'same') + 1e-14)   # 400 ms short-term
    fxs = st(lev['fx']); refs = []
    for c in meta['clips']:
        a, b = c['from'] // HOP, c['to'] // HOP; refs.append(((a + b) / 2, st(lev[c['bus']])[a:b].max(), c['id']))
    k = 0
    while k < len(fxs):
        if near[k] or fxs[k] < -60: k += 1; continue
        j = k
        while j < len(fxs) and not near[j]: j += 1
        m = k + int(np.argmax(fxs[k:j])); ref = min(refs, key=lambda r: abs(r[0] - m))
        under = ref[1] - fxs[m]
        notes.append(f"gap {k * 0.05:.2f}–{j * 0.05:.2f} s: loudest effect {under:.1f} dB under {ref[2]}")
        if under < S['gapUnder']: fails.append(f"A5 gap effect at {m * 0.05:.2f} s: {under:.1f} dB under {ref[2]}'s loudest (minimum {S['gapUnder']})")
        k = j
# A6: beds. The stem's floor (minimum over a sliding window) shows a continuous sound even with effects on top.
B = S['bed']; n = int(B['minSeconds'] / 0.05); win = max(1, int(B['window'] / 0.05))
for bus, L in lev.items():
    if bus not in B.get('buses', ['fx']): continue
    floor = np.array([L[max(0, k - win // 2):k + win // 2 + 1].min() for k in range(len(L))])
    on = floor > B['floor']; k = 0
    while k < len(on):
        if on[k]:
            j = k
            while j < len(on) and on[j]: j += 1
            if j - k >= n: fails.append(f"A6 continuous bed on {bus}: {k * 0.05:.1f}–{j * 0.05:.1f} s, floor around {np.median(floor[k:j]):.0f} dBFS")
            k = j
        else: k += 1
# A1: loudness of the final file
if len(sys.argv) > 2:
    out = subprocess.run(['ffmpeg', '-v', 'info', '-i', sys.argv[2], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', out)[-1]); P = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', out)[-1])
    notes.append(f'integrated {I:.1f} LUFS, true peak {P:.1f} dBTP')
    if abs(I - S['lufs']) > S['lufsTolerance']: fails.append(f"A1 integrated loudness {I:.1f} LUFS (target {S['lufs']} ± {S['lufsTolerance']})")
    if P > S['truePeakMax']: fails.append(f"A1 true peak {P:.1f} dBTP (maximum {S['truePeakMax']})")
for x in notes: print('note', x)
for x in fails: print('FAIL', x)
print('PASS' if not fails else f'FAIL ({len(fails)})'); sys.exit(1 if fails else 0)
