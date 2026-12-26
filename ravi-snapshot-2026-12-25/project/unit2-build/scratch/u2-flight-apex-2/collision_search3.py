import sys
sys.path.insert(0, 'kit'); sys.path.insert(0, 'unit2-build')
src = open('unit2-build/scratch/rev-u2-flight-apex/probe.py').read().split("# FIX1 evaluated")[0]
exec(src)
import motion as MOT
yacht_sub = [n for n in lay if n == 'Rank | yacht' or lay[n].get('parent') == 'Rank | yacht']
ybox = np.array([project([world(n, 1577)[:3, 3]], 1577)[0] for n in yacht_sub])

def depth(p, f):
    M = world(camd['object'], f); R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
    return -((np.asarray(p, float) - M[:3, 3]) @ R)[2]

p1 = world('Rank | galleon', 1577)[:3, 3]
best = []
for oy in np.arange(-0.8, 0.06, 0.05):
    for oz in np.arange(0.0, 1.21, 0.1):
        q0 = np.array([-2.3, oy, oz])
        for g in np.arange(0.010, 0.031, 0.001):
            i = np.arange(17); t = i / 16
            pts = (q0[None, :] * (1 - t)[:, None] + p1[None, :] * t[:, None]
                   + (0.5 * g * i * (16 - i))[:, None] * np.array([0, 1, 0.3])[None, :])
            xy = np.array([project([pts[k]], 1561 + k)[0] for k in range(17)])
            apex = int(xy[:, 1].argmin()); rise = xy[0, 1] - xy[:, 1].min()
            if rise < 80 or not (0 < apex < 16):
                continue
            sc = np.array(MOT.grow_profile(16, apex))
            dep = np.array([depth(pts[k], 1561 + k) for k in range(17)])
            top = xy[:, 1] - 197 * sc * (depth(p1, 1577) / dep)
            if top.min() < 6:
                continue
            gal = xy[:16]
            cross = gal[(gal[:, 0] >= ybox[:, 0].min() - 70) & (gal[:, 0] <= ybox[:, 0].max() + 70)]
            clear = (ybox[:, 1].min() - 70 - cross[:, 1].max()) if len(cross) else 999
            best.append((round(float(clear), 1), round(float(oy), 2), round(float(oz), 2),
                         round(float(g), 3), apex, round(float(rise), 1),
                         round(float(top.min()), 1), xy[0].round(0).tolist()))
best.sort(reverse=True)
print('feasible rise+top:', len(best))
for b in best[:12]:
    print(b)
