"""v4.1 (review-proof-v4 item 2): where the cloud's lobe edges are on screen. Runs p_kf02's build up to the cloud
(same key camera), finds the mesh's visible silhouette edges (one face toward the camera, one away; the midpoint
visible: the camera's ray hits the cloud there first), and samples every k-th by screen position. For each: pixel
position, the outward screen normal (from the front face), and its kind: 'outer' when a ray 2.5 bands outward misses
the cloud (sky behind the edge), 'inner' when it hits (the edge lies over another lobe).
Writes renders/kf02_silhouettes_v41.json. usage: python3.13 psil41.py"""
import sys, os, json, math
import numpy as np
sys.argv = ['p_kf02.py', 'still', '10', '1']
os.environ.setdefault('PTEST', '_sil')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)
src = open(os.path.join(HERE, 'p_kf02.py')).read()
j = src.index('\n', src.index('cl, H, CAO, CL41'))
exec(compile(src[:j], 'p_kf02', 'exec'))
from mathutils import Vector
me = cl.data
V = np.array([v.co for v in me.vertices]); Mw = np.array(cl.matrix_world); Vw = V @ Mw[:3, :3].T + Mw[:3, 3]
FN = np.array([p.normal for p in me.polygons]) @ Mw[:3, :3].T
FC = np.array([p.center for p in me.polygons]) @ Mw[:3, :3].T + Mw[:3, 3]
facing = ((FC - cam.pos) * FN).sum(1) < 0
E = np.array([e.vertices[:] for e in me.edges])
ef = {}
for p in me.polygons:
    for k in p.edge_keys:
        ef.setdefault(k, []).append(p.index)
sil = []
for (a, b), fs in ef.items():
    if len(fs) == 2 and facing[fs[0]] != facing[fs[1]]:
        sil.append((a, b, fs[0] if facing[fs[0]] else fs[1]))
Mi = np.array(cl.matrix_world.inverted())
o_loc = Vector(Mi[:3, :3] @ cam.pos + Mi[:3, 3])
pts = []
for a, b, ff in sil:
    m = (Vw[a] + Vw[b]) / 2
    d = m - cam.pos; dist = np.linalg.norm(d); d /= dist
    h, loc, nrm, fi = cl.ray_cast(o_loc, Vector(Mi[:3, :3] @ d))
    if not h:
        continue
    lw = np.array(cl.matrix_world @ loc)
    if np.linalg.norm(lw - cam.pos) < dist - 25.0:          # something of the cloud in front of it
        continue
    u, v, _ = cam.px(m[None]); u, v = float(u[0]), float(v[0])
    n = FN[ff]
    ns = np.array([n @ cam.right, -(n @ cam.up)]); ns /= max(np.linalg.norm(ns), 1e-9)
    q = (u + ns[0] * 2.5 * CL_BAND, v + ns[1] * 2.5 * CL_BAND)
    dd = Mi[:3, :3] @ cam.ray(*q)
    h2 = cl.ray_cast(o_loc, Vector(dd))[0]
    pts.append(dict(u=round(u, 1), v=round(v, 1), nx=round(float(ns[0]), 3), ny=round(float(ns[1]), 3), kind='inner' if h2 else 'outer'))
pts.sort(key=lambda p: (round(p['v'] / 24), p['u']))
out = {}
for kind in ('inner', 'outer'):
    P = [p for p in pts if p['kind'] == kind]
    # one sample per 24 px cell, so long edges do not dominate
    seen, S = set(), []
    for p in P:
        c = (int(p['u'] // 24), int(p['v'] // 24))
        if c in seen:
            continue
        seen.add(c); S.append(p)
    out[kind] = S
print('SIL', {k: len(v) for k, v in out.items()}, 'of', len(pts))
json.dump(out, open(K.PROOF + '/renders/kf02_silhouettes_v41.json', 'w'))
