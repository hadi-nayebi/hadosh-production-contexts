#!/usr/bin/env python3
"""P035 (J0047) nested-spaces proof v5 -- clean geometry rewrite of v4 (gen_p035.py).
PROTOTYPE / REFERENCE, fabricated data (P029 data/boat_space.json, seed 29). Not a final asset.

Geometry (one equation per member, no hand-made ramps):
  tip T = O + D*d + L        (d = depth along the road axis, L = lateral offset, from 3 picked properties)
  lane  P(s) = O + D*(d+s) + L*(1 - tanh(s/a)),  s >= 0
  -> leaves the tip almost straight (tanh has its inflection at 0), bends, and approaches the road axis
     asymptotically (never touches, never kinks). Tails are far behind the local origin, not at it.
  arrow = the last stretch s in [0, s_a] drawn with the existing arrow look, head on the tip.
  road  = axis O + D*(s_r + k*tan(pi*u/2)), u -> 1: runs on to its vanishing point, fades out.
Points are linear in (d, L) at fixed s, so keying every sample between spin 0 and spin 1 is exact.
Camera: lookat, one C1 path (eased orbit around the boat space, then pull back up and away so the road
climbs the frame); fov and target per key solved so the subject fills ~70% of the frame.
usage: python3 gen_p035b.py portrait|landscape
"""
import json, math, sys, pathlib, random
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parents[2] / 'plans/observe/3d-proto/data/boat_space.json'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'portrait'
W, H = (1080, 1920) if MODE == 'portrait' else (1280, 720)
SC = 1.5 if MODE == 'portrait' else 1.0
FPS, DUR = 24, 9.5
CX, CY = W / 2, H / 2

def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, s): return [x * s for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)) or 1; return [x / l for x in a]
def lerp(a, b, u): return [a[i] + (b[i] - a[i]) * u for i in range(3)]
def r4(v): return [round(x, 4) for x in v]
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

bs = json.loads(DATA.read_text())
O = [0.0, 0.0, 0.0]; D = [0.0, 1.0, 0.0]          # world: x right, y = road (away), z up
SPX, SPZ, SPD = (1.35, 1.7, 0.6) if MODE == 'portrait' else (1.6, 1.05, 0.6)
A = 1.25                                           # merge scale of tanh
S_A = 0.42                                         # arrow = last 0.42 of the lane (nearly straight there)
LANE_S = [S_A + (6.0 - S_A) * (i / 30) ** 1.35 for i in range(31)]   # lane samples, denser near the arrow

LABELLED = ['canoe', 'galleon', 'yacht', 'houseboat', 'speedboat', 'kayak']
NAMED = [m for m in bs['members'] if '~' not in m['id']]
UNL = [m for m in bs['members'] if '~' in m['id']][::3]
MEMBERS = NAMED + UNL
MEAN = [[sum(m['local'][s][i] for m in MEMBERS) / len(MEMBERS) for i in range(3)] for s in range(3)]

def tip_of(m, s):
    a, b, c = [m['local'][s][i] - MEAN[s][i] for i in range(3)]
    return [a * SPX, c * SPD, b * SPZ]
def lane_pt(T, s):
    d = T[1]; L = [T[0], 0.0, T[2]]
    return add(add(O, mul(D, d + s)), mul(L, 1 - math.tanh(s / A)))

T_SPIN0, T_SPIN1 = 1.6, 2.8
T_LAB_OUT = (4.4, 5.2)
T_TPM_IN = (6.0, 6.8)

# ------------------------------------------------------------------ camera: key poses, auto-framed
REEL_TOP = (H - 300) if MODE == 'portrait' else (H - 106)
def raw_keys():
    # (t, azimuth deg around z (0 = looking along +y), elevation deg, distance, target y, fill target, phase)
    return [(0.0, 26, 34, 6.0, 0.8, 0.72, 'boat'),
            (2.2, 14, 38, 6.0, 1.0, 0.72, 'boat'),
            (4.4, -2, 42, 6.0, 1.6, 0.72, 'boat'),
            (7.0, -8, 46, 6.0, 4.0, 0.62, 'road'),
            (9.5, -11, 48, 6.0, 6.0, 0.58, 'road')]

