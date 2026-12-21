"""Stop-start check from the JSON decision layer (round 19; replaces the frame-difference stopstart_check.py, which typed text set off).

  python3 tools/qa/stopstart_json.py [--out reviews/r19-stopstart.md]

1. Camera: samples position and look every frame (camsim = engine/world.js) and lists every moment the camera's speed falls under 3%
   of its distance a second with motion over 12% on both sides within 1.5 s. Each rest is classed by the turn of the path through it:
   under 60 degrees is a move-stop-move (FAIL); 60 degrees or more is a rest where a move ends and another begins (listed, allowed).
2. Plates: every 'at' or 'size' track key where both neighbouring segments move, the direction goes on (under 60 degrees) and the
   easing brings the speed to zero (any easing but linear) is a FAIL.
3. Swarms: three 'form' phases on the same agents less than 1.0 s apart (and further apart than 0.8 of the spring's arrival time, so the motes settle between them) whose shapes' centres move on in the same direction is a stepped
   move (FAIL), the kind Hadi saw in round 18's 300x growth.
Exit 1 on any failure."""
import json, math, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'author'))
import camsim
W = json.load(open(os.path.join(ROOT, 'units', 'world.json')))
DUR = json.load(open(os.path.join(ROOT, 'video.json')))['duration']
fails, notes = [], []
# 1. camera
P, G, _ = camsim.camera(W); dt = 1/30
ts = [i*dt for i in range(int(DUR/dt))]
sp, dirs = [], []
for t in ts:
    a, b, g0, g1 = P(t), P(t + dt), G(t), G(t + dt); d = max(1.0, math.dist(a, g0))
    sp.append(math.dist(a, b)/dt/d + math.dist(g0, g1)/dt/d)
    dirs.append([b[i] - a[i] + g1[i] - g0[i] for i in range(3)])
for i in range(1, len(sp) - 1):
    if sp[i] <= sp[i - 1] and sp[i] <= sp[i + 1] and sp[i] < 0.03:
        L, R = max(sp[max(0, i - 45):i]), max(sp[i + 1:i + 46])
        if L > 0.12 and R > 0.12:
            jl = max(range(max(0, i - 45), i), key=lambda j: sp[j]); jr = max(range(i + 1, min(len(sp), i + 46)), key=lambda j: sp[j])
            u, v = dirs[jl], dirs[jr]; nu, nv = math.hypot(*u), math.hypot(*v)
            ang = math.degrees(math.acos(max(-1, min(1, sum(u[k]*v[k] for k in range(3))/(nu*nv))))) if nu and nv else 180
            row = "camera rest at %.2f s (speed %.3f; %.2f before, %.2f after; the path turns %.0f degrees)" % (ts[i], sp[i], L, R, ang)
            (fails if ang < 60 else notes).append(row)
# 2. plates
for pl in W.get('plates', []):
    for tk in ('at', 'size'):
        tr = (pl.get('tracks') or {}).get(tk)
        if not isinstance(tr, list) or len(tr) < 3: continue
        K = sorted([[camsim.resolve(k[0]), k[1], k[2] if len(k) > 2 else 'inoutquint'] for k in tr], key=lambda k: k[0])
        for j in range(1, len(K) - 1):
            a, b, c = K[j - 1], K[j], K[j + 1]
            u = [b[1][x] - a[1][x] for x in range(len(b[1]))]; v = [c[1][x] - b[1][x] for x in range(len(b[1]))]
            nu, nv = math.hypot(*u), math.hypot(*v)
            if nu < 1e-6 or nv < 1e-6: continue
            ang = math.degrees(math.acos(max(-1, min(1, sum(u[x]*v[x] for x in range(len(u)))/(nu*nv)))))
            if ang < 60 and (b[2] != 'linear' or c[2] != 'linear'):
                fails.append("plate %s %s key at %.2f s: the move goes on but the easing (%s, %s) stops it there" % (pl['id'], tk, b[0], b[2], c[2]))
# 3. swarms
def centre(sh):
    if not isinstance(sh, dict): return None
    if 'center' in sh: return sh['center']
    if sh.get('kind') == 'points' and sh.get('points'):
        p = sh['points']; return [sum(q[i] for q in p)/len(p) for i in range(3)]
    return None
for pop in W.get('populations', []):
    fp = [ph for ph in pop.get('phases', []) if ph.get('mode') == 'form']
    fp = sorted(fp, key=lambda ph: camsim.resolve(ph['at']) if isinstance(ph['at'], str) else ph['at'])
    for a, b, c in zip(fp, fp[1:], fp[2:]):
        ta, tb, tc = [camsim.resolve(x['at']) if isinstance(x['at'], str) else x['at'] for x in (a, b, c)]
        arr = float(b.get('arrive', 0.5) or 0.5)
        if tb - ta < 1.0 and tc - tb < 1.0 and max(tb - ta, tc - tb) > 0.8*arr and a.get('agents') == b.get('agents') == c.get('agents'):   # steps closer than 0.8 of the spring's arrival time blend into one move
            ca, cb, cc = centre(a.get('shape')), centre(b.get('shape')), centre(c.get('shape'))
            if ca and cb and cc:
                u = [cb[i] - ca[i] for i in range(3)]; v = [cc[i] - cb[i] for i in range(3)]
                nu, nv = math.hypot(*u), math.hypot(*v)
                if nu > 0.5 and nv > 0.5 and sum(u[i]*v[i] for i in range(3))/(nu*nv) > 0.5:
                    fails.append("swarm %s: forms %s, %s, %s at %.2f, %.2f, %.2f s step the same way" % (pop['id'], a.get('id'), b.get('id'), c.get('id'), ta, tb, tc))
out = ["# Stop-start check (JSON)", "", "Failures: %d" % len(fails), ""] + ["- FAIL " + f for f in fails] + ["", "Rests where a move turns (allowed): %d" % len(notes), ""] + ["- " + n for n in notes]
txt = "\n".join(out) + "\n"
if '--out' in sys.argv: open(os.path.join(ROOT, sys.argv[sys.argv.index('--out') + 1]), 'w').write(txt)
print(txt)
sys.exit(1 if fails else 0)
