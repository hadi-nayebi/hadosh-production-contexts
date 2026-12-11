#!/usr/bin/env python3
"""P035 (J0047) — nested-spaces proof v4: boat local space -> one slot-reel spin -> pull back along the
highway (on-ramps merge asymptotically into one thick road that runs to its vanishing point).
PROTOTYPE / REFERENCE, fabricated data (P029 data/boat_space.json, seed 29). Not a final asset.

Everything is drawn by the generic space3d layer (P032 player, snapshot in ./system/compiler) from JSON:
- members' tips are vector point tracks (spin 0 -> spin 1, one eased 1.2 s move);
- each member = arrow prim (tail Q -> tip, existing arrow look) + Hermite on-ramp + tan/atan lane, split into
  depth bands (widthMode depth, so closer = thicker) whose points are keyed with the tip;
- the merged road = polyline bands sampled with x = k*tan(pi*u/2) along the axis, opacity fading over the
  last part so it dissolves into its vanishing point (no hard cap);
- camera = lookat with dense linear keys from one C1 (non-uniform Catmull-Rom) path: one continuous move;
- labels = existing chip plaques anchored to the tips (fixed px size, cap >= 34 px @720p equivalent),
  offsets chosen by a small solver so no chip covers an arrow.

usage: python3 gen_p035.py portrait|landscape [--preview t1,t2,...]
"""
import json, math, sys, pathlib, random
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parents[2] / 'plans/observe/3d-proto/data/boat_space.json'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'portrait'
W, H = (1080, 1920) if MODE == 'portrait' else (1280, 720)
SC = 1.5 if MODE == 'portrait' else 1.0           # px scale vs the 720p measurements
FPS, DUR = 24, 9.5
CX, CY = W / 2, H * (0.60 if MODE == 'portrait' else 0.55)   # principal point (off-axis lens): fan sits a little low, road climbs to the top

def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, s): return [x * s for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)) or 1; return [x / l for x in a]
def lerp(a, b, u): return [a[i] + (b[i] - a[i]) * u for i in range(3)]
def r4(v): return [round(x, 4) for x in v]

# ------------------------------------------------------------------ world layout
bs = json.loads(DATA.read_text())
D = norm([0.0, 1.0, 0.10])                  # road direction: boat space -> "things people make" (away, rising slightly)
E3 = mul(D, -1)                              # local depth axis: away from the road (toward the viewer side)
E1 = [1.0, 0.0, 0.0]
E2 = norm(cross(E3, E1))
O = [0.0, 0.0, 0.0]                          # boat space local origin (centre of the tips)
B0 = 1.25                                    # tails sit B0 behind O along D: NOT at the local origin
SPREAD = 1.4
K, H_RAMP, UMAX = 1.6, 1.0, 0.985

LABELLED = ['canoe', 'galleon', 'yacht', 'houseboat', 'speedboat', 'kayak']
NAMED = [m for m in bs['members'] if '~' not in m['id']]
UNL = [m for m in bs['members'] if '~' in m['id']][::2]           # 15 of the 30 unlabelled: cleaner
MEMBERS = NAMED + UNL

MEAN = [[sum(m['local'][s][i] for m in MEMBERS) / len(MEMBERS) for i in range(3)] for s in range(3)]
def tip_of(m, s):
    a, b, c = [m['local'][s][i] - MEAN[s][i] for i in range(3)]   # local origin = centre of the visible members                   # (value-0.5)*2 on the 3 picked properties
    return add(O, add(mul(E1, a * SPREAD), add(mul(E2, b * SPREAD), mul(E3, (c * 0.30 + 0.45) * SPREAD))))

def hermite(p0, m0, p1, m1, n):
    out = []
    for i in range(n + 1):
        t = i / n; h00 = 2*t**3 - 3*t**2 + 1; h10 = t**3 - 2*t**2 + t; h01 = -2*t**3 + 3*t**2; h11 = t**3 - t**2
        out.append([h00*p0[j] + h10*m0[j] + h01*p1[j] + h11*m1[j] for j in range(3)])
    return out

