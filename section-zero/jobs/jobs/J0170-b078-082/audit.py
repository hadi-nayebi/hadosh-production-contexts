#!/usr/bin/env python3
"""J0170 JSON-first audit (adapted from J0115 audit.py): labels in frame / overlapping, camera speed + stills, eye radius."""
import json, math, pathlib
J = pathlib.Path(__file__).resolve().parent
d = json.load(open(J / 'wt/system/scenes/section-zero/b078-082.json')); cues = d['cues']; LAG = 2.133333
def cue(c):
    v = cues[c]
    return cue(v[0]) + v[1] if isinstance(v, list) else v
def tv(x):
    if isinstance(x, (int, float)): return x
    c, o = x; t = cue(c) + o
    return t + LAG if c.startswith('f-') else t
def samp(tr, G):
    ks = [(tv(k[0]), k[1]) for k in tr]
    if G <= ks[0][0]: return ks[0][1]
    if G >= ks[-1][0]: return ks[-1][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if a <= G <= b:
            u = (G - a) / (b - a) if b > a else 1
            if isinstance(va, list): return [va[i] + (vb[i] - va[i]) * u for i in range(len(va))]
            return va + (vb - va) * u
sp = d['spaces']['s078']; cam = sp['camera']; pts = sp['points']; W, H = 1280, 720
sub = lambda a, b: [a[i] - b[i] for i in range(3)]; dot = lambda a, b: sum(a[i] * b[i] for i in range(3))
cross = lambda a, b: [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)); return [x / l for x in a]
def camat(G):
    e = samp(cam['tracks']['eye'], G); t = samp(cam['tracks']['target'], G)
    v = norm(sub(t, e)); r = norm(cross(v, [0, 0, 1])); u = cross(r, v); f = (H / 2) / math.tan(math.radians(40) / 2)
    return e, v, r, u, f
def proj(C, P): e, v, r, u, f = C; q = sub(P, e); dd = dot(q, v); return (W/2 + f*dot(q, r)/dd, H/2 - f*dot(q, u)/dd, dd)
film = d['nodes']['in-film-b078'][0]; labs = [n for n in film['children'] if n['type'] == 'image']
G0, G1 = cue('v-B078') - 0.1, 557.455 + 0.6; issues = []; G = G0; prevC = None; slow = 0; maxslow = 0
while G <= G1:
    C = camat(G); boxes = []
    for n in labs:
        op = samp(n['tracks']['opacity'], G - LAG)  # node tracks on film clock: evaluate with film time; tv() already maps f- to scene
        op = samp(n['tracks']['opacity'], G)
        if op < 0.05: continue
        w, h = n['box'][2], n['box'][3]
        if 'anchor' in n:
            x, y, dd = proj(C, pts[n['anchor']['point']]); ox, oy = n['anchor']['offset']; cx, cy = x + ox, y + oy
        else: cx, cy, dd = n['box'][0] + w / 2, n['box'][1] + h / 2, 1
        b = (cx - w/2, cy - h/2, cx + w/2, cy + h/2); boxes.append((n['id'], b))
        if dd <= 0.05 or b[0] < 8 or b[1] < 8 or b[2] > W - 8 or b[3] > H - 8: issues.append((round(G, 2), 'OUT', n['id'], [round(v) for v in b]))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]; ix = min(a[2], b[2]) - max(a[0], b[0]); iy = min(a[3], b[3]) - max(a[1], b[1])
            if ix > 4 and iy > 4: issues.append((round(G, 2), 'OVERLAP', boxes[i][0], boxes[j][0], round(ix), round(iy)))
    if prevC:   # screen motion of the origin + a ball point as camera-speed proxy (px per 0.1 s)
        m = max(math.hypot(proj(C, P)[0] - proj(prevC, P)[0], proj(C, P)[1] - proj(prevC, P)[1]) for P in ([0, 0, 0], [1, 0, 0], [0, 0, 1], [0, 1, 0]))
        slow = slow + 0.1 if m < 0.5 else 0; maxslow = max(maxslow, slow)
        if m > 60: issues.append((round(G, 2), 'FAST', round(m)))
    if math.sqrt(dot(C[0], C[0])) < 2.15: issues.append((round(G, 2), 'EYE-CLOSE'))
    prevC = C; G += 0.1
seen = {}
for i in issues:
    k = (i[1], i[2], i[3] if i[1]=='OVERLAP' else '') if i[1] not in ('FAST','EYE-CLOSE') else (i[1],)
    seen.setdefault(k, []).append(i[0])
for k, ts in seen.items(): print(k, f'{ts[0]}-{ts[-1]} n={len(ts)}')
print('longest camera still (s):', round(maxslow, 1), '| issues:', len(issues))
import sys
for G in map(float, sys.argv[1:]):
    C = camat(G); print('G', G, 'eye', [round(x,2) for x in C[0]])
    for n in labs:
        op = samp(n['tracks']['opacity'], G)
        if op < 0.05: continue
        if 'anchor' in n:
            x, y, dd = proj(C, pts[n['anchor']['point']]); print('  ', n['id'], 'pt', round(x), round(y), 'off', n['anchor']['offset'], 'wh', n['box'][2:], round(op,2))
        else: print('  ', n['id'], n['box'])
