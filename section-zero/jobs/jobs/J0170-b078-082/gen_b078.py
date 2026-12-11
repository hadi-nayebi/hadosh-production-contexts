#!/usr/bin/env python3
"""J0170 / P077: build B078-B082 (concept space -> every concept -> a ball -> branches) into fragment b078-082.json.
Data only: writes JSON (fragment nodes, space s078, styles, cues, assets). Player stays generic.
Visual story (rough pass, PLN-P062 §2 + final_script.json):
  B078  four property rays draw from one origin on their words: size, age, location, speed (speed straight up, like B036).
  B079  'concept space' caption; rays dim; a house view = three axes (floor area / age / material cost) + hut, cottage,
        mansion; on 'room for many more' faint spokes start appearing all around (sphereDots lift=1, reduce 0->40).
  B079a 'every concept': spokes multiply 40->980 while the camera pulls back; 'keep only where each arrow points':
        spokes shrink to their tips (lift 1->0) -> the tips cover a ball.
  B080  'a few examples from English': boat, house, sail, king chips at their tips; arrows draw on 'directions'.
  B081  camera turns cluster to cluster: wood/stone -> nature, houses/bricks -> things people make, size/speed -> qualities.
  B082  patrol/sport/transport -> things people do; labels clear; camera settles on B082a's opening pose
        (same ball: same families, seeds, spread, dot size as b082a-082d.json, so the hand-off is seamless).
Every key is on a voice cue v-B0xx (= the placed Ravi clip start, P068) + offset from the measured take (silence
boundaries; word onsets estimated within phrases), so a clone swap/retime is six numbers.
Seeded/illustrative positions (fabricated data, arc doc: directions honest, no claim of exact geometry)."""
import json, math, pathlib, sys
from PIL import Image

J = pathlib.Path(__file__).resolve().parent
WT = J / 'wt'
SC = WT / 'system/scenes'
FRAG = SC / 'section-zero/b078-082.json'
ROOT = SC / 'section-zero-b001-035.final.json'
ADIR_REL = 'assets/opening/muse/b078-082'
ADIR = SC / ADIR_REL
W, H = 1280, 720
SPACE = 's078'
FILM_LAG = 2.133333
# placed Ravi clips (fragment audio_runs, P068 beat clock) -- never moved
VC = {'B078': 514.317, 'B079': 521.033, 'B079a': 528.81, 'B080': 534.846, 'B081': 542.588, 'B082': 549.854}
TAKE = {'B078': 5.820, 'B079': 6.880, 'B079a': 5.140, 'B080': 6.845, 'B081': 6.370, 'B082': 5.501}
BEAT0, BEAT_END = 514.217, 557.455
A, B, C, D, E, F = (f'v-{b}' for b in VC)

def T(cue, off): return ['f' + cue[1:], round(off, 3)]     # node / prim tracks run on the FILM clock
def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, k): return [x * k for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)); return [x / l for x in a]
def rot(v, axis, deg):
    k = norm(axis); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return add(add(mul(v, c), mul(cross(k, v), s)), mul(k, dot(k, v) * (1 - c)))
def tangent_basis(n):
    n = norm(n); a = [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]
    e1 = norm(cross(a, n)); e2 = cross(n, e1); return e1, e2
def R3(v): return [round(x, 5) for x in v]
def lerp(a, b, u): return [a[i] + (b[i] - a[i]) * u for i in range(3)]

# same six branch directions + dot families as b082a-082d.json (P078/J0098), so the ball hands over unchanged
BR = {'people': norm([0.30, -0.82, 0.48]), 'make': norm([-0.66, -0.70, 0.12]), 'do': norm([0.82, -0.42, -0.30]),
      'nature': norm([-0.35, 0.55, 0.75]), 'qualities': norm([0.45, 0.65, -0.55]), 'time': norm([-0.55, 0.35, -0.75])}
DOT = {'people': '#7d6446', 'make': '#6e5a38', 'do': '#5d6448', 'nature': '#66704c', 'qualities': '#7a6a58', 'time': '#6a6258'}