def member_geom(tip, idx):
    """tail Q (behind O, beside the axis), on-ramp (C1 Hermite) and lane (x = k tan(pi u/2), w = w0 (1-u))."""
    rr = random.Random(900 + idx)
    rel = sub(tip, O); lat = sub(rel, mul(D, dot(rel, D)))
    ang = math.atan2(dot(lat, E2), dot(lat, E1)) + rr.uniform(-0.15, 0.15)
    ring = norm(add(mul(E1, math.cos(ang)), mul(E2, math.sin(ang))))
    w0 = 0.30 + 0.22 * rr.random(); b = B0 + 0.35 * rr.random()
    Q = add(O, add(mul(D, b), mul(ring, w0 * 1.15)))
    C0 = add(O, mul(D, b + H_RAMP)); S = add(C0, mul(ring, w0))
    m0 = mul(norm(sub(Q, tip)), H_RAMP * 1.2)
    m1 = mul(norm(sub(mul(D, K * math.pi / 2), mul(ring, w0))), H_RAMP * 1.2)
    ramp = hermite(Q, m0, S, m1, 10)
    lane = []
    for i in range(1, 29):
        u = 0.62 * (i / 28) ** 0.85
        lane.append((u, add(C0, add(mul(D, K * math.tan(math.pi / 2 * u)), mul(ring, w0 * (1 - u))))))
    return Q, ramp, lane, b

# ------------------------------------------------------------------ timing
T_SPIN0, T_SPIN1 = 1.5, 2.7                  # one slot-reel spin, 1.2 s, one eased move
T_LAB_OUT = (4.3, 5.1)                       # boat chips fade as the camera leaves the boat space
T_TPM_IN = (5.6, 6.4)                        # "things people make" rides the road
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

# ------------------------------------------------------------------ camera: one C1 path through key poses
def pose_keys():
    # (time, eye, target, fovY); world: x right, y = road direction (away from camera), z up.
    # Camera sits behind/above the boat space looking down the road, so the road climbs the frame to its vanishing point.
    if MODE == 'portrait':
        return [
            (0.0, [1.3, -5.4, 1.25], [0.0, 0.2, -0.35], 46),
            (3.2, [0.3, -5.8, 1.35], [0.0, 0.3, -0.30], 46),
            (6.3, [-0.4, -7.0, 1.75], [0.0, 2.0, -0.30], 46),
            (9.5, [-0.6, -7.6, 1.95], [0.0, 2.6, -0.30], 46),
        ]
    return [
        (0.0, [1.5, -5.0, 1.1], [0.0, 0.3, -0.25], 40),
        (3.2, [0.4, -5.4, 1.2], [0.0, 0.4, -0.2], 40),
        (6.3, [-0.4, -6.6, 1.55], [0.0, 2.0, -0.2], 40),
        (9.5, [-0.7, -7.2, 1.75], [0.0, 2.6, -0.2], 40),
    ]
KEYS = pose_keys()
def cr(ts, ps, t):
    """non-uniform Catmull-Rom (knots = key times), C1 in time; end tangents zero -> eased start/stop."""
    n = len(ts); i = max(0, min(n - 2, max(j for j in range(n - 1) if ts[j] <= t)))
    t0, t1 = ts[i], ts[i + 1]; u = (t - t0) / (t1 - t0)
    def tan(j):
        if j == 0 or j == n - 1: return [0.0] * len(ps[0])
        return [(ps[j + 1][k] - ps[j - 1][k]) / (ts[j + 1] - ts[j - 1]) for k in range(len(ps[0]))]
    m0, m1 = tan(i), tan(i + 1); dt = t1 - t0
    h00 = 2*u**3 - 3*u**2 + 1; h10 = u**3 - 2*u**2 + u; h01 = -2*u**3 + 3*u**2; h11 = u**3 - u**2
    return [h00*ps[i][k] + h10*dt*m0[k] + h01*ps[i + 1][k] + h11*dt*m1[k] for k in range(len(ps[0]))]