def basis(eye, tgt):
    view = norm(sub(tgt, eye)); right = norm(cross(view, [0, 0, 1])); up = cross(right, view)
    return view, right, up
def projf(eye, tgt, f, P):
    view, right, up = basis(eye, tgt); v = sub(P, eye); d = dot(v, view)
    return (CX + f * dot(v, right) / d, CY - f * dot(v, up) / d, d)

def content(t_spin, phase):
    pts = []
    for m in MEMBERS:
        T = tip_of(m, t_spin)
        pts += [lane_pt(T, s) for s in (0, S_A, 1.0, 2.0, 3.0)]
    if phase == 'road':
        pts += [add(O, mul(D, y)) for y in ((6, 10, 16) if MODE == 'portrait' else (5, 7))]
    return pts

def solve_key(k):
    t, az, el, dist, ty, fill, phase = k
    spin = 0 if t < T_SPIN0 else 1
    tgt = [0.0, ty, 0.0]
    a, e = math.radians(az), math.radians(el)
    off = [-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]
    fov = 42.0 if MODE == 'portrait' else 34.0
    region = (0, 60, W, REEL_TOP - 50) if phase == 'boat' else (0, 60, W, H - 60)
    for _ in range(30):
        eye = add(tgt, mul(off, dist)); f = H / 2 / math.tan(math.radians(fov) / 2)
        pr = [q for q in (projf(eye, tgt, f, p) for p in content(spin, phase)) if q[2] > 0.2]
        xs = [p[0] for p in pr]; ys = [p[1] for p in pr]
        bw, bh = max(xs) - min(xs), max(ys) - min(ys)
        rw, rh = region[2] - region[0], region[3] - region[1]
        s = max(bw / (rw * fill), bh / (rh * 0.92)) if phase == 'boat' else max(bw / (rw * fill), bh / (rh * 0.95))
        dist = min(30.0, max(2.5, dist * s ** 0.7))
        cx = (max(xs) + min(xs)) / 2 - (region[0] + region[2]) / 2
        cy = (max(ys) + min(ys)) / 2 - (region[1] + region[3]) / 2
        view, right, up = basis(eye, tgt); dd = dot(sub(tgt, eye), view)
        tgt = add(tgt, add(mul(right, cx * dd / f), mul(up, -cy * dd / f)))
    eye = add(tgt, mul(off, dist))
    return (t, eye, tgt, fov)

KEYS = [solve_key(k) for k in raw_keys()]
TS = [k[0] for k in KEYS]
def cr(ts, ps, t):
    n = len(ts); i = max(0, min(n - 2, max(j for j in range(n - 1) if ts[j] <= t)))
    t0, t1 = ts[i], ts[i + 1]; u = (t - t0) / (t1 - t0)
    def tan(j):
        if j == 0 or j == n - 1: return [0.0] * len(ps[0])
        return [(ps[j + 1][k] - ps[j - 1][k]) / (ts[j + 1] - ts[j - 1]) for k in range(len(ps[0]))]
    m0, m1 = tan(i), tan(i + 1); dt = t1 - t0
    h00 = 2*u**3 - 3*u**2 + 1; h10 = u**3 - 2*u**2 + u; h01 = -2*u**3 + 3*u**2; h11 = u**3 - u**2
    return [h00*ps[i][k] + h10*dt*m0[k] + h01*ps[i + 1][k] + h11*dt*m1[k] for k in range(len(ps[0]))]
def cam_at(t):
    eye = cr(TS, [k[1] for k in KEYS], t); tgt = cr(TS, [k[2] for k in KEYS], t); fov = cr(TS, [[k[3]] for k in KEYS], t)[0]
    f = H / 2 / math.tan(math.radians(fov) / 2)
    return eye, tgt, fov, f
