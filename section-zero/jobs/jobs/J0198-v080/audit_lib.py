#!/usr/bin/env python3
"""J0177 JSON audit for b086b-087 (J0115 pattern): redo the camera projection from the fragment, sample 15/s, check
labels in frame, label overlaps (visible >0.5), anchors behind camera, camera turn speed, screen captions vs projected
items, near-still spans (camera + opacity/draw/points activity), and continuity with P079's last camera pose."""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent.parent.parent / 'pipeline/jobs/J0177-p080/wt'
F = json.loads((WT / 'system/scenes/section-zero/b086b-087.json').read_text())
W, H, LAG = 1280, 720, 2.133333
cues = F['cues']
def cue(c):
    v = cues[c]
    if isinstance(v, list): return cue(v[0]) + v[1]
    return v
def tval(t):   # key time -> scene time (f- cues are film time = scene - LAG; convert back to scene)
    if isinstance(t, list):
        base = cue(t[0]) + t[1]
        return base + LAG if t[0].startswith('f-') or t[0].endswith('-in') or t[0].endswith('-out') else base
    return t
def ev(track, t, default=1.0):
    if track is None: return default
    if not isinstance(track, list): return track
    ks = [(tval(k[0]), k[1]) for k in track]
    if t <= ks[0][0]: return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t <= b:
            u = (t - a) / (b - a) if b > a else 1
            if isinstance(va, list): return [va[i] + (vb[i] - va[i]) * u for i in range(3)]
            return va + (vb - va) * u
    return ks[-1][1]
sp = F['spaces']['s086b']; pts = sp['points']; cam = sp['camera']['tracks']
def P(ref, t):
    if isinstance(ref, list) and len(ref) == 3 and all(isinstance(x, (int, float)) for x in ref): return ref
    v = pts[ref]
    if isinstance(v[0], list): return ev(v, t)
    return v
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)); return [x / l for x in a]
f = (H / 2) / math.tan(math.radians(20))
def proj(X, t):
    e, g = ev(cam['eye'], t), ev(cam['target'], t)
    view = norm(sub(g, e)); right = norm(cross(view, [0, 0, 1])); up = cross(right, view)
    v = sub(X, e); d = dot(v, view)
    return (W / 2 + f * dot(v, right) / d, H / 2 - f * dot(v, up) / d, d), view