TS = [k[0] for k in KEYS]
def cam_at(t):
    eye = cr(TS, [k[1] for k in KEYS], t); tgt = cr(TS, [k[2] for k in KEYS], t); fov = cr(TS, [[k[3]] for k in KEYS], t)[0]
    view = norm(sub(tgt, eye)); right = norm(cross(view, [0, 0, 1])); up = cross(right, view)
    f = H / 2 / math.tan(math.radians(fov) / 2)
    return dict(eye=eye, tgt=tgt, fov=fov, view=view, right=right, up=up, f=f)
def proj(C, P):
    v = sub(P, C['eye']); d = dot(v, C['view'])
    return (CX + C['f'] * dot(v, C['right']) / d, CY - C['f'] * dot(v, C['up']) / d, d)

REF_DEPTH = proj(cam_at(0), O)[2]

# ------------------------------------------------------------------ styles (existing look, x SC)
def S_(x): return round(x * SC, 2)
STY = {
    'arrow-direction': {'strokes': [{'color': '#5f3e16', 'width': S_(6), 'cap': 'butt'},
                                    {'color': '#a67e4c', 'width': S_(1.6), 'cap': 'butt', 'dy': S_(-0.9)}],
                        'head': {'shape': 'triangle', 'length': S_(16), 'width': S_(13), 'fill': '#7a542c',
                                 'stroke': {'color': '#5f3e16', 'width': S_(1)}}},
    'arrow-context': {'strokes': [{'color': '#6e5a38', 'width': S_(3.2), 'cap': 'butt'}],
                      'head': {'shape': 'triangle', 'length': S_(11), 'width': S_(8), 'fill': '#5f4a2a',
                               'stroke': {'color': '#5f4a2a', 'width': S_(0.8)}}},
    'lane-main': {'strokes': [{'color': '#5f3e16', 'width': S_(6), 'cap': 'round'},
                              {'color': '#a67e4c', 'width': S_(1.6), 'cap': 'round', 'dy': S_(-0.9)}]},
    'lane-context': {'strokes': [{'color': '#6e5a38', 'width': S_(3.2), 'cap': 'round'}]},
    'road': {'strokes': [{'color': '#5f3e16', 'width': S_(14), 'cap': 'round'},
                         {'color': '#a67e4c', 'width': S_(3.2), 'cap': 'round', 'dy': S_(-2.2)}]},
}
DEPTH = {'widthMode': 'depth', 'refDepth': round(REF_DEPTH, 3), 'kMin': 0.35, 'kMax': 1.6}

# ------------------------------------------------------------------ build prims
points, prims, chips_info = {}, [], {}
geo = {}
for i, m in enumerate(MEMBERS):
    g0 = member_geom(tip_of(m, 0), i); g1 = member_geom(tip_of(m, 1), i)
    geo[m['id']] = (tip_of(m, 0), tip_of(m, 1), g0, g1)
def keyed(p0, p1):
    return [[T_SPIN0, r4(p0)], [T_SPIN1, r4(p1), 'standard']]
order = []
for i, m in enumerate(MEMBERS):
    nm = m['id']; lab = nm in LABELLED; t0, t1, g0, g1 = geo[nm]
    key = nm.replace('~', '_')
    points['tip-' + key] = keyed(t0, t1); points['tail-' + key] = keyed(g0[0], g1[0])
    st = 'arrow-direction' if lab else 'arrow-context'
    prims.append(dict({'id': 'arw-' + key, 'kind': 'arrow', 'style': st, 'from': 'tail-' + key, 'to': 'tip-' + key}, **DEPTH))
    # on-ramp + lane, in depth bands; opacity of the last band fades to 0 as the trunk takes over
    pts0 = g0[1] + [p for _, p in g0[2]]; pts1 = g1[1] + [p for _, p in g1[2]]
    us = [None] * len(g0[1]) + [u for u, _ in g0[2]]
    bands = [(0, 11), (10, 18), (17, 25), (24, 32), (31, len(pts0))]
    for bi, (a, b) in enumerate(bands):
        P = [keyed(pts0[j], pts1[j]) for j in range(a, b)]
        pr = dict({'id': f'lane-{key}-{bi}', 'kind': 'polyline', 'style': 'lane-main' if lab else 'lane-context', 'points': P}, **DEPTH)
        if bi == len(bands) - 1: pr['opacity'] = 0.45
        if bi == len(bands) - 2: pr['opacity'] = 0.8
        prims.append(pr)
