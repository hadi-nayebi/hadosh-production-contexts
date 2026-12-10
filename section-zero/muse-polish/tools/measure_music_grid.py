#!/usr/bin/env python3
"""Measure a music file's bar grid (tempo, first downbeat, phrase length) for a scene's top-level "music.grid".

  python3 tools/measure_music_grid.py MUSIC_FILE [--clicks OUT.wav] [--bpm-range 50 200]

Generic, numpy/scipy only. Method (standard MIR beat tracking):
  1. onset envelope = half-wave-rectified spectral flux of the log-magnitude STFT (1024 / hop 96 @ 48 kHz);
  2. tempo = highest autocorrelation peak of the envelope in the BPM range, refined by a phase-coherent comb
     (the BPM whose complex sum over the beat grid is largest);
  3. beat phase from the comb; downbeat = the beat position (of 4) where the LOW band (30-200 Hz, kick/bass)
     onsets are strongest; then refined to the median onset peak at every bar line (reports offset, IQR, drift);
  4. phrase length = bar lag (1, 2, 4, 8, 16) with the highest bar-feature self-similarity; section changes =
     checkerboard novelty on the bar self-similarity matrix.
--clicks writes the ear-proxy check: the music with a click on every downbeat (and a softer tick on each beat).
   tempo and downbeat are then fitted by least squares to the onset peaks at all bar lines (outliers > 40 ms dropped).
Prints a JSON object ready for music.grid.
"""
import argparse, json, subprocess, wave
import numpy as np
from scipy.signal import stft

ap = argparse.ArgumentParser(); ap.add_argument('music'); ap.add_argument('--clicks')
ap.add_argument('--bpm-range', nargs=2, type=float, default=[50, 200]); ap.add_argument('--beats-per-bar', type=int, default=4)
a = ap.parse_args()
SR = 48000
st = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', a.music, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'])
xs = np.frombuffer(st, np.float32).reshape(-1, 2); x = xs.mean(1)
xa = x[::2].astype(np.float32)  # analysis at 24 kHz (memory); timing resolution = hop 48 / 24 kHz = 2 ms
hop = 48; f, t, Z = stft(xa, SR // 2, nperseg=512, noverlap=512 - hop); Z = Z.astype(np.complex64)
M = np.log1p(1000 * np.abs(Z)); flux = np.maximum(0, np.diff(M, axis=1)); tt = t[1:]; fr = SR / 2 / hop
env = flux.sum(0); env = np.maximum(env - np.convolve(env, np.ones(64) / 64, 'same'), 0)
fL, tL, ZL = stft(xa, SR // 2, nperseg=2048, noverlap=2048 - 128)
lowf = np.maximum(0, np.diff(np.log1p(1000 * np.abs(ZL[(fL >= 30) & (fL < 200)])), axis=1)).sum(0)
low = np.interp(tt, tL[1:], lowf)
ac = np.correlate(env, env, 'full')[len(env) - 1:]
lags = np.arange(1, len(ac)) / fr; bpms = 60 / lags; m = (bpms > a.bpm_range[0]) & (bpms < a.bpm_range[1])
bpm0 = bpms[m][np.argmax(ac[1:][m])]
best = max(((abs((env * np.exp(2j * np.pi * tt * b / 60)).sum()), b) for b in np.arange(bpm0 - 0.5, bpm0 + 0.5, 0.005)))
bpm = float(best[1]); P = 60 / bpm; B = a.beats_per_bar; bar = B * P
phase = (np.angle((env * np.exp(2j * np.pi * tt / P)).sum()) / (2 * np.pi) * P) % P
pos = (((tt - phase) % bar) / P)
strength = [low[(pos >= k - 0.15) & (pos < k + 0.15)].mean() for k in range(B)]
d0 = phase + int(np.argmax(strength)) * P
n = int((tt[-1] - d0) // bar)
offs = []
for k in range(n):
    c = d0 + k * bar; w = (tt > c - 0.09) & (tt < c + 0.09)
    if w.sum(): offs.append(tt[w][np.argmax(env[w])] - c)
offs = np.array(offs)
# least-squares fit of the onset peaks at the bar lines: bar line k = d0 + k * bar (robust: drop |resid| > 40 ms, refit)
ks = np.arange(len(offs)); yv = d0 + ks * bar + offs
for _ in range(2):
    A = np.vstack([np.ones_like(ks), ks]).T.astype(float); c0, c1 = np.linalg.lstsq(A, yv, rcond=None)[0]
    r = yv - (c0 + c1 * ks); keep = np.abs(r) < 0.04; ks, yv = ks[keep], yv[keep]
d0, bar = float(c0), float(c1); P = bar / B; bpm = 60 / P
offs = r[keep]; d0 = d0 % bar
n = int((len(x) / SR - d0) // bar)
feats = []
F = np.log1p(np.abs(Z)).astype(np.float32); del M, flux
for k in range(n):
    w = (t >= d0 + k * bar) & (t < d0 + (k + 1) * bar); feats.append(F[:200, w].mean(1))
F2 = np.array(feats); F2 -= F2.mean(0); F2 /= np.linalg.norm(F2, axis=1, keepdims=True) + 1e-9; S = F2 @ F2.T
lagr = {L: round(float(np.mean([S[i, i + L] for i in range(n - L)])), 3) for L in (1, 2, 4, 8, 16)}
phrase = max((4, 8, 16), key=lambda L: lagr[L]) if lagr[4] > lagr[1] else 1
K = 4; nov = sorted(((S[i-K:i, i-K:i].mean() + S[i:i+K, i:i+K].mean() - 2 * S[i-K:i, i:i+K].mean(), i + 1) for i in range(K, n - K)), reverse=True)
sections = sorted({b for _, b in nov[:12] if (b - 1) % phrase == 0})
out = {'bpm': round(bpm, 3), 'beats_per_bar': B, 'beat_s': round(P, 6), 'bar_s': round(bar, 6), 'downbeat_s': round(d0, 3),
       'phrase_bars': phrase, 'sections_at_bars': sections,
       'check': {'bars_measured': len(offs), 'method': 'onset peaks at the bar lines, least-squares line fit', 'offset_iqr_ms': [round(float(v) * 1000, 1) for v in np.percentile(offs, [25, 75])],
                 'drift_ms_first_last10': round(float(np.median(offs[-10:]) - np.median(offs[:10])) * 1000, 1),
                 'bar_lag_similarity': lagr, 'low_band_strength_by_beat': [round(float(v), 3) for v in strength]}}
print(json.dumps(out, indent=1))
if a.clicks:
    y = xs.copy() * 0.7
    def click(at, amp, fq):
        i = int(at * SR); L = int(0.03 * SR)
        if i + L < len(y):
            k = np.arange(L) / SR; y[i:i + L] += (amp * np.sin(2 * np.pi * fq * k) * np.exp(-k / 0.006))[:, None]
    k = 0
    while d0 + k * P < len(x) / SR:
        click(d0 + k * P, 0.5 if k % B == 0 else 0.18, 2000 if k % B == 0 else 1200); k += 1
    y = np.clip(y, -1, 1)
    with wave.open(a.clicks, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes())
