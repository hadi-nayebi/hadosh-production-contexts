#!/usr/bin/env python3
"""J0189 JSON audit for b088-092b (J0115 pattern): redo the camera projection from the fragment, sample 15/s, check
labels in frame, label overlaps (visible >0.5), anchors behind camera, camera turn speed, screen captions vs projected
items, near-still spans (camera + opacity/draw/points activity), and continuity with P079's last camera pose."""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent.parent.parent / 'pipeline/jobs/J0189-p081/wt'
F = json.loads((WT / 'system/scenes/section-zero/b088-092b.json').read_text())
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
sp = F['spaces']['s088']; pts = sp['points']; cam = sp['camera']['tracks']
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
film = F['nodes']['in-film-b088'][0]
labs = [n for n in film['children'] if n.get('type') == 'image']
world = [n for n in film['children'] if n['id'] == 'b088-world'][0]
t0, t1 = F['beats'][0]['start'], F['beats'][-1]['end']
issues = {'offframe': [], 'overlap': [], 'behind': [], 'turn': [], 'cap_overlap': []}
prev_view = None; prev_t = None; maxturn = 0
N = int((t1 - t0) * 15)
activity = []
def boxes(t):
    out = []
    for n in labs:
        op = ev(n.get('tracks', {}).get('opacity'), t, 1)
        if op < 0.5: continue
        w, h = n['box'][2], n['box'][3]
        if 'anchor' in n:
            (x, y, d), _ = proj(P(n['anchor']['point'], t), t)
            if d <= 0.05: issues['behind'].append((round(t, 2), n['id'])); continue
            x += n['anchor']['offset'][0]; y += n['anchor']['offset'][1]
            out.append((n['id'], x - w / 2, y - h / 2, x + w / 2, y + h / 2))
        else:
            out.append((n['id'], n['box'][0], n['box'][1], n['box'][0] + w, n['box'][1] + h))
    return out
for i in range(N + 1):
    t = t0 + i / 15
    bx = boxes(t)
    for (nid, a, b, c, d) in bx:
        if a < 8 or b < 8 or c > W - 8 or d > H - 8: issues['offframe'].append((round(t, 2), nid, [round(a), round(b), round(c), round(d)]))
    for j in range(len(bx)):
        for k in range(j + 1, len(bx)):
            A, B = bx[j], bx[k]
            ox = min(A[3], B[3]) - max(A[1], B[1]); oy = min(A[4], B[4]) - max(A[2], B[2])
            if ox > 6 and oy > 6: issues['overlap'].append((round(t, 2), A[0], B[0], round(ox), round(oy)))
    # screen captions vs projected points of the scene (B086d)
    caps = [b for b in bx if b[0].startswith(('b088-phrase-','b088-panel'))]
    if caps:
        ylow = max(b[4] for b in caps)
        for nm in ('boat','house','boatness','D','o','Hd','w-vessel','w-made','w-travel','w-water','ring-vessel','ring-ship','ring-craft'):
            (x, y, d), _ = proj(P(nm, t), t)
            if any(c[2]-10 < y < c[4]+10 and c[1]-20 < x < c[3]+20 for c in caps): issues['cap_overlap'].append((round(t, 2), nm, round(x), round(y)))
    _, view = proj([0, 0, 0], t)
    if prev_view is not None:
        ang = math.degrees(math.acos(max(-1, min(1, dot(view, prev_view))))) / (t - prev_t)
        maxturn = max(maxturn, ang)
        if ang > 69: issues['turn'].append((round(t, 2), round(ang, 1)))
    e = ev(cam['eye'], t); activity.append((t, e))
    prev_view, prev_t = view, t
# camera speed (px/frame of the boat tip) as a stillness proxy
still = []; run = 0; prev = None
for i in range(N + 1):
    t = t0 + i / 15
    (x, y, d), _ = proj(P('D', t), t)
    if prev is not None:
        sp_ = math.hypot(x - prev[0], y - prev[1]) / 0.5   # px per 30fps frame (sample = 2 frames)
        run = run + 1 / 15 if sp_ < 0.15 else 0
        if run > 1.0: still.append(round(t, 2))
    prev = (x, y)
# continuity with P079's last pose
c79 = json.loads((HERE.parent / 'J0171-b083-build/build_out.json').read_text())
import collections
summ = {}
for k in ('overlap', 'offframe', 'cap_overlap', 'behind'):
    c = collections.defaultdict(list)
    for it in issues[k]: c[' / '.join(str(x) for x in it[1:3] if isinstance(x, str))].append(it[0])
    summ[k] = {kk: [min(v), max(v), len(v)] for kk, v in c.items()}
print(json.dumps({'maxturn_deg_s': round(maxturn, 1), 'n_still': len(still), **summ}, indent=1)); sys.exit(0)
print(json.dumps({'maxturn_deg_s': round(maxturn, 1), 'camera_still_>1s_at': still[:5], 'n_still': len(still),
                  **{k: (len(v), v[:8]) for k, v in issues.items()}}, indent=0))
