import sys
sys.path.insert(0, 'kit'); sys.path.insert(0, 'unit2-build')
src = open('unit2-build/scratch/rev-u2-flight-apex/probe.py').read().split("# FIX1 evaluated")[0]
exec(src)
import motion as MOT
yacht_sub = [n for n in lay if n == 'Rank | yacht' or lay[n].get('parent') == 'Rank | yacht']
ybox = np.array([project([world(n, 1577)[:3, 3]], 1577)[0] for n in yacht_sub])
print('ybox x', ybox[:, 0].min(), ybox[:, 0].max(), 'y', ybox[:, 1].min(), ybox[:, 1].max(),
      'box top-70', ybox[:, 1].min() - 70)

def depth(p, f):
    M = world(camd['object'], f); R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
    return -((np.asarray(p, float) - M[:3, 3]) @ R)[2]

p1 = world('Rank | galleon', 1577)[:3, 3]
p0old = np.array([-2.3, 0.04, 0.22])
for d in [0.35, 0.45, 0.55, 0.65, 0.8, 1.0]:
    q0 = p0old + np.array([0, -d, 0.])
    for g in [0.0145, 0.017, 0.019, 0.021, 0.024, 0.028]:
        i = np.arange(17); t = i / 16
        pts = (q0[None, :] * (1 - t)[:, None] + p1[None, :] * t[:, None]
               + (0.5 * g * i * (16 - i))[:, None] * np.array([0, 1, 0.3])[None, :])
        xy = np.array([project([pts[k]], 1561 + k)[0] for k in range(17)])
        apex = int(xy[:, 1].argmin()); rise = xy[0, 1] - xy[:, 1].min()
        sc = np.array(MOT.grow_profile(16, apex))
        dep = np.array([depth(pts[k], 1561 + k) for k in range(17)])
        top = xy[:, 1] - 197 * sc * (depth(p1, 1577) / dep)
        gal = xy[:16]
        cross = gal[(gal[:, 0] >= ybox[:, 0].min() - 70) & (gal[:, 0] <= ybox[:, 0].max() + 70)]
        clear = (ybox[:, 1].min() - 70 - cross[:, 1].max()) if len(cross) else None
        print('dy %.2f g %.4f launch_y %.0f rise %.0f apex_i %d min_top %.1f clear %s'
              % (-d, g, xy[0, 1], rise, apex, top.min(),
                 None if clear is None else round(clear, 1)))
