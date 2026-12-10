#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): place the Beats 031-035 voice on the review cut and write
the STAND-IN music bed (cut minus placed voice). Run from polish/scratch-b7/a. Writes afit_b7.json + the bed wav.
Search result (probe.py): the cut's lines at 193.8-196.0 and 212.8-238 are ChatGPT's clean dialogue stem
(offsets +1.567 s, then -15.233 s, then -14.733 s). The cut's lines at ~196.4-212.4 (B032 "The canoe and kayak..."
through B033 "Keep that picture for later.") match NO local package take (best ncc < 0.45 over 86 candidate wavs),
so they stay inside the bed - a STAND-IN until the clean take is found.
"""
import numpy as np, subprocess as sp, json
from numpy.fft import rfft, irfft
sr = 48000
def pcm(f, ch=2, ss=None, t=None):
    a=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+(['-t',str(t)] if t else [])+['-i',f,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-']
    return np.frombuffer(sp.check_output(a), np.float32).copy().reshape(-1, ch)
T0, T1 = 193.7333, 238.0
full = pcm('../../review-cut-2e35928.mp4')
cut = full[int(round(T0*sr)):int(round(T1*sr))]
N = len(cut); mono = cut.mean(1)
A = '/home/hatch/workspace/section-zero/polish/push/section-zero/muse-polish/system/scenes/assets/opening/'
STEM = A + 'workshop-mix-source/voicework/clean-dialogue.wav'
stem = pcm(STEM).mean(1)
items = [('stem-b031', stem, 195.35, 197.45, 193.70, 194.10),
         ('stem-b033', stem, 197.45, 201.40, 212.3, 213.4),
         ('stem-b034-035', stem, 202.90, 223.10, 217.40, 217.90)]
def ncc_search(v, lo, hi):
    a = int(round((lo - T0) * sr)); b = int(round((hi - T0) * sr))
    seg = mono[max(0, a):min(N, b + len(v))]
    if len(seg) < len(v): seg = np.concatenate([seg, np.zeros(len(v) - len(seg) + 1, np.float32)])
    n = 1 << int(np.ceil(np.log2(len(seg) + len(v))))
    cc = irfft(rfft(seg, n) * np.conj(rfft(v, n)), n)[:len(seg) - len(v) + 1]
    cs = np.concatenate([[0], np.cumsum(seg.astype(np.float64) ** 2)])
    e = np.sqrt(np.maximum(cs[len(v):len(v) + len(cc)] - cs[:len(cc)], 1e-6 * len(v)))
    r = cc / (e * np.linalg.norm(v)); i = int(np.argmax(r))
    return max(0, a) + i, float(r[i])
cols, offs = [], []
for name, src, s0, s1, lo, hi in items:
    v = src[int(round(s0*sr)):int(round(s1*sr))]
    i, r = ncc_search(v, lo, hi)
    x = np.zeros(N, np.float32); n = min(len(v), N - i); x[i:i+n] = v[:n]
    cols.append(x); offs.append((T0 + i / sr, r, len(v) / sr, s0))
M = np.stack(cols, 1); res = np.zeros_like(cut); G = []
for ch in range(2):
    g = np.linalg.lstsq(M, cut[:, ch], rcond=None)[0]; G.append(g); res[:, ch] = cut[:, ch] - M @ g
out = []
for (nm, *_), (o, r, L, s0), ga, gb in zip(items, offs, *G):
    print(f'{nm:16s} crop@src {s0:.4f} placed at cut {o:.5f} (offset {s0-o:+.5f}) ncc {r:.4f} len {L:.2f} gain {ga:.4f} {gb:.4f}')
    out.append({'name': nm, 'src_start': s0, 'cut_time': o, 'ncc': r, 'len': L, 'gain': [float(ga), float(gb)]})
print('res rms', np.sqrt((res ** 2).mean()), 'cut rms', np.sqrt((cut ** 2).mean()))
json.dump({'window': [T0, T1], 'items': out}, open('afit_b7.json', 'w'), indent=1)
BED = A + 'muse-derived/score-bed-b031-035.wav'
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-c:a','pcm_s16le',BED], input=np.clip(res,-1,1).astype(np.float32).tobytes(), check=True)
print('bed written', BED, len(res)/sr)