# merged road on the axis: from where lanes are within a line width (u ~ 0.5) to the vanishing point
bmean = B0 + 0.175
road_bands = []
NB = 14
for bi in range(NB):
    ua, ub = 0.46 + (UMAX - 0.46) * bi / NB, 0.46 + (UMAX - 0.46) * (bi + 1) / NB
    P = []
    for j in range(7):
        u = ua + (ub - ua) * j / 6
        P.append(r4(add(O, mul(D, bmean + H_RAMP + K * math.tan(math.pi / 2 * u)))))
    um = (ua + ub) / 2
    op = min(1.0, (um - 0.46) / 0.08) * (1 - ease((um - 0.80) / (UMAX - 0.80)))   # fade in at the merge, out to infinity
    prims.append(dict({'id': f'road-{bi}', 'kind': 'polyline', 'style': 'road', 'points': P, 'opacity': round(max(0.0, op), 3)},
                      **dict(DEPTH, kMin=0.05, kMax=1.4)))
    road_bands.append(P)
points['road-label'] = r4(add(O, mul(D, bmean + H_RAMP + K * math.tan(math.pi / 2 * 0.70))))

# ------------------------------------------------------------------ chips: size, offset solver
CHIP_H = 104 if MODE == 'portrait' else 70
REEL_Y = H - 300 if MODE == 'portrait' else H - 106      # cap = 0.51*h -> 53 px portrait (>= 51), 35.7 px @720p (>= 34)
ASSET = 'assets/'
CHIPW = {}
from PIL import Image
for n in LABELLED + ['size', 'speed', 'age', 'cost', 'material', 'cargo', 'things-people-make']:
    im = Image.open(HERE / 'system/scenes/proto/assets' / f'chip-{n}.webp'); CHIPW[n] = im.width * CHIP_H / im.height

def segs_at(t):
    """screen segments of every arrow/lane at time t (python mirror of the player, for the solver/metrics)."""
    C = cam_at(t); s = ease((t - T_SPIN0) / (T_SPIN1 - T_SPIN0)) if T_SPIN0 < t < T_SPIN1 else (0 if t <= T_SPIN0 else 1)
    out = []
    for nm, (t0, t1, g0, g1) in geo.items():
        tip = lerp(t0, t1, s); Q = lerp(g0[0], g1[0], s)
        pts = [tip, Q] + [lerp(a, b, s) for a, b in zip(g0[1] + [p for _, p in g0[2]], g1[1] + [p for _, p in g1[2]])]
        pr = [proj(C, p) for p in pts]
        for a, b in zip(pr, pr[1:]):
            if a[2] > 0.1 and b[2] > 0.1: out.append((nm, a, b))
    return out, C, s

def seg_rect(a, b, r, pad=4):
    x0, y0, x1, y1 = r[0] - pad, r[1] - pad, r[2] + pad, r[3] + pad
    for k in range(13):
        u = k / 12; x = a[0] + (b[0] - a[0]) * u; y = a[1] + (b[1] - a[1]) * u
        if x0 <= x <= x1 and y0 <= y <= y1: return True
    return False

