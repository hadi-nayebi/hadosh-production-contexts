#!/usr/bin/env python3
"""J0092 measurement only (not the player): numpy re-implementation of audio.js's music bus (musicSegments,
equal-power 64-point crossfades, duck envelope, fadeOut) and of plain clips (gain, equal-power fades, gainKeys),
to measure the music stem without a browser (memory is tight). The authoritative render stays capture2 --audio-only.

  python3 stem.py SCENE_ROOT --out OUT.wav [--old] [--from A --to B] [--rate 24000]
     --old : render the score CLIPS (workshop-score clips in root audio) instead of the music bus
"""
import argparse, json, math, pathlib, subprocess, sys
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('scene'); ap.add_argument('--out', required=True); ap.add_argument('--old', action='store_true')
ap.add_argument('--from', dest='t0', type=float, default=0); ap.add_argument('--to', dest='t1', type=float); ap.add_argument('--rate', type=int, default=24000)
ap.add_argument('--duration', type=float, help='override scene duration (music bus end)')
ap.add_argument('--noduck', action='store_true')
ap.add_argument('--voice-script', help='final_script.json: duck spans from its estimated speech windows instead of scene clips')
a = ap.parse_args()
sp = pathlib.Path(a.scene).resolve()
wt = sp.parent.parent.parent
sys.path.insert(0, str(wt / 'system/capture')); import scene_include
spec = scene_include.load(sp); R = a.rate
dur = a.duration or spec['duration']; t1 = a.t1 or dur; t0 = a.t0
src = sp.parent / spec['assets']['workshop-score']['src']
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(src), '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'])
X = np.frombuffer(raw, np.float32).reshape(-1, 2)
N = int(round((t1 - t0) * R)); Y = np.zeros((N, 2), np.float32)
qs = lambda x: np.sin(np.pi / 2 * np.clip(x, 0, 1))

def place(f0, ts, te, env):
    """copy file from time f0 (at scene ts) for scene [ts,te) * env(t) into Y"""
    s = max(ts, t0, ts - f0); e = min(te, t1)   # never before file time 0 (as audio.js)
    if e <= s: return
    i0 = int(round((s - t0) * R)); i1 = int(round((e - t0) * R)); n = i1 - i0
    j0 = int(round((f0 + s - ts) * R)); seg = X[j0:j0 + n]
    n = len(seg); t = t0 + (i0 + np.arange(n)) / R
    Y[i0:i0 + n] += seg * env(t)[:, None]

if a.old:
    for c in spec['audio']:
        if c.get('asset') != 'workshop-score': continue
        ta, tb = c['time']; g = c.get('gain', 1); fi = c.get('fadeIn', 0); fo = c.get('fadeOut', 0); K = c.get('gainKeys')
        def env(t, ta=ta, tb=tb, g=g, fi=fi, fo=fo, K=K):
            e = np.full_like(t, g)
            if fi: e *= qs((t - ta) / fi)
            if fo: e *= qs((tb - t) / fo)
            if K: e *= np.interp(t, [k[0] for k in K], [k[1] for k in K])
            return e
        place(c.get('sourceStart', 0), ta, tb, env)
else:
    m = spec['music']; g = m['grid']; E = m['edits']
    xf = [(e.get('xfade_beats', 1)) * g['beat_s'] for e in E]
    clips = [c for c in spec['audio'] if c.get('asset') != 'workshop-score']
    spans = sorted([tuple(c['time']) for c in clips])
    if a.voice_script:
        spans = []
        for b in json.loads(pathlib.Path(a.voice_script).read_text()):
            s0 = b['start'] + 0.35; spans.append((s0, s0 + b['speech']))
    d = None if a.noduck else m.get('duck'); merged = []
    for s0, s1 in spans:
        if merged and s0 - merged[-1][1] < (d or {}).get('hold_s', 0): merged[-1][1] = max(merged[-1][1], s1)
        else: merged.append([s0, s1])
    def duck(t):
        D = np.zeros_like(t)
        if not d: return D
        for s0, s1 in merged:
            a0 = s0 - d['preroll_s']; a1 = a0 + d['attack_s']; r1 = s1 + d['release_s']
            v = np.where(t < a0, 0, np.where(t < a1, d['depth_db'] * (t - a0) / d['attack_s'], np.where(t <= s1, d['depth_db'],
                np.where(t < r1, d['depth_db'] * (1 - (t - s1) / d['release_s']), 0))))
            D = np.minimum(D, v)
        return D
    def benv(t):
        e = m.get('gain', 1) * 10 ** (duck(t) / 20)
        fo = m.get('fadeOut')
        if fo: e = np.where(t >= fo['at'], e * qs((fo['at'] + fo['dur'] - t) / fo['dur']), e)
        return e
    for k, e in enumerate(E):
        A, B = e['bars']; fa = g['downbeat_s'] + (A - 1) * g['bar_s']; fb = g['downbeat_s'] + B * g['bar_s']
        pre = e.get('pre_s', xf[k] / 2 if k else 0); ts = e['at'] - pre; tj = e['at'] + (fb - fa)
        te = tj + xf[k + 1] / 2 if k + 1 < len(E) else dur
        fin = (e['at'] - xf[k] / 2, e['at'] + xf[k] / 2) if k else None
        fout = (tj - xf[k + 1] / 2, tj + xf[k + 1] / 2) if k + 1 < len(E) else None
        def env(t, fin=fin, fout=fout):
            v = benv(t)
            if fin: v = v * qs((t - fin[0]) / (fin[1] - fin[0]))
            if fout: v = v * qs((fout[1] - t) / (fout[1] - fout[0]))
            return v
        place(fa - pre, ts, te, env)
import wave
with wave.open(a.out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(R)
    w.writeframes((np.clip(Y, -1, 1) * 32767).astype('<i2').tobytes())
print(a.out, f'{t0:.2f}-{t1:.2f}', 'peak', float(np.abs(Y).max()))