def proj(t, P):
    eye, tgt, fov, f = cam_at(t); return projf(eye, tgt, f, P)
REF_DEPTH = proj(0, O)[2]

def S_(x): return round(x * SC, 2)
STY = {
    'arrow-direction': {'strokes': [{'color': '#5f3e16', 'width': S_(6), 'cap': 'butt'},
                                    {'color': '#a67e4c', 'width': S_(1.6), 'cap': 'butt', 'dy': S_(-0.9)}],
                        'head': {'shape': 'triangle', 'length': S_(16), 'width': S_(13), 'fill': '#7a542c',
                                 'stroke': {'color': '#5f3e16', 'width': S_(1)}}},
    'arrow-context': {'strokes': [{'color': '#6e5a38', 'width': S_(3.2), 'cap': 'butt'}],
                      'head': {'shape': 'triangle', 'length': S_(11), 'width': S_(8.5), 'fill': '#5f4a2a',
                               'stroke': {'color': '#5f4a2a', 'width': S_(0.8)}}},
    'lane-main': {'strokes': [{'color': '#5f3e16', 'width': S_(6), 'cap': 'round'},
                              {'color': '#a67e4c', 'width': S_(1.6), 'cap': 'round', 'dy': S_(-0.9)}]},
    'lane-context': {'strokes': [{'color': '#6e5a38', 'width': S_(3.2), 'cap': 'round'}]},
    'road': {'strokes': [{'color': '#5f3e16', 'width': S_(14), 'cap': 'round'},
                         {'color': '#a67e4c', 'width': S_(3.2), 'cap': 'round', 'dy': S_(-2.6)}]},
}
DEPTH = {'widthMode': 'depth', 'refDepth': round(REF_DEPTH, 3), 'kMin': 0.4, 'kMax': 1.5}

def keyed(p0, p1): return [[T_SPIN0, r4(p0)], [T_SPIN1, r4(p1), 'standard']]
points, prims = {}, []
# lanes first (drawn behind arrows by depth sort anyway), split in bands: farther band = lower opacity (depth fade)
BANDS = [(0, 9), (8, 16), (15, 23), (22, 31)]
BAND_OP = [1.0, 0.85, 0.6, 0.35]
for m in MEMBERS:
    nm = m['id']; key = nm.replace('~', '_'); lab = nm in LABELLED
    T0, T1 = tip_of(m, 0), tip_of(m, 1)
    points['tip-' + key] = keyed(T0, T1)
    points['tail-' + key] = keyed(lane_pt(T0, S_A), lane_pt(T1, S_A))
    prims.append(dict({'id': 'arw-' + key, 'kind': 'arrow', 'style': 'arrow-direction' if lab else 'arrow-context',
                       'from': 'tail-' + key, 'to': 'tip-' + key}, **DEPTH))
    for bi, (a, b) in enumerate(BANDS):
        P = [keyed(lane_pt(T0, LANE_S[j]), lane_pt(T1, LANE_S[j])) for j in range(a, min(b, len(LANE_S)))]
        prims.append(dict({'id': f'lane-{key}-{bi}', 'kind': 'polyline', 'style': 'lane-main' if lab else 'lane-context',
                           'points': P, 'opacity': BAND_OP[bi]}, **DEPTH))
# road on the axis: begins where lanes are within a line width, runs to its vanishing point, fades out
S_R0 = 3.4; K = 3.0; UMAX = 0.985; NB = 40
road_bands = []
for bi in range(NB):
    ua, ub = UMAX * bi / NB, UMAX * (bi + 1) / NB
    P = [r4(add(O, mul(D, S_R0 + K * math.tan(math.pi / 2 * (ua + (ub - ua) * j / 3))))) for j in range(4)]
    um = (ua + ub) / 2
    op = min(1.0, 0.25 + um / 0.12) * (1 - ease((um - 0.55) / (UMAX - 0.55)))
    prims.append(dict({'id': f'road-{bi}', 'kind': 'polyline', 'style': 'road', 'points': P,
                       'opacity': round(max(0.0, min(1.0, op)), 3)}, **dict(DEPTH, kMin=0.12, kMax=1.4)))
    road_bands.append((P, op))