def styles():
    return {
        # existing arrow look (SPACE3D §6 arrow-direction)
        'b078-arrow': {'strokes': [{'color': '#5f3e16', 'width': 6, 'cap': 'butt'}, {'color': '#a67e4c', 'width': 1.6, 'dy': -0.9}],
                       'head': {'shape': 'triangle', 'length': 16, 'width': 13, 'fill': '#7a542c', 'stroke': {'color': '#5f3e16', 'width': 1}},
                       'widthMode': 'depth', 'kMin': .55, 'kMax': 1.5},
        'b078-axis': {'strokes': [{'color': '#3f4a2a', 'width': 4.5, 'cap': 'butt'}, {'color': '#7d8a5c', 'width': 1.2, 'dy': -0.7}],
                      'head': {'shape': 'triangle', 'length': 14, 'width': 11, 'fill': '#4d5a33', 'stroke': {'color': '#3f4a2a', 'width': 1}},
                      'widthMode': 'depth', 'kMin': .55, 'kMax': 1.5},
        'b078-thin': {'strokes': [{'color': '#5f3e16', 'width': 2.6, 'cap': 'butt'}],
                      'head': {'shape': 'triangle', 'length': 10, 'width': 7.2, 'fill': '#604e2d', 'stroke': {'color': '#5f3e16', 'width': 1}},
                      'widthMode': 'depth', 'kMin': .55, 'kMax': 1.5},
        'b078-spoke': {'strokes': [{'color': '#604e2d', 'width': 1.1, 'cap': 'round'}]},
        'b078-leader': {'strokes': [{'color': '#585442', 'width': 1.5, 'dash': '6 4'}]},
    }

def env(t_in, t_out, peak=1.0, fin=0.35, fout=0.45, mid=None):
    """opacity envelope: 0 -> peak over fin, hold (optionally dim to mid=(t, v)), -> 0 over fout ending at t_out"""
    k = [[t_in, 0], [[t_in[0], t_in[1] + fin], peak, 'standard']]
    if mid:
        for (tm, v) in mid: k.append([tm, k[-1][1]]); k.append([[tm[0], tm[1] + 0.4], v, 'standard'])
    k.append([[t_out[0], t_out[1] - fout], k[-1][1]]); k.append([t_out, 0, 'standard'])
    return k

