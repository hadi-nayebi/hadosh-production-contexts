#!/usr/bin/env python3
"""Canonical density scan (row 6192 FIX-DENSITY-FRAME-PAUSE; from work/6168/density.py, row 6168).
Row 6168 FIX-DENSITY-RULE-PIN: density = speech on PLAYING take(s) / beat.
Speech = 10 ms RMS > -35 dBFS after clip gain, inner pauses >=0.15 s not speech
(same method as work/6118/speech.py). Cross-check at -40 dB.
Speech is counted in film time, inside the beat window only.
6192 fix: pauses are merged by whole 10 ms frame counts (gap_frames < 15), so a pause of
exactly 0.15 s (15 frames) is a pause, never speech (old float `< 0.15` merged it).
Tree: env SZ_TREE (default work/6118/pristine as in 6168). Usage: density.py [BEAT ...]"""
import json, sys, os, numpy as np
sys.path.insert(0, os.path.expanduser('~/workspace/section-zero/polish/work/REVIEW-6153'))
from scan import load
SC = os.path.join(os.path.expanduser(os.environ.get('SZ_TREE', '~/workspace/section-zero/polish/work/6118/pristine')), 'system/scenes')
PAUSE_FRAMES = 15  # 0.15 s at 10 ms frames; gaps >= this are pauses
root = json.load(open(f'{SC}/section-zero-b001-035.final.json'))
modes = root['voice_modes']['modes']
import glob as _glob
frags = sorted(os.path.basename(x)[:-5] for x in _glob.glob(f'{SC}/section-zero/b*.json'))  # all beat fragments, not a frozen b001-035 list (B036+ KeyError, 2026-12-12)
assets = dict(root['assets']) if isinstance(root['assets'], dict) else {}
beats, clips = {}, []
for fr in frags:
    f = json.load(open(f'{SC}/section-zero/{fr}.json'))
    if isinstance(f.get('assets'), dict): assets.update(f['assets'])
    for b in f['beats']: beats[b['id']] = (b['start'], b['end'], fr)
    for k, v in f['audio_runs'].items():
        for c in v:
            if 'voice' in c['id'] or 'take' in c['id'] or 'line' in str(c.get('asset')) or 'ravi' in str(c.get('asset')):
                clips.append((fr, c))

def pick(c, mode):
    vs = c.get('voices')
    if not vs:
        return dict(c, _key='clip')
    for key in modes[mode]['order']:
        v = vs.get(key)
        if v:
            d = dict(c); d.pop('voices', None)
            if isinstance(v, str): d['asset'] = v
            else: d.update(v)
            d['_key'] = key; return d
    return None

cache = {}
def segs(path, gain, src0, dur, thr):
    k = (path, gain, src0, dur, thr)
    if k in cache: return cache[k]
    x, sr = load(path); N = int(0.01 * sr)
    i0 = int(src0 * sr); x = x[i0:i0 + int(dur * sr)]
    n = len(x) // N; r = np.sqrt((x[:n * N].reshape(n, N) ** 2).mean(1))
    db = 20 * np.log10(r + 1e-12) + 20 * np.log10(gain); on = db > thr
    s = []; i = 0
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]: j += 1
            s.append([i, j]); i = j
        else: i += 1
    m = []
    for a in s:
        if m and a[0] - m[-1][1] < PAUSE_FRAMES: m[-1][1] = a[1]
        else: m.append(a)
    m = [[a * .01, b * .01] for a, b in m]
    cache[k] = m; return m

def resolve(src):
    for p in (f'{SC}/{src}', f'{SC}/assets/{src}'):
        if os.path.exists(p): return p
    raise FileNotFoundError(src)

want = sys.argv[1:] or sorted(b for b in beats if b <= 'B033')
out = {}
for bid in want:
    b0, b1, fr = beats[bid]; dur = b1 - b0; res = {}
    for mode in modes:
        for thr in (-35, -40):
            sp = 0.0; spill = 0.0; used = []
            for _, c in clips:
                d = pick(c, mode)
                if not d: continue
                t0, t1 = d['time']
                if t1 <= b0 - 0.5 or t0 >= b1 + 0.5: continue
                a = assets[d['asset']]; path = resolve(a['src'] if isinstance(a, dict) else a)
                for s, e in segs(path, d.get('gain', 1.0), d.get('sourceStart', 0.0), t1 - t0, thr):
                    fs, fe = t0 + s, t0 + e
                    ins = max(0, min(fe, b1) - max(fs, b0)); sp += ins
                    if ins > 0: spill += (fe - fs) - ins
                    if ins > 0 and (c['id'], d['_key'], d['asset']) not in used:
                        used.append((c['id'], d['_key'], d['asset']))
            res[(mode, thr)] = (sp, spill, used)
    out[bid] = (b0, b1, dur, res)
    w = max(modes, key=lambda m: res[(m, -35)][0])
    line = f"{bid} beat {b0:.3f}-{b1:.3f}={dur:.3f}"
    for m in modes:
        sp, spl, used = res[(m, -35)]
        line += f" | {m}: {sp:.3f}s={100*sp/dur:.1f}% (-40:{100*res[(m,-40)][0]/dur:.1f}%) spill {spl:.2f} takes {[u[0]+':'+u[1]+'='+u[2] for u in used]}"
    line += f" | WORST {w} {100*res[(w,-35)][0]/dur:.1f}%"
    print(line, flush=True)
