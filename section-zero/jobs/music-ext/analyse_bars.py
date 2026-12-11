#!/usr/bin/env python3
"""MUSIC-EXT planning analysis (read-only). Uses the grid from measure_music_grid.py (grid.json).
Per bar: onset-peak offset at the downbeat (ms), RMS dBFS, low-band dB; bar self-similarity (chroma+spectral);
loop candidates: phrase-aligned [a,b] whose jump b -> a is seamless (sim(bar a, bar b+1) and sim(bar a-1, bar b)).
Run only through tools/render_slot.sh.  python3 analyse_bars.py SCORE grid.json OUT.json
"""
import sys, json, subprocess
import numpy as np
from scipy.signal import stft
score, gridf, outf = sys.argv[1:4]
g = json.load(open(gridf)); bar, d0, beat = g['bar_s'], g['downbeat_s'], g['beat_s']
SR = 24000
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', score, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'])
x = np.frombuffer(raw, np.float32); dur = len(x) / SR
hop = 48; f, t, Z = stft(x, SR, nperseg=512, noverlap=512 - hop)
A = np.abs(Z).astype(np.float32); M = np.log1p(1000 * A)
flux = np.maximum(0, np.diff(M, axis=1)).sum(0); tt = t[1:]
flux = np.maximum(flux - np.convolve(flux, np.ones(64) / 64, 'same'), 0)
nb = int((dur - d0) // bar) + 1
rows = []
# chroma-ish features per bar: 12 pitch classes from 60-2000 Hz + 24 log bands
fr = f; mask = (fr > 60) & (fr < 2000)
pc = (np.round(12 * np.log2(fr[mask] / 440.0)) % 12).astype(int)
bands = np.geomspace(40, 11000, 25)
feats = []
for k in range(nb):
    a0 = d0 + k * bar; a1 = min(a0 + bar, dur)
    w = (t >= a0) & (t < a1)
    if w.sum() < 10: break
    seg = A[:, w]
    ch = np.array([seg[mask][pc == i].sum() for i in range(12)]); ch /= ch.sum() + 1e-9
    sp = np.array([np.log1p(seg[(fr >= bands[i]) & (fr < bands[i + 1])].mean()) for i in range(24)])
    sp = np.nan_to_num(sp)
    feats.append(np.concatenate([ch * 3, sp / (np.linalg.norm(sp) + 1e-9)]))
    s0 = int(a0 * SR); s1 = int(a1 * SR); rms = 20 * np.log10(np.sqrt(np.mean(x[s0:s1] ** 2)) + 1e-9)
    ww = (tt > a0 - 0.06) & (tt < a0 + 0.06)
    off = float((tt[ww][np.argmax(flux[ww])] - a0) * 1000) if ww.sum() else None
    pk = float(flux[ww].max() / (np.median(flux[(tt > a0) & (tt < a1)]) + 1e-9)) if ww.sum() else None
    rows.append({'bar': k + 1, 'downbeat_s': round(a0, 3), 'onset_off_ms': round(off, 1), 'onset_peak_ratio': round(pk, 1), 'rms_db': round(rms, 1)})
F = np.array(feats); F -= F.mean(0); F /= np.linalg.norm(F, axis=1, keepdims=True) + 1e-9; S = F @ F.T
n = len(F)
def seam(a, b):  # jump from end of bar b back/forward to start of bar a (1-based)
    s = []
    if b < n: s.append(S[a - 1, b])          # bar a ~ bar b+1 (what would have followed)
    if a >= 2: s.append(S[a - 2, b - 1])     # bar a-1 ~ bar b (what preceded a)
    return float(np.mean(s))
loops = []
for a in range(1, n + 1, 4):
    for L in (4, 8, 12, 16):
        b = a + L - 1
        if b <= n: loops.append({'bars': [a, b], 'len_bars': L, 'seam': round(seam(a, b), 3)})
loops.sort(key=lambda r: -r['seam'])
json.dump({'grid': g, 'duration_s': round(dur, 3), 'bars': rows, 'loops_top': loops[:25],
           'seam_57_60': round(seam(57, 60), 3), 'S_rowmean_by_section': {
               'A1-8': float(S[:8, :8].mean()), 'B9-44': float(S[8:44, 8:44].mean()), 'C45-64': float(S[44:64, 44:64].mean()),
               'D65-68': float(S[64:68, 64:68].mean()), 'E69-': float(S[68:, 68:].mean())},
           'S_between': {'C~D': float(S[44:64, 64:68].mean()), 'B~C': float(S[8:44, 44:64].mean()), 'D~E': float(S[64:68, 68:].mean()),
                         'B~E': float(S[8:44, 68:].mean()), 'C~E': float(S[44:64, 68:].mean())}},
          open(outf, 'w'), indent=1)
allseams = {f'{a}-{b}': round(seam(a, b), 3) for a in range(1, n + 1) for b in range(a + 3, min(n, a + 20)) if (b - a + 1) % 4 == 0}
json.dump(allseams, open(outf.replace('.json', '_seams.json'), 'w'))
np.save(outf.replace('.json', '_S.npy'), S)
print('ok', n, 'bars')
