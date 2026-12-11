#!/usr/bin/env python3
"""J0171 JSON audit (CND-4 pattern): redo the camera projection from the fragment, sample 15/s, report label boxes that go
off-frame or overlap each other while visible (opacity > 0.3), points behind the camera, camera speed, and stills > 3 s."""
import json, math, sys, os, pathlib
HERE = pathlib.Path(__file__).resolve().parent
WT = pathlib.Path(os.environ.get('WT', str(HERE.parent.parent.parent / 'pipeline/jobs/J0171-b083/wt')))
F = json.loads((WT / 'system/scenes/section-zero/b083-086a.json').read_text())
W, H = 1280, 720
cues = F['cues']
def ct(v):
    if isinstance(v, (int, float)): return v
    n, o = (v if isinstance(v, list) else [v, 0])
    return ct(cues[n]) + o
EASE = {'linear': lambda u: u, 'standard': lambda u: u*u*(3-2*u), 'decelerate': lambda u: 1-(1-u)**2, 'hold': lambda u: 0}
def samp(track, t):
    if not isinstance(track, list) or not track or not isinstance(track[0], list): return track
    ks = [(ct(k[0]), k[1], k[2] if len(k) > 2 else 'linear') for k in track]
    if t <= ks[0][0]: return ks[0][1]
    for (t0, v0, _), (t1, v1, e) in zip(ks, ks[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; f = EASE.get(e if isinstance(e, str) else 'standard', EASE['standard'])(u)
            if isinstance(v0, list): return [a + (b - a) * f for a, b in zip(v0, v1)]
            return v0 + (v1 - v0) * f
    return ks[-1][1]
sp = F['spaces']['s083']; cam = sp['camera']['tracks']; P = sp['points']
def norm(a): l = math.sqrt(sum(x*x for x in a)); return [x/l for x in a]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def proj(t, X):
    e = samp(cam['eye'], t); g = samp(cam['target'], t); vw = norm([g[i]-e[i] for i in range(3)]); r = norm(cross(vw, [0, 0, 1])); up = cross(r, vw)
    f = (H/2)/math.tan(math.radians(20)); v = [X[i]-e[i] for i in range(3)]; d = sum(v[i]*vw[i] for i in range(3))
    return W/2 + f*sum(v[i]*r[i] for i in range(3))/d, H/2 - f*sum(v[i]*up[i] for i in range(3))/d, d
def pt(name, t):
    v = P[name]
    return samp(v, t) if isinstance(v[0], list) else v
FILM = 2.133333
film = F['nodes']['in-film-b083'][0]
labs = [n for n in film['children'] if n.get('anchor')]
t0 = ct(cues['b083-in']) + FILM; t1 = ct(cues['b083-out']) + FILM
issues = []; prev = None; still = 0; maxsp = 0
t = t0
rows = []
while t <= t1 + 1e-6:
    boxes = []
    for n in labs:
        op = samp(n['tracks']['opacity'], t - FILM)
        if op is None or op < 0.3: continue
        x, y, d = proj(t, pt(n['anchor']['point'], t)); ox, oy = n['anchor']['offset']; w, h = n['box'][2], n['box'][3]
        bx = (x + ox - w/2, y + oy - h/2, x + ox + w/2, y + oy + h/2)
        if d <= 0 or bx[0] < 8 or bx[1] < 8 or bx[2] > W - 8 or bx[3] > H - 8: issues.append((round(t, 2), 'offframe', n['id'], [round(c) for c in bx]))
        boxes.append((n['id'], bx))
    for i in range(len(boxes)):
        for j in range(i+1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]: issues.append((round(t, 2), 'overlap', boxes[i][0], boxes[j][0]))
    keyp = [proj(t, pt(k, t))[:2] for k in ('o', 'boat', 'barco', 'house', 'casa', 'os')]
    if prev:
        mv = max(math.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(keyp, prev)); maxsp = max(maxsp, mv * 15 / 30); issues.append((round(t, 2), 'fast', round(mv * 15 / 30, 1))) if mv * 15 / 30 > 10 else None
        still = still + 1/15 if mv < 0.3 else 0
        if still > 3: issues.append((round(t, 2), 'still>3s'))
    prev = keyp
    L=lambda i,j: round(math.hypot(keyp[i][0]-keyp[j][0], keyp[i][1]-keyp[j][1]))
    rows.append((round(t, 2), 'boatArrow', L(0,1), 'barcoArrow', L(5,2), 'step', L(1,2), 'house', L(0,3)))
    t += 1/15
seen = set(); out = []
for i in issues:
    k = i[1:3] if len(i) > 2 else i[1:]
    if k in seen: continue
    seen.add(k); out.append(i)
print('ISSUES (first occurrence each):'); [print(' ', i) for i in out]
print('n issue samples', len(issues), 'max key-point speed px/frame@30', round(maxsp, 1))
for r in rows[::15]: print(r)