points['road-label'] = r4(add(O, mul(D, S_R0 + K * math.tan(math.pi / 2 * 0.30))))

# ------------------------------------------------------------------ chips
CHIP_H = 104 if MODE == 'portrait' else 70
CHIPW = {}
for n in LABELLED + ['size', 'speed', 'age', 'cost', 'material', 'cargo', 'things-people-make']:
    im = Image.open(HERE / 'system/scenes/proto/assets' / f'chip-{n}.webp'); CHIPW[n] = im.width * CHIP_H / im.height

def spin_at(t): return 0 if t <= T_SPIN0 else (1 if t >= T_SPIN1 else ease((t - T_SPIN0) / (T_SPIN1 - T_SPIN0)))
def segs_at(t):
    s = spin_at(t); out = []
    for m in MEMBERS:
        T = lerp(tip_of(m, 0), tip_of(m, 1), s)
        pr = [proj(t, lane_pt(T, x)) for x in [0] + LANE_S[:16]]
        for a, b in zip(pr, pr[1:]):
            if a[2] > 0.1 and b[2] > 0.1: out.append((m['id'], a, b))
    return out
def seg_rect(a, b, r, pad=4):
    x0, y0, x1, y1 = r[0] - pad, r[1] - pad, r[2] + pad, r[3] + pad
    for k in range(13):
        u = k / 12; x = a[0] + (b[0] - a[0]) * u; y = a[1] + (b[1] - a[1]) * u
        if x0 <= x <= x1 and y0 <= y <= y1: return True
    return False
CANDS = [(0, -1), (1, -1), (-1, -1), (1, 0), (-1, 0), (0, 1), (1, 1), (-1, 1)]
SEGCACHE = {}
def segs_c(t):
    if t not in SEGCACHE: SEGCACHE[t] = segs_at(t)
    return SEGCACHE[t]
def tip_px(t, nm):
    m = next(x for x in MEMBERS if x['id'] == nm); s = spin_at(t)
    return proj(t, lerp(tip_of(m, 0), tip_of(m, 1), s))
def solve_offsets(t_list):
    placed = {}; result = {}
    order = sorted(LABELLED, key=lambda nm: -CHIPW[nm])
    for nm in order:
        best = None; w = CHIPW[nm]; h = CHIP_H
        for gap in (6, 16, 30, 50, 80):
            for dx, dy in CANDS:
                cost = 0
                for t in t_list:
                    tp = tip_px(t, nm)
                    cx = tp[0] + dx * (w / 2 + gap); cy = tp[1] + dy * (h / 2 + gap)
                    r = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                    if r[0] < 24 or r[2] > W - 24 or r[1] < 40 or r[3] > REEL_TOP - 24: cost += 80
                    cost += sum(3 if snm == nm else 1 for snm, a, b in segs_c(t) if seg_rect(a, b, r))
                    for onm, (ox, oy) in placed.items():
                        otp = tip_px(t, onm); ow = CHIPW[onm]
                        orr = (otp[0] + ox - ow / 2, otp[1] + oy - h / 2, otp[0] + ox + ow / 2, otp[1] + oy + h / 2)
                        if not (r[2] + 10 < orr[0] or orr[2] + 10 < r[0] or r[3] + 10 < orr[1] or orr[3] + 10 < r[1]): cost += 150
                cost += gap * 0.03
                if best is None or cost < best[0]: best = (cost, dx * (w / 2 + gap), dy * (h / 2 + gap))
        placed[nm] = (best[1], best[2]); result[nm] = (round(best[1], 1), round(best[2], 1), round(best[0], 2))
    return result
OFF0 = solve_offsets([0.0, 0.8, 1.6]); OFF1 = solve_offsets([2.8, 3.6, 4.4])