CANDS = [(dx, dy) for dx, dy in [(0, -1), (1, -1), (-1, -1), (1, 0), (-1, 0), (0, 1), (1, 1), (-1, 1)]]
def solve_offsets(t_list):
    """one offset per chip for a time window: minimise chip-vs-arrow and chip-vs-chip overlaps, stay in frame."""
    placed = {}; result = {}
    for nm in LABELLED:
        best = None
        for gap in (8, 20, 36, 60, 90):
            for dx, dy in CANDS:
                cost = 0
                w = CHIPW[nm]; h = CHIP_H
                for t in t_list:
                    segs, C, s = segs_at(t)
                    tp = proj(C, lerp(geo[nm][0], geo[nm][1], s))
                    cx = tp[0] + dx * (w / 2 + gap); cy = tp[1] + dy * (h / 2 + gap)
                    r = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                    if r[0] < 20 or r[2] > W - 20 or r[1] < 20 or r[3] > REEL_Y - 20: cost += 50
                    cost += sum(3 if snm == nm else 1 for snm, a, b in segs if seg_rect(a, b, r))
                    for onm, (ox, oy) in placed.items():
                        otp = proj(C, lerp(geo[onm][0], geo[onm][1], s)); ow = CHIPW[onm]
                        orr = (otp[0] + ox - ow / 2, otp[1] + oy - h / 2, otp[0] + ox + ow / 2, otp[1] + oy + h / 2)
                        if not (r[2] + 8 < orr[0] or orr[2] + 8 < r[0] or r[3] + 8 < orr[1] or orr[3] + 8 < r[1]): cost += 120
                cost += gap * 0.02
                if best is None or cost < best[0]: best = (cost, dx * (w / 2 + gap), dy * (h / 2 + gap))
        placed[nm] = (best[1], best[2]); result[nm] = (round(best[1], 1), round(best[2], 1), best[0])
    return result
OFF0 = solve_offsets([0.0, 0.8, 1.4]); OFF1 = solve_offsets([2.8, 3.4, 4.0])

nodes = []
for nm in LABELLED:
    w = CHIPW[nm]; (x0, y0, _), (x1, y1, _) = OFF0[nm], OFF1[nm]
    nodes.append({'id': 'chip-' + nm, 'type': 'image', 'asset': 'chip-' + nm, 'box': [0, 0, round(w, 1), CHIP_H], 'origin': [0.5, 0.5],
                  'anchor': {'space': 'boats', 'point': 'tip-' + nm},
                  'tracks': {'x': [[T_SPIN0, x0], [T_SPIN1, x1, 'standard']], 'y': [[T_SPIN0, y0], [T_SPIN1, y1, 'standard']],
                             'opacity': [[T_LAB_OUT[0], 1], [T_LAB_OUT[1], 0, 'standard']]},
                  'why': 'existing chip plaque on its tip; offset solved so it covers no arrow; fades as the camera leaves the boat space'})
tw = CHIPW['things-people-make'] * 0.92; th = CHIP_H * 0.92
nodes.append({'id': 'chip-tpm', 'type': 'image', 'asset': 'chip-things-people-make', 'box': [0, 0, round(tw, 1), round(th, 1)], 'origin': [0.5, 1.0],
              'anchor': {'space': 'boats', 'point': 'road-label', 'offset': [0, -S_(14)]},
              'tracks': {'opacity': [[T_TPM_IN[0], 0], [T_TPM_IN[1], 0.9, 'standard']]},
              'why': 'the merged road reads as one phrase; label rides the road (anchored to a road point)'})