def build():
    pts, prims, labels, tags = {}, [], [], []   # labels: (id, point, asset, offset, h, op)
    pts['o'] = [0, 0, 0]
    # ---------------- B078: four property rays (draw on each word) ----------------
    rays = {'size': norm([0.97, -0.12, 0.12]), 'age': norm([-0.95, -0.18, 0.2]), 'location': norm([0.62, -0.55, -0.42]),
            'speed': norm([0.06, -0.08, 1.0])}
    ray_t = {'size': 0.20, 'age': 0.55, 'location': 2.50, 'speed': 3.45}
    ray_off = {'size': (70, -34), 'age': (-64, -34), 'location': (62, 30), 'speed': (66, -18)}
    ray_dim = [[T(B, 1.9), 1], [T(B, 2.6), 0, 'standard']]
    for nm, v in rays.items():
        pts[f'ray-{nm}'] = R3(mul(v, 1.0))
        t0 = ray_t[nm]
        prims.append({'id': f'ray-{nm}', 'kind': 'arrow', 'from': 'o', 'to': f'ray-{nm}', 'style': 'b078-arrow',
                      'tracks': {'draw': [[T(A, t0), 0], [T(A, t0 + 0.45), 1, 'decelerate']],
                                 'opacity': [[T(A, t0), 1]] + ray_dim}})
        tags.append((f'tag-{nm}', f'ray-{nm}', f'J0170-tag-{nm}', ray_off[nm], 72,
                     [[T(A, t0 + 0.3), 0], [T(A, t0 + 0.65), 1, 'standard'], [T(B, 0.1), 1], [T(B, 0.55), 0, 'standard']]))
    prims.append({'id': 'origin', 'kind': 'dots', 'names': ['o'], 'dotPx': 5, 'fill': '#3a2a18',
                  'tracks': {'opacity': [[T(A, -0.1), 0], [T(A, 0.2), 1, 'standard'], [T(C, 2.6), 1], [T(C, 3.4), 0, 'standard']]}})

    # ---------------- B079: house view (three chosen directions) ----------------
    hx, hy, hz = norm([1, -0.15, 0.0]), norm([-0.35, -1, 0.0]), [0, 0, 1]   # floor area (right), age (towards us-left), cost (up)
    axes = (('floor-area', hx, 2.30), ('age', hy, 2.62), ('material-cost', hz, 2.94))
    house_out = [[T(C, 0.3), None], [T(C, 0.9), 0, 'standard']]
    for nm, v, t0 in axes:
        pts[f'hax-{nm}'] = R3(mul(v, 0.95))
        op = [[T(B, t0), 0], [T(B, t0 + 0.25), 1, 'standard'], [T(B, 5.2), 1], [T(B, 5.7), 0.45, 'standard'], [T(C, 0.3), 0.45], [T(C, 0.9), 0, 'standard']]
        prims.append({'id': f'hax-{nm}', 'kind': 'arrow', 'from': 'o', 'to': f'hax-{nm}', 'style': 'b078-axis',
                      'tracks': {'draw': [[T(B, t0), 0], [T(B, t0 + 0.45), 1, 'decelerate']], 'opacity': op}})
    hoff = {'floor-area': (8, 40), 'age': (-80, 26), 'material-cost': (0, -40)}
    for nm, v, t0 in axes:
        tag_op = [[T(B, t0 + 0.3), 0], [T(B, t0 + 0.6), 1, 'standard'], [T(B, 5.2), 1], [T(B, 5.7), 0.5, 'standard'], [T(C, 0.2), 0.5], [T(C, 0.7), 0, 'standard']]
        tags.append((f'tag-h-{nm}', f'hax-{nm}', f'J0170-tag-{nm}', hoff[nm], 72, tag_op))
    # three houses placed by (floor area, age, cost) -- illustrative values
    houses = {'hut': (0.18, 0.75, 0.12), 'cottage': (0.45, 0.45, 0.35), 'mansion': (0.88, 0.25, 0.85)}
    hoffs = {'hut': (-74, -30), 'cottage': (-92, 18), 'mansion': (88, -20)}
    for i, (nm, (a, g, c)) in enumerate(houses.items()):
        pts[f'house-{nm}'] = R3(add(add(mul(hx, a), mul(hy, g)), mul(hz, c)))
        t0 = 3.30 + 0.18 * i
        op = [[T(B, t0), 0], [T(B, t0 + 0.3), 1, 'standard'], [T(B, 5.2), 1], [T(B, 5.7), 0.5, 'standard'], [T(C, 0.15), 0.5], [T(C, 0.65), 0, 'standard']]
        prims.append({'id': f'hdot-{nm}', 'kind': 'dots', 'names': [f'house-{nm}'], 'dotPx': 5, 'fill': '#3a2a18', 'tracks': {'opacity': op}})
        labels.append((f'lab-{nm}', f'house-{nm}', f'J0170-chip-{nm}', hoffs[nm], 70, op))
    # ---------------- B079 end -> B079a: spokes in every direction, then only their tips: the ball ----------------
    fams = [{'count': 120, 'seed': 100 + i, 'color': DOT[k], 'around': R3(v)} for i, (k, v) in enumerate(BR.items())]
    fams.append({'count': 260, 'seed': 99, 'color': '#8a7a62'})
    NDOTS = 980
    prims.insert(0, {'id': 'ball', 'kind': 'sphereDots', 'center': [0, 0, 0], 'radius': 1, 'families': fams, 'spread': 0.62,
                     'dotPx': 2.4, 'style': 'b078-spoke',
                     'tracks': {'opacity': [[T(B, 4.9), 0], [T(B, 5.3), 0.6, 'standard'], [T(C, 2.9), 0.6], [T(C, 4.3), 0.85, 'standard'], [T(F, BEAT_END - VC['B082'] - 0.45), 0.85], [T(F, BEAT_END - VC['B082'] + 0.45), 0, 'standard']],
                                'reduce': [[T(B, 5.0), 0], [T(B, 6.4), 40, 'standard'], [T(C, 0.35), 40], [T(C, 2.2), NDOTS, 'standard']],
                                'lift': [[T(C, 2.9), 1], [T(C, 4.3), 0, 'standard']]}})
    # ---------------- B080: a few examples from English ----------------
    ex = {'boat': ('make', 0.18, 0.05, (-96, 34)), 'house': ('make', -0.16, 0.14, (-92, -40)),
          'sail': ('do', 0.0, 0.14, (96, -30)), 'king': ('people', 0.05, 0.12, (90, -36))}
    for i, (nm, (br, u, w, off)) in enumerate(ex.items()):
        e1, e2 = tangent_basis(BR[br]); p = norm(add(BR[br], add(mul(e1, u), mul(e2, w))))
        pts[f'ex-{nm}'] = R3(p)
        t0 = 0.75 + 0.2 * i
        op = [[T(D, t0), 0], [T(D, t0 + 0.3), 1, 'standard'], [T(D, 6.2), 1], [T(D, 6.8), 0, 'standard']]
        labels.append((f'lab-ex-{nm}', f'ex-{nm}', f'J0170-chip-{nm}', off, 70, op))
        prims.append({'id': f'exarr-{nm}', 'kind': 'arrow', 'from': 'o', 'to': f'ex-{nm}', 'style': 'b078-thin',
                      'tracks': {'draw': [[T(D, 3.4 + 0.12 * i), 0], [T(D, 3.4 + 0.12 * i + 0.45), 1, 'decelerate']],
                                 'opacity': [[T(D, 3.4), 1], [T(D, 6.2), 1], [T(D, 6.8), 0, 'standard']]}})
    # ---------------- B081/B082: words land in their clusters, captions name the branch ----------------
    clus = [  # (cue, branch, tag, tag_t, words: (word, u, w, offset, t))
        (E, 'nature', 'nature', 1.25, [('wood', -0.17, 0.0, (-88, 6), 0.15), ('stone', 0.16, -0.06, (90, 10), 0.62)]),
        (E, 'make', 'things people make', 2.25, [('houses', -0.15, 0.05, (-104, 0), 2.40), ('bricks', 0.17, -0.14, (96, 6), 3.00)]),
        (E, 'qualities', 'qualities', 4.6, [('size', -0.15, 0.05, (-84, 0), 3.85), ('speed', 0.16, -0.05, (92, 4), 4.25)]),
        (F, 'do', 'things people do', 4.2, [('patrol', -0.18, 0.12, (-96, -14), 0.3), ('sport', 0.17, 0.10, (90, -18), 0.80),
                                            ('transport', 0.0, -0.17, (0, 54), 1.40)]),
    ]
    outs = [T(E, 2.6), T(E, 3.95), T(F, -0.25), T(F, 6.5)]   # each cluster dims when the camera moves on, then clears
    for ci, (cue, br, tagname, tag_t, words) in enumerate(clus):
        e1, e2 = tangent_basis(BR[br])
        for (wd, u, w, off, t0) in words:
            p = norm(add(BR[br], add(mul(e1, 1.6 * u), mul(e2, 1.6 * w)))); pid = f'w-{wd}-{br}'; pts[pid] = R3(p)
            op = [[T(cue, t0), 0], [T(cue, t0 + 0.3), 1, 'standard'], [outs[ci], 1], [[outs[ci][0], outs[ci][1] + 0.6], 0, 'standard']]
            labels.append((f'lab-{wd}-{br}', pid, f'J0170-chip-{wd}', off, 70, op))
            prims.append({'id': f'warr-{wd}-{br}', 'kind': 'arrow', 'from': 'o', 'to': pid, 'style': 'b078-thin',
                          'tracks': {'draw': [[T(cue, t0 - 0.05), 0], [T(cue, t0 + 0.4), 1, 'decelerate']], 'opacity': op}})
        pts[f'tag-{br}'] = R3(mul(BR[br], 1.25))
        top = [[T(cue, tag_t), 0], [T(cue, tag_t + 0.4), 1, 'standard'], [outs[ci], 1], [[outs[ci][0], outs[ci][1] + 0.6], 0, 'standard']]
        tags.append((f'tag-c-{br}', f'tag-{br}', f'J0170-tag-{tagname.replace(" ", "-")}', (0, -1), 72, top))

    # ---------------- camera: one continuous move (non-uniform Catmull-Rom through poses, sampled 8 Hz) ----------------
    def at(dirv, dist, tgt=(0, 0, 0)): return [mul(norm(dirv), dist), list(tgt)]
    V = [0, -1, 0.3]
    def cview(br, k=1.4): return norm(add(BR[br], mul(norm(V), k)))
    # B082a opening pose (b082a-082d.json gen: e_start / t_start)
    wide_eye = [0.15, -3.55, 0.55]
    e_b082a = mul(norm(add(norm(rot(wide_eye, [0, 0, 1], -10)), mul(BR['people'], 0.25))), 3.7)
    keys = [
        (BEAT0 - 0.2, *at([0.10, -1, 0.22], 3.6, (0, 0, 0.05))),
        (VC['B078'] + 3.0, *at([0.20, -1, 0.26], 3.5, (0, 0, 0.05))),
        (VC['B079'] + 0.5, *at([0.32, -1, 0.30], 3.1, (0.08, 0, 0.12))),
        (VC['B079'] + 3.6, *at([0.42, -1, 0.42], 3.2, (0.25, -0.2, 0.32))),
        (VC['B079'] + 6.4, *at([0.42, -1, 0.42], 3.3, (0.1, 0, 0.1))),
        (VC['B079a'] + 2.2, *at([0.52, -1, 0.55], 3.85)),
        (VC['B079a'] + 5.0, *at([0.30, -1, 0.62], 3.75)),
        (VC['B080'] + 2.2, *at([0.10, -1, 0.55], 3.6)),
        (VC['B080'] + 5.6, *at([-0.12, -1, 0.75], 3.55)),
        (VC['B081'] + 0.9, mul(cview('nature'), 3.5), mul(BR['nature'], 0.6)),
        (VC['B081'] + 2.8, mul(cview('make'), 3.5), mul(BR['make'], 0.6)),
        (VC['B081'] + 4.6, mul(cview('qualities'), 3.5), mul(BR['qualities'], 0.6)),
        (VC['B082'] + 0.9, mul(cview('do'), 3.5), mul(BR['do'], 0.6)),
        (VC['B082'] + 4.6, mul(norm(add(cview('do'), norm(e_b082a))), 3.5), mul(BR['do'], 0.45)),
        (BEAT_END + 0.1, e_b082a, [0.0, 0.0, 0.0]),
        (BEAT_END + 0.9, rot(e_b082a, [0, 0, 1], 1.5), [0.0, 0.0, 0.0]),
    ]
    def cr(i, comp):
        if i == 0 or i == len(keys) - 1:
            j0, j1 = (0, 1) if i == 0 else (i - 1, i)
            return mul(sub(keys[j1][comp], keys[j0][comp]), 0.35 / (keys[j1][0] - keys[j0][0]))
        return mul(sub(keys[i + 1][comp], keys[i - 1][comp]), 1 / (keys[i + 1][0] - keys[i - 1][0]))
    eye_k, tgt_k = [], []
    t0s, t1s = keys[0][0], keys[-1][0]; n = int((t1s - t0s) * 8) + 1
    for s in range(n + 1):
        tt = t0s + (t1s - t0s) * s / n
        i = max(k for k in range(len(keys) - 1) if keys[k][0] <= tt + 1e-9) if tt < t1s else len(keys) - 2
        ta, tb = keys[i][0], keys[i + 1][0]; h = tb - ta; u = (tt - ta) / h
        h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
        vals = []
        for comp in (1, 2):
            p0, p1 = keys[i][comp], keys[i + 1][comp]; m0, m1 = cr(i, comp), cr(i + 1, comp)
            vals.append([h00 * p0[d] + h10 * h * m0[d] + h01 * p1[d] + h11 * h * m1[d] for d in range(3)])
        e, tg = vals
        if math.sqrt(dot(e, e)) < 2.2: e = mul(norm(e), 2.2)
        eye_k.append([round(tt, 4), R3(e), 'linear']); tgt_k.append([round(tt, 4), R3(tg), 'linear'])
    camera = {'mode': 'lookat', 'fovY': 40, 'tracks': {'eye': eye_k, 'target': tgt_k}}

    # ---------------- label layout (data step, JSON-first): each label sits outward from the ball's screen centre,
    # beside its tip; direction/distance chosen per label to stay in frame and clear of labels already placed,
    # checked over the label's whole visible window against this camera path ----------------
    def ksec(k): return VC['B' + k[0][3:]] + k[1] if isinstance(k, list) else k
    def samp(keys, G):
        ks = [(ksec(k[0]), k[1]) for k in keys]
        if G <= ks[0][0]: return ks[0][1]
        if G >= ks[-1][0]: return ks[-1][1]
        for (a, va), (b, vb) in zip(ks, ks[1:]):
            if a <= G <= b:
                u = (G - a) / (b - a) if b > a else 1
                return [va[i] + (vb[i] - va[i]) * u for i in range(3)] if isinstance(va, list) else va + (vb - va) * u
    fpx = (H / 2) / math.tan(math.radians(20))
    camc = {}
    def project(G, P):
        if G not in camc:
            e = samp(eye_k, G); tg = samp(tgt_k, G); v = norm(sub(tg, e)); r = norm(cross(v, [0, 0, 1])); camc[G] = (e, v, r, cross(r, v))
        e, v, r, u = camc[G]
        q = sub(P, e); dd = dot(q, v); return (W / 2 + fpx * dot(q, r) / dd, H / 2 - fpx * dot(q, u) / dd)
    placed = []   # (times, boxes per time)
    arrow_pts = {}   # time -> tips with an arrow from the origin
    def place(item, fixed=False):
        lid, pt, asset, off, h, op = item
        w0, h0 = Image.open(ADIR / f'{asset}.webp').size; w = w0 * h / h0
        times = [G / 4 for G in range(int(ksec(op[0][0]) * 4), int(ksec(op[-1][0]) * 4) + 1) if samp(op, G / 4) > 0.05]
        P = pts[pt]; cand = []
        for ang in (0, 25, -25, 50, -50, 80, -80, 115, -115, 150, -150, 180):
            for rad in ((12, 30, 55) if lid.startswith('lab-') else (12, 30, 55, 90, 130)):
                cand.append((ang, rad))
        best = None
        Gr = times[min(len(times) - 1, 2)]; xr, yr = project(Gr, P); orx, ory = project(Gr, [0, 0, 0])
        for ang, rad in ([(None, None)] if fixed else cand):
            if fixed: offx, offy = off
            else:
                dx, dy = xr - orx, yr - ory; l = math.hypot(dx, dy) or 1
                a0 = math.atan2(dy / l, dx / l) + math.radians(ang); ux, uy = math.cos(a0), math.sin(a0)
                ext = min(abs(ux) * w / 2 + abs(uy) * h / 2, math.hypot(w, h) / 2)
                offx, offy = ux * (ext + rad), uy * (ext + rad)
            boxes, cost = [], 0
            for G in times:
                x, y = project(G, P); cx, cy = x + offx, y + offy
                b = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2); boxes.append((G, b))
                cost += sum(max(0, m) for m in (14 - b[0], 14 - b[1], b[2] - W + 14, b[3] - H + 14)) * 12
                for P2 in arrow_pts.get(G, []) + [P]:   # keep clear of the arrows drawn to visible tips (and our own)
                    for s in range(1, 10):
                        qx, qy = project(G, mul(P2, s / 10))
                        if b[0] - 4 < qx < b[2] + 4 and b[1] - 4 < qy < b[3] + 4: cost += 8
                for pts_t, pb in placed:
                    if G in pb:
                        o = pb[G]; ix = min(b[2], o[2]) - max(b[0], o[0]); iy = min(b[3], o[3]) - max(b[1], o[1])
                        if ix > -6 and iy > -6: cost += (ix + 6) * (iy + 6) / 2
            cost += abs(ang or 0) / 40 + (rad or 0) / 40
            if best is None or cost < best[0]: best = (cost, ang, rad, boxes)
        placed.append((times, dict(best[3])))
        if lid.startswith(('lab-', 'tag-size', 'tag-age', 'tag-location', 'tag-speed', 'tag-h-')) and not lid.startswith('lab-hut') and not lid.startswith(('lab-cottage', 'lab-mansion')):
            for G in times: arrow_pts.setdefault(G, []).append(P)
        if fixed: return item
        # store the screen offset at the label's first fully visible time (the anchor offset is screen-constant)
        b = dict(best[3])[Gr]
        return (lid, pt, asset, (round((b[0] + b[2]) / 2 - xr), round((b[1] + b[3]) / 2 - yr)), h, op)
    allitems = sorted(labels + tags, key=lambda it: ksec(it[5][0][0]))
    cs_t = [G / 4 for G in range(int((VC['B079'] + 0.55) * 4), int((VC['B080'] + 0.8) * 4) + 1)]
    placed.append((cs_t, {G: (30, 22, 430, 114) for G in cs_t}))
    laid = {it[0]: place(it) for it in allitems}
    labels = [laid[it[0]] for it in labels]; tags = [laid[it[0]] for it in tags]

    # ---------------- nodes ----------------
    assets, lab_nodes, lprims = {}, [], []
    def add_img(k):
        if k not in assets:
            assets[k] = {'src': f'{ADIR_REL}/{k}.webp', 'why': 'J0170 typeset (typeset.py): chip plate = live B031 chip look; tags = ink, no plate'}
        return Image.open(ADIR / f'{k}.webp').size
    for lid, pt, asset, (ox, oy), h, op in labels:
        w0, h0 = add_img(asset); w = round(w0 * h / h0, 1); nid = f'b078-{lid}'
        lab_nodes.append({'id': nid, 'type': 'image', 'asset': asset, 'box': [0, 0, w, h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': [ox, oy]}, 'tracks': {'opacity': op},
                          'why': 'word chip on a dashed leader beside its tip (labels attach to tips)'})
        fx = 0.5 - 0.5 * math.copysign(1, ox) * (abs(ox) > abs(oy)); fy = 0.5 - 0.5 * math.copysign(1, oy) * (abs(oy) >= abs(ox))
        lprims.append({'id': f'{nid}-ld', 'kind': 'leader', 'from': pt, 'to': {'node': nid, 'attach': [fx, fy]}, 'style': 'b078-leader',
                       'tracks': {'opacity': op}})
    for lid, pt, asset, off, h, op in tags:
        w0, h0 = add_img(asset)
        lab_nodes.append({'id': f'b078-{lid}', 'type': 'image', 'asset': asset, 'box': [0, 0, round(w0 * h / h0, 1), h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': list(off)}, 'tracks': {'opacity': op},
                          'why': 'ink caption (no plate) naming a direction or branch'})
    # 'concept space' caption, screen-fixed at the top (it names the whole view, not one point)
    w0, h0 = add_img('J0170-tag-concept-space'); hh = 76; ww = round(w0 * hh / h0, 1)
    lab_nodes.append({'id': 'b078-tag-concept-space', 'type': 'image', 'asset': 'J0170-tag-concept-space',
                      'box': [40, 30, ww, hh],
                      'tracks': {'opacity': [[T(B, 0.55), 0], [T(B, 0.95), 1, 'standard'], [T(D, 0.2), 1], [T(D, 0.8), 0, 'standard']]},
                      'why': 'B079 "This is our concept space": names the whole view; stays until the ball is complete'})
    t_in, t_out = BEAT0, round(BEAT_END + 0.9, 3)
    film = {'id': 'b078-film', 'type': 'group', 'time': ['b078-in', 'b078-out'],
            'why': 'B078-B082: property rays -> house view -> spokes everywhere -> tips = ball -> words land in branches; one space3d layer + anchored chips; rough pass (P077)',
            'children': [{'id': 'b078-bg', 'type': 'path', 'box': [0, 0, W, H],
                          'path': {'d': f'M0 0H{W}V{H}H0Z', 'fill': {'color': '#bcaf9b'}, 'strokes': []},
                          'tracks': {'opacity': [[T(A, -0.1), 0], [T(A, 0.4), 1, 'standard']]},
                          'why': 'the concept-space stage (beige, as b082a-d): dissolves in over the previous picture'},
                         {'id': 'b078-world', 'type': 'space3d', 'space': SPACE, 'box': [0, 0, W, H], 'prims': prims + lprims,
                          'why': 'rays, house axes, ball (spokes -> tips), example arrows, leaders'}] + lab_nodes}
    cues = {'b078-in': round(t_in - FILM_LAG, 4), 'b078-out': round(t_out - FILM_LAG, 4)}
    for b in VC: cues[f'v-{b}'] = VC[b]; cues[f'f-{b}'] = [f'v-{b}', -FILM_LAG]
    return film, {SPACE: {'camera': camera, 'points': pts}}, styles(), assets, cues

VIS = {'B078': 'Beige concept stage dissolves in; four property arrows draw from one origin on their words: size (right), age (left), location (down), speed (straight up, as in B036), each with an ink caption.',
       'B079': '"concept space" caption at the top; the four arrows dim; three green house-view axes draw (floor area, age, material cost) and hut / cottage / mansion appear by their values; on "room for many more" faint spokes start appearing all around.',
       'B079a': 'Spokes multiply (40 -> 980) while the camera pulls back; on "where each arrow points" the spokes shrink to their tips: the tips cover a ball.',
       'B080': 'Four example words at their tips (boat, house, sail, king), arrows from the origin draw on "directions"; camera keeps orbiting.',
       'B081': 'Camera turns cluster to cluster: wood, stone -> "nature"; houses, bricks -> "things people make"; size, speed -> "qualities".',
       'B082': 'patrol, sport, transport land in one cluster -> "things people do"; labels clear and the camera settles on B082a\'s opening view of the same ball.'}
OST = {'B078': ['size', 'age', 'location', 'speed'], 'B079': ['concept space', 'floor area', 'age', 'material cost', 'hut', 'cottage', 'mansion'],
       'B079a': ['concept space'], 'B080': ['boat', 'house', 'sail', 'king'],
       'B081': ['wood', 'stone', 'nature', 'houses', 'bricks', 'things people make', 'size', 'speed', 'qualities'],
       'B082': ['patrol', 'sport', 'transport', 'things people do']}

def main():
    film, spaces, st, assets, cues = build()
    frag = json.loads(FRAG.read_text())
    for bt in frag['beats']:
        b = bt['id']
        bt['written']['on_screen_text'] = OST[b]; bt['written']['on_screen_text_note'] = 'chips/tags (images) anchored to space points (J0170)'
        bt['visual']['notes'] = VIS[b] + ' Rough pass (P077/J0170).'
        bt['visual']['layers'] = [{'layer': 'b078-film', 'why': VIS[b]}]
        bt['purpose'] = bt['purpose'].replace(' \u2014 draft: needs Hadi (purpose = Doc beat title; see Doc "What works" for intent)', '')
    frag['nodes'] = {'in-film-b078': [film]}
    frag['spaces'] = spaces; frag['styles'] = st
    frag['assets'].update(assets)
    frag['cues'] = cues
    frag['stretch']['build'] = 'J0170 (P077) rough pass: gen plans/jobs/J0170-b078-082/gen_b078.py, typeset.py'
    FRAG.write_text(json.dumps(frag, indent=1, ensure_ascii=False) + '\n')
    root = json.loads(ROOT.read_text())
    ch = root['root']['children']; inc = {'$include': 'section-zero/b078-082.json#/nodes/in-film-b078'}
    if inc not in ch: ch.append(inc)
    for key in ('spaces', 'styles'):
        sec = root.setdefault(key, {}); lst = sec.setdefault('$include', [])
        if isinstance(lst, str): lst = sec['$include'] = [lst]
        ref = f'section-zero/b078-082.json#/{key}'
        if ref not in lst: lst.append(ref)
    ROOT.write_text(json.dumps(root, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({'cues': cues, 'prims': len(film['children'][1]['prims']), 'labels': len(film['children']) - 2}))

if __name__ == '__main__':
    main()
