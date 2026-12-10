import numpy as np, subprocess as sp, json
from numpy.fft import rfft, irfft
sr = 48000
def pcm(f, ch=2, ss=None, t=None):
    a=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+(['-t',str(t)] if t else [])+['-i',f,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-']
    return np.frombuffer(sp.check_output(a), np.float32).copy().reshape(-1, ch)
T0, T1 = 157.9667, 193.7333
full = pcm('../review-cut-2e35928.mp4')
cut = full[int(round(T0*sr)):int(round(T1*sr))]
N = len(cut); mono = cut.mean(1)
A = '/home/hatch/workspace/section-zero/polish/push/section-zero/muse-polish/system/scenes/assets/opening/'
STEM = A + 'workshop-mix-source/voicework/clean-dialogue.wav'
T30 = A + 'cost-and-phrase-source/cont-takes/30.wav'
stem = pcm(STEM).mean(1); t30 = pcm(T30).mean(1)
# (name, source array, src crop start, src crop end, search window in cut time)
items = [('stem-b026-027', stem, 161.4667, 173.1, 157.5, 158.5),
         ('stem-b028', stem, 173.5, 180.4, 169.2, 170.0),
         ('stem-b029', stem, 180.9, 190.5, 176.0, 176.9),
         ('take-30', t30, 0.0, 6.32, 186.0, 186.8)]
def ncc_search(v, lo, hi):
    a = int(round((lo - T0) * sr)); b = int(round((hi - T0) * sr))
    seg = mono[max(0, a):min(N, b + len(v))]
    n = 1 << int(np.ceil(np.log2(len(seg) + len(v))))
    cc = irfft(rfft(seg, n) * np.conj(rfft(v, n)), n)[:len(seg) - len(v) + 1]
    cs = np.concatenate([[0], np.cumsum(seg.astype(np.float64) ** 2)])
    e = np.sqrt(cs[len(v):len(v) + len(cc)] - cs[:len(cc)]) + 1e-9
    r = cc / (e * np.linalg.norm(v)); i = int(np.argmax(r))
    return a + i, float(r[i])
cols, offs = [], []
for name, src, s0, s1, lo, hi in items:
    v = src[int(round(s0*sr)):int(round(s1*sr))]
    # search with voiced part only: positions relative to crop start
    i, r = ncc_search(v[:min(len(v), N)], lo, hi) if lo >= T0 else (None, None)
    if i is None:
        # crop starts before window: search full crop against padded cut
        pad = int(round((T0 - lo) * sr)) + 1
        vv = v[pad:]
        i2, r = ncc_search(vv, T0, hi + pad / sr)
        i = i2 - pad
    x = np.zeros(N, np.float32)
    a = max(0, i); vs = a - i; n = min(len(v) - vs, N - a); x[a:a+n] = v[vs:vs+n]
    cols.append(x); offs.append((T0 + i / sr, r, len(v) / sr, s0))
M = np.stack(cols, 1); res = np.zeros_like(cut); G = []
for ch in range(2):
    g = np.linalg.lstsq(M, cut[:, ch], rcond=None)[0]; G.append(g); res[:, ch] = cut[:, ch] - M @ g
out=[]
for (nm, *_), (o, r, L, s0), ga, gb in zip(items, offs, *G):
    print(f'{nm:16s} crop@src {s0:.4f} placed at cut {o:.5f} (offset {s0-o:+.5f}) ncc {r:.4f} len {L:.2f} gain {ga:.4f} {gb:.4f}')
    out.append({'name':nm,'src_start':s0,'cut_time':o,'ncc':r,'len':L,'gain':[float(ga),float(gb)]})
print('res rms', np.sqrt((res ** 2).mean()), 'cut rms', np.sqrt((cut ** 2).mean()))
json.dump({'window':[T0,T1],'items':out}, open('afit_b6.json','w'), indent=1)
BED = A + 'muse-derived/score-bed-b026-030.wav'
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-c:a','pcm_s16le',BED],input=np.clip(res,-1,1).astype(np.float32).tobytes(),check=True)
print('bed written', BED, len(res)/sr)