nodes = []
for nm in LABELLED:
    w = CHIPW[nm]; (x0, y0, _), (x1, y1, _) = OFF0[nm], OFF1[nm]
    nodes.append({'id': 'chip-' + nm, 'type': 'image', 'asset': 'chip-' + nm, 'box': [0, 0, round(w, 1), CHIP_H], 'origin': [0.5, 0.5],
                  'anchor': {'space': 'boats', 'point': 'tip-' + nm},
                  'tracks': {'x': [[T_SPIN0 + 0.30, x0], [T_SPIN0 + 0.31, x1, 'hold']], 'y': [[T_SPIN0 + 0.30, y0], [T_SPIN0 + 0.31, y1, 'hold']],
                             'opacity': [[T_SPIN0 - 0.05, 1], [T_SPIN0 + 0.28, 0, 'standard'], [T_SPIN1 - 0.25, 0], [T_SPIN1 + 0.1, 1, 'standard'],
                                         [T_LAB_OUT[0], 1], [T_LAB_OUT[1], 0, 'standard']]},
                  'why': 'existing chip plaque beside its tip; offset solved so it covers no arrow; dips out while the reel spins so plaques never slide across each other; fades as the camera leaves'})
tw = CHIPW['things-people-make']; th = CHIP_H
TPM_U = 0.34
TPM_SIDE = 'on-road'
points['road-label'] = r4(add(O, mul(D, S_R0 + K * math.tan(math.pi / 2 * TPM_U))))
_lp = [round(proj(t, points['road-label'])[0]) for t in (6.5, 8.0, 9.5)]
nodes.append({'id': 'chip-tpm', 'type': 'image', 'asset': 'chip-things-people-make', 'box': [0, 0, round(tw, 1), round(th, 1)], 'origin': [0.5, 0.5],
              'anchor': {'space': 'boats', 'point': 'road-label'},
              'tracks': {'opacity': [[T_TPM_IN[0], 0], [T_TPM_IN[1], 1, 'standard']]},
              'why': 'the merged road reads as one phrase; plaque rides ON the road (anchored to a road point, road passes behind it), full chip size'})
olds, news = bs['spins'][0], bs['spins'][1]
gapx = 24
wins = [max(CHIPW[a], CHIPW[b]) + 12 for a, b in zip(olds, news)]
x = (W - (sum(wins) + gapx * 2)) / 2
REEL_Y = REEL_TOP + (40 if MODE == 'portrait' else 8)
for k, (a, b) in enumerate(zip(olds, news)):
    ww = wins[k]; hh = CHIP_H + 16; st0 = T_SPIN0 + 0.12 * k; st1 = st0 + 0.96
    fade = {'opacity': [[T_LAB_OUT[0], 1], [T_LAB_OUT[1], 0, 'standard']]}
    nodes.append({'id': f'reel-{k}', 'type': 'group', 'box': [round(x, 1), REEL_Y, round(ww, 1), hh], 'style': {'overflow': 'hidden'},
                  'tracks': fade, 'children': [
                      {'id': f'reel-{k}-old', 'type': 'image', 'asset': 'chip-' + a, 'box': [round((ww - CHIPW[a]) / 2, 1), 8, round(CHIPW[a], 1), CHIP_H],
                       'tracks': {'y': [[st0, 8], [st1, 8 - hh, ['bezier', 0.5, 0, 0.3, 1]]]}},
                      {'id': f'reel-{k}-new', 'type': 'image', 'asset': 'chip-' + b, 'box': [round((ww - CHIPW[b]) / 2, 1), 8, round(CHIPW[b], 1), CHIP_H],
                       'tracks': {'y': [[st0, 8 + hh], [st1, 8, ['bezier', 0.5, 0, 0.3, 1.12]]]}}],
                  'why': 'slot reel: which 3 of many properties this local space shows; the spin re-shapes the map'})
    nodes.append({'id': f'reel-{k}-frame', 'type': 'path', 'box': [round(x, 1), REEL_Y, round(ww, 1), hh],
                  'path': {'d': f'M 6 0 L {ww-6:.1f} 0 Q {ww:.1f} 0 {ww:.1f} 6 L {ww:.1f} {hh-6} Q {ww:.1f} {hh} {ww-6:.1f} {hh} L 6 {hh} Q 0 {hh} 0 {hh-6} L 0 6 Q 0 0 6 0 Z',
                           'strokes': [{'color': '#585442', 'width': S_(1.6)}]}, 'tracks': fade})
    x += ww + gapx