# slot reels: three windows; old property rolls up and out, new rolls in, staggered like reels
olds, news = bs['spins'][0], bs['spins'][1]
gapx = 24
wins = [max(CHIPW[a], CHIPW[b]) + 12 for a, b in zip(olds, news)]
x = (W - (sum(wins) + gapx * 2)) / 2
for k, (a, b) in enumerate(zip(olds, news)):
    ww = wins[k]; hh = CHIP_H + 16; st0 = T_SPIN0 + 0.12 * k; st1 = st0 + 0.84
    nodes.append({'id': f'reel-{k}', 'type': 'group', 'box': [round(x, 1), REEL_Y, round(ww, 1), hh], 'style': {'overflow': 'hidden'},
                  'children': [
                      {'id': f'reel-{k}-old', 'type': 'image', 'asset': 'chip-' + a, 'box': [round((ww - CHIPW[a]) / 2, 1), 8, round(CHIPW[a], 1), CHIP_H],
                       'tracks': {'y': [[st0, 8], [st1, 8 - hh, ['bezier', 0.5, 0, 0.3, 1]]]}},
                      {'id': f'reel-{k}-new', 'type': 'image', 'asset': 'chip-' + b, 'box': [round((ww - CHIPW[b]) / 2, 1), 8, round(CHIPW[b], 1), CHIP_H],
                       'tracks': {'y': [[st0, 8 + hh], [st1, 8, ['bezier', 0.5, 0, 0.3, 1.18]]]}},
                  ], 'why': 'slot reel: which 3 of many properties this local space shows; the spin re-shapes the map'})
    nodes.append({'id': f'reel-{k}-frame', 'type': 'path', 'box': [round(x, 1), REEL_Y, round(ww, 1), hh],
                  'path': {'d': f'M 6 0 L {ww-6:.1f} 0 Q {ww:.1f} 0 {ww:.1f} 6 L {ww:.1f} {hh-6} Q {ww:.1f} {hh} {ww-6:.1f} {hh} L 6 {hh} Q 0 {hh} 0 {hh-6} L 0 6 Q 0 0 6 0 Z',
                           'strokes': [{'color': '#585442', 'width': S_(1.6)}]},
                  'tracks': {'opacity': [[T_LAB_OUT[0], 1], [T_LAB_OUT[1], 0, 'standard']]}})
    for nd in nodes[-2:-1]:
        nd['tracks'] = {'opacity': [[T_LAB_OUT[0], 1], [T_LAB_OUT[1], 0, 'standard']]}
    x += ww + gapx

# camera tracks: dense linear keys from the C1 path (one continuous move)
nf = int(DUR * FPS)
eye_k, tgt_k, fov_k = [], [], []
for i in range(0, nf + 1):
    t = i / FPS; C = cam_at(t)
    e = 'linear' if i else None
    eye_k.append([round(t, 4), r4(C['eye'])] + ([e] if e else [])); tgt_k.append([round(t, 4), r4(C['tgt'])] + ([e] if e else []))
    fov_k.append([round(t, 4), round(C['fov'], 3)] + ([e] if e else []))

scene = {
    'format': 'muse-scene/2', 'fps': FPS, 'size': [W, H], 'duration': DUR, 'background': '#bcaf9b',
    'title': f'P035 nested-spaces proof v4 ({MODE}) — PROTOTYPE / reference, fabricated data',
    'styles': STY,
    'assets': {('chip-' + n): {'src': ASSET + f'chip-{n}.webp'} for n in CHIPW},
    'spaces': {'boats': {'camera': {'mode': 'lookat', 'tracks': {'eye': eye_k, 'target': tgt_k, 'fovY': fov_k, 'center': [CX, CY]}}, 'points': points}},
    'root': {'id': 'film', 'type': 'group', 'children': [
        {'id': 'world', 'type': 'space3d', 'space': 'boats', 'box': [0, 0, W, H], 'prims': prims,
         'why': 'boat local space + highway, all from fabricated seeded data and the tan/atan road equations'}] + nodes},
}
out = HERE / f'system/scenes/proto/p035_{MODE}.json'
out.write_text(json.dumps(scene, separators=(',', ':')))

