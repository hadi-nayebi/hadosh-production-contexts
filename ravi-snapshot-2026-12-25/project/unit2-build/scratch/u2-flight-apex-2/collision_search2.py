import sys
sys.path.insert(0, 'kit'); sys.path.insert(0, 'unit2-build')
src = open('unit2-build/scratch/rev-u2-flight-apex/probe.py').read().split("# FIX1 evaluated")[0]
exec(src)
import motion as MOT

class V:
    def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
    def lerp(s, o, t): return V(s.x + (o.x - s.x) * t, s.y + (o.y - s.y) * t, s.z + (o.z - s.z) * t)
    def __add__(s, o): return V(s.x + o.x, s.y + o.y, s.z + o.z)
    def __mul__(s, k): return V(s.x * k, s.y * k, s.z * k)
    __rmul__ = __mul__

yacht_sub = [n for n in lay if n == 'Rank | yacht' or lay[n].get('parent') == 'Rank | yacht']
ybox = np.array([project([world(n, 1577)[:3, 3]], 1577)[0] for n in yacht_sub])

def depth(p, f):
    M = world(camd['object'], f); R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
    return -((np.asarray(p, float) - M[:3, 3]) @ R)[2]

p1 = world('Rank | galleon', 1577)[:3, 3]
best = []
for ox in np.arange(-3.4, -1.9, 0.1):
    for oy in np.arange(-0.7, 0.06, 0.05):
        for oz in (0.05, 0.22, 0.45):
            q0 = np.array([ox, oy, oz])
            s = MOT.solve_arc(V(*q0), V(*p1), 16, V(0, 1, 0.3),
                              lambda p, i: tuple(project([[p.x, p.y, p.z]], 1561 + i)[0]),
                              g_step=0.0005, min_above_land_px=25)
            pts = np.array([[p.x, p.y, p.z] for p in s['pts']])
            xy = np.array([project([pts[k]], 1561 + k)[0] for k in range(17)])
            sc = np.array(MOT.grow_profile(16, s['apex_i']))
            dep = np.array([depth(pts[k], 1561 + k) for k in range(17)])
            top = xy[:, 1] - 197 * sc * (depth(p1, 1577) / dep)
            gal = xy[:16]
            cross = gal[(gal[:, 0] >= ybox[:, 0].min() - 70) & (gal[:, 0] <= ybox[:, 0].max() + 70)]
            clear = (ybox[:, 1].min() - 70 - cross[:, 1].max()) if len(cross) else 999
            if s['rise_px'] >= 80 and top.min() >= 6:
                best.append((clear, round(float(ox), 2), round(float(oy), 2), oz,
                             round(s['g'], 4), s['apex_i'], round(s['rise_px'], 1),
                             round(float(top.min()), 1), xy[0].round(0)))
best.sort(reverse=True)
print('feasible rise+top:', len(best))
for b in best[:15]:
    print(b)