nf = int(DUR * FPS); eye_k, tgt_k, fov_k = [], [], []
for i in range(nf + 1):
    t = i / FPS; eye, tgt, fov, f = cam_at(t); e = ['linear'] if i else []
    eye_k.append([round(t, 4), r4(eye)] + e); tgt_k.append([round(t, 4), r4(tgt)] + e); fov_k.append([round(t, 4), round(fov, 3)] + e)
scene = {
    'format': 'muse-scene/2', 'fps': FPS, 'size': [W, H], 'duration': DUR, 'background': '#bcaf9b',
    'title': f'P035 nested-spaces proof v5 ({MODE}) - PROTOTYPE / reference, fabricated data',
    'styles': STY,
    'assets': {('chip-' + n): {'src': f'assets/chip-{n}.webp'} for n in CHIPW},
    'spaces': {'boats': {'camera': {'mode': 'lookat', 'tracks': {'eye': eye_k, 'target': tgt_k, 'fovY': fov_k, 'center': [CX, CY]}}, 'points': points}},
    'root': {'id': 'film', 'type': 'group', 'children': [
        {'id': 'world', 'type': 'space3d', 'space': 'boats', 'box': [0, 0, W, H], 'prims': prims,
         'why': 'boat local space + highway from fabricated seeded data; lanes P(s)=T+D s-L tanh(s/a); road x=k tan(pi u/2)'}] + nodes},
}
out = HERE / f'system/scenes/proto/p035_{MODE}.json'
out.write_text(json.dumps(scene, separators=(',', ':')))

def metrics(t):
    segs = segs_at(t)
    xs = [p[0] for _, a, b in segs for p in (a, b)]; ys = [p[1] for _, a, b in segs for p in (a, b)]
    off = OFF0 if t < T_SPIN1 else OFF1; ov = 0; out_of = 0
    if t < T_LAB_OUT[1]:
        for nm in LABELLED:
            tp = tip_px(t, nm); w = CHIPW[nm]; cx, cy = tp[0] + off[nm][0], tp[1] + off[nm][1]
            r = (cx - w / 2, cy - CHIP_H / 2, cx + w / 2, cy + CHIP_H / 2)
            ov += sum(1 for snm, a, b in segs if seg_rect(a, b, r, pad=0))
            out_of += int(r[0] < 0 or r[2] > W or r[1] < 0 or r[3] > REEL_TOP)
            xs += [r[0], r[2]]; ys += [r[1], r[3]]
    return dict(t=t, fill_w=round((max(xs) - min(xs)) / W, 3), fill_h=round((max(ys) - min(ys)) / H, 3),
                x=[round(min(xs)), round(max(xs))], y=[round(min(ys)), round(max(ys))], chip_overlaps=ov, chips_out=out_of)
rep = {'tpm_side': TPM_SIDE, 'tpm_u': TPM_U, 'tpm_x': _lp, 'mode': MODE, 'cap_px': round(CHIP_H * 0.51, 1), 'keys': [[k[0], r4(k[1]), r4(k[2]), round(k[3], 2)] for k in KEYS],
       'off0': OFF0, 'off1': OFF1, 'metrics': [metrics(t) for t in (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.5, 8.0, 9.5)],
       'prims': len(prims), 'bytes': out.stat().st_size}
(HERE / f'out/metrics_{MODE}.json').write_text(json.dumps(rep, indent=1))
print(json.dumps({k: rep[k] for k in ('mode', 'cap_px', 'prims', 'bytes', 'tpm_side', 'tpm_u', 'tpm_x')}))
for k in rep['keys']: print('key', k)
for m in rep['metrics']: print(json.dumps(m))