# ------------------------------------------------------------------ metrics (python mirror)
def metrics(t):
    segs, C, s = segs_at(t)
    xs = [p[0] for _, a, b in segs for p in (a, b) if 0 <= p[0] <= W and 0 <= p[1] <= H]
    ys = [p[1] for _, a, b in segs for p in (a, b) if 0 <= p[0] <= W and 0 <= p[1] <= H]
    chip_boxes = []
    off = OFF0 if t < T_SPIN1 else OFF1
    if t < T_LAB_OUT[1]:
        for nm in LABELLED:
            tp = proj(C, lerp(geo[nm][0], geo[nm][1], s)); w = CHIPW[nm]
            cx, cy = tp[0] + off[nm][0], tp[1] + off[nm][1]
            chip_boxes.append((nm, (cx - w / 2, cy - CHIP_H / 2, cx + w / 2, cy + CHIP_H / 2)))
            xs += [cx - w / 2, cx + w / 2]
    ov = sum(1 for nm, r in chip_boxes for snm, a, b in segs if seg_rect(a, b, r, pad=0))
    k_lab = [max(DEPTH['kMin'], min(DEPTH['kMax'], REF_DEPTH / ((a[2] + b[2]) / 2))) for snm, a, b in segs if snm in LABELLED][:1]
    return dict(t=t, fill_w=round((max(xs) - min(xs)) / W, 3), fill_h=round((max(ys) - min(ys)) / H, 3), chip_arrow_overlaps=ov)
rep = {'mode': MODE, 'size': [W, H], 'chip_h': CHIP_H, 'cap_px': round(CHIP_H * 0.51, 1), 'ref_depth': round(REF_DEPTH, 3),
       'offsets_spin0': OFF0, 'offsets_spin1': OFF1, 'metrics': [metrics(t) for t in (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.5, 8.0, 9.5)],
       'prims': len(prims), 'bytes': out.stat().st_size}
(HERE / f'out/metrics_{MODE}.json').write_text(json.dumps(rep, indent=1))
print(json.dumps({k: rep[k] for k in ('mode', 'chip_h', 'cap_px', 'prims', 'bytes')}), *[json.dumps(m) for m in rep['metrics']], sep='\n')

# ------------------------------------------------------------------ quick PIL preview (approximate, for framing)
if '--preview' in sys.argv:
    from PIL import ImageDraw
    ts = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]
    tiles = []
    for t in ts:
        im = Image.new('RGB', (W, H), (188, 175, 155)); d = ImageDraw.Draw(im)
        segs, C, s = segs_at(t)
        for nm, a, b in segs:
            k = max(0.35, min(1.6, REF_DEPTH / ((a[2] + b[2]) / 2)))
            d.line([a[0], a[1], b[0], b[1]], fill=(95, 62, 22) if nm in LABELLED else (110, 90, 56), width=max(1, int((6 if nm in LABELLED else 3.2) * SC * k)))
        for P in road_bands:
            pr = [proj(C, p) for p in P]
            for a, b in zip(pr, pr[1:]):
                if a[2] > 0.1: d.line([a[0], a[1], b[0], b[1]], fill=(95, 62, 22), width=max(1, int(14 * SC * max(0.05, min(1.4, REF_DEPTH / a[2])))))
        off = OFF0 if t < T_SPIN1 else OFF1
        if t < T_LAB_OUT[1]:
            for nm in LABELLED:
                tp = proj(C, lerp(geo[nm][0], geo[nm][1], s)); w = CHIPW[nm]; cx, cy = tp[0] + off[nm][0], tp[1] + off[nm][1]
                d.rectangle([cx - w / 2, cy - CHIP_H / 2, cx + w / 2, cy + CHIP_H / 2], fill=(225, 217, 180), outline=(129, 110, 71))
                d.text((cx - w / 2 + 8, cy - 8), nm, fill=(39, 42, 21))
        d.text((10, 10), f't={t}', fill=(0, 0, 0))
        tiles.append(im.resize((W // 3, H // 3)))
    sheet = Image.new('RGB', (W // 3 * len(tiles), H // 3), (255, 255, 255))
    for i, tl in enumerate(tiles): sheet.paste(tl, (i * (W // 3), 0))
    import time as _t; _fn = HERE / f'out/preview_{MODE}_{int(_t.time())}.png'; sheet.save(_fn); print('preview', _fn)
