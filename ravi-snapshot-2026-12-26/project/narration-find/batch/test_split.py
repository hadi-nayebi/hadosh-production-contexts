#!/usr/bin/env python3
"""Free local test of split.py on existing Hadi-clone takes (no fal spend).
Test R (real): 16 raw multi-sentence fal takes from Dec 2026 (fal-urls/), split
  per sentence. Checks: every cut found, cut lands in silence, ASR word-for-word,
  sentence gap length, whisper word-edge error vs energy edges.
Test S (synthetic, known truth): approved Unit 3-6 beat WAVs (unit1-final/work/snd)
  concatenated in play order in groups of <=30 s, each file kept whole (its own
  head/tail room tone). True boundary = file join. Check cut falls inside the
  silent stretch around the join and the beat gets back its own words.
"""
import json, os, re, sys, glob, faulthandler

import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import split as S

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
NF = ROOT + '/narration-find'
OUT = NF + '/batch/test'
os.makedirs(OUT, exist_ok=True)

def sentences(t):
    return [s.strip() for s in re.split(r'(?<=[.?!])\s+', t.strip()) if s.strip()]

def rms_db(a, sr, t0, t1):
    seg = a[int(t0*sr):int(t1*sr)]
    return 20*np.log10(np.sqrt(np.mean(seg**2))+1e-12) if len(seg) else -120

def energy_edges(a, sr, cut, thr_rel=-35):
    """speech end before cut / onset after cut by 10 ms RMS vs peak-relative threshold"""
    hop = int(0.01*sr); peak = 20*np.log10(np.max(np.abs(a))+1e-12)
    thr = peak + thr_rel
    i = int(cut*sr)
    def db(k): seg=a[k:k+hop]; return 20*np.log10(np.sqrt(np.mean(seg**2))+1e-12)
    k = i
    while k+hop < len(a) and db(k) < thr: k += hop
    on = k/sr
    k = i
    while k-hop > 0 and db(k-hop) < thr: k -= hop
    off = k/sr
    return off, on

res = dict(real=[], synth=[])
# ---------- Test R
multi = json.load(open(NF + '/batch/raw-multisentence.json'))[:int(os.environ.get('NR', 6))]
for f, text in multi:
    sents = sentences(text)
    req = dict(request='R-' + f[:8], beats=[dict(beat='s%d' % i, text=s) for i, s in enumerate(sents)])
    take = NF + '/fal-urls/' + f
    r = S.split(req, take, OUT + '/R-' + f[:8], threads=1)
    a, sr = S.load(take)
    for c in r['cuts']:
        if c.get('t') is None: res['real'].append(dict(take=f[:8], status=c['status'])); continue
        off, on = energy_edges(a, sr, c['t'])
        res['real'].append(dict(take=f[:8], status=c['status'], gap_asr=c['gap'],
                                silence=round(on-off, 3), cut_in_silence=off <= c['t'] <= on,
                                cut_db=round(rms_db(a, sr, c['t']-0.01, c['t']+0.01), 1)))
    for b in r['beats']:
        res['real'].append(dict(take=f[:8], beat=b['beat'], asr=b['status'], diff=b.get('diff')))
    print('R', f[:8], r['ok'], flush=True)
    json.dump(res, open(OUT + '/results.json', 'w'), indent=1, default=float)

# ---------- Test S
tr = open(ROOT + '/work/cut16/Guide/Transcript.md').read()
txt = {}
for m in re.finditer(r'\*\*[\d:.]+ · (B[\d.]+)\*\*\s*\n(.+)', tr):
    txt.setdefault(m.group(1), []).append(m.group(2).strip())
for u in os.environ.get('UNITS', '04').split(','):
    strips = json.load(open(f'{ROOT}/unit1-final/work/snd/{u}/strips.json'))
    order = [s for s in strips] if isinstance(strips, list) else list(strips)
    files = sorted(glob.glob(f'{ROOT}/unit1-final/work/snd/{u}/B*.wav'),
                   key=lambda p: [float(x) for x in re.findall(r'B([\d.]+)\.wav', p)[0].split('.')])
    beats = []
    for p in files:
        b = os.path.basename(p)[:-4]
        if b not in txt or len(txt[b]) != 1: continue   # skip beats split across units
        beats.append((b, txt[b][0], p))
    group = []; dur = 0
    groups = []
    for b in beats:
        a, sr = S.load(b[2]); d = len(a)/sr
        if group and dur + d > 30: groups.append(group); group = []; dur = 0
        group.append((b, a, sr)); dur += d
    if group: groups.append(group)
    for gi, g in enumerate(groups[:int(os.environ.get('NG', 2))]):
        if len(g) < 2: continue
        sr = g[0][2]
        cat = np.concatenate([x[1] for x in g]); joins = np.cumsum([len(x[1]) for x in g])[:-1]/sr
        take = f'{OUT}/S-u{u}-g{gi}.wav'; S.save(take, cat, sr)
        req = dict(request=f'S-u{u}-g{gi}', beats=[dict(beat=x[0][0], text=x[0][1]) for x in g])
        r = S.split(req, take, f'{OUT}/S-u{u}-g{gi}', threads=1)
        for c, j in zip(r['cuts'], joins):
            if c.get('t') is None: res['synth'].append(dict(g=req['request'], status=c['status'])); continue
            off, on = energy_edges(cat, sr, j)
            res['synth'].append(dict(g=req['request'], after=c['after'], status=c['status'], cut=c['t'],
                                     join=round(j, 3), err_vs_join=round(c['t']-j, 3),
                                     silence=(round(off, 3), round(on, 3)), cut_in_silence=off <= c['t'] <= on))
        for b in r['beats']:
            res['synth'].append(dict(g=req['request'], beat=b['beat'], asr=b['status'], diff=b.get('diff')))
        print('S', req['request'], r['ok'], flush=True)
        json.dump(res, open(OUT + '/results.json', 'w'), indent=1, default=float)
json.dump(res, open(OUT + '/results.json', 'w'), indent=1, default=float)
