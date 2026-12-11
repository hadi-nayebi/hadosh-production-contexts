# J0041 (99156251): place the three atlas boats in the tilt world so that, at the END pose (still 40 == old still 76),
# each 3D boat covers the old final view's box (bottom-centre + width), stands on the tray floor (z = ZF), and faces the
# camera at the atlas rig's azimuth (camera (2.4,-7.4) from the boat), i.e. the end frame reads like the approved sprites.
# Writes work/boats/place-<boat>.json and work/boats/jobs-<boat>.json (41 poses, border boxes for boat + shadow).
import sys, json, math, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/plans/jobs/J0041-tilt16b')
from tiltcam16b import *
ZF = 0.1008                                   # tray inner floor height (innermost tray verts, scaled tray)
OLD = {'canoe': (328, 421, 129, 51), 'galleon': (913, 320, 155, 152),   # hull-only boxes inside cer-camera-*-76 (sprite rows above its baked shadow/pin)
       'yacht': (616.392, 410.394, 143.02, 62.161)}
VERTS = {'canoe': 'canoe', 'galleon': 'galleon', 'yacht': 'yachtv'}
LIFT = 0.45                                   # display clearance of the atlas boats over their shadow (J0014: 0.45 atlas BU)
PHI_A = math.atan2(-7.4, 2.4)
ps = json.load(open('poses.json'))['p']; KE = K_of(ps[-1])
LD = np.array([8.0, -10.0]); LD /= np.linalg.norm(LD); KT = 0.28
def world(V, x, y, s):
    r = np.array(KE['E'][:2]) - np.array([x, y]); yaw = math.atan2(r[1], r[0]) - PHI_A
    c, si = math.cos(yaw), math.sin(yaw)
    W = V * s; W = np.c_[W[:, 0] * c - W[:, 1] * si, W[:, 0] * si + W[:, 1] * c, W[:, 2]]
    return W + np.array([x, y, ZF + (LIFT - 0.16) * s]), yaw
def box(K, W):
    q = proj(K, W); return q.min(0), q.max(0)
for b, (bx, by, bw, bh) in OLD.items():
    V = np.load(f'work/boats/{VERTS[b]}-verts.npy')
    def res(z):
        W, _ = world(V, *z); lo, hi = box(KE, W)
        return [(lo[0] + hi[0]) / 2 - (bx + bw / 2), hi[1] - (by + bh), (hi[0] - lo[0]) - bw]
    # start: back-project the box bottom-centre to the floor
    t = ray_table(KE, np.array([bx + bw / 2]), np.array([by + bh - 10]))[0]
    sol = least_squares(res, [t[0], t[1], 0.06]); x, y, s = sol.x; W, yaw = world(V, x, y, s); lo, hi = box(KE, W)
    pl = dict(x=float(x), y=float(y), z=float(ZF + (LIFT - 0.16) * s), zf=ZF, yaw=float(yaw), s=float(s), sun_angle_deg=8)
    json.dump(pl, open(f'work/boats/place-{b}.json', 'w'), indent=1)
    print(b, 'place', {k: round(v, 4) for k, v in pl.items()}, 'end box', lo.round(1), (hi - lo).round(1), 'old', (bx, by, bw, bh), 'h', round(hi[1] - lo[1], 1), 'res', np.round(sol.fun, 3))
    jobs = []
    for j, p in enumerate(ps):
        K = K_of(p); lo, hi = box(K, W)
        Ws = np.c_[W[:, :2] + (W[:, 2:3] - ZF) * KT * LD[None], np.full(len(W), ZF)]   # shadow footprint (sun throw)
        sl, sh = box(K, np.r_[Ws, W[W[:, 2] < ZF + 0.02]])
        pad, sp = 6, 6 + 0.06 * s * K['F'] / max(1e-6, 1)  # shadow blur margin
        sp = 14
        jobs.append(dict(name=f'{b}-{j:02d}', p=p, eye=K['E'].tolist(), pitch=K['th'], F=K['F'], u0=K['u0'], v0=K['v0'],
                         mesh_box=[*lo.tolist(), *hi.tolist()],
                         border=[lo[0] - pad, lo[1] - pad, hi[0] + pad, hi[1] + pad],
                         border_sh=[min(sl[0], lo[0]) - sp, min(sl[1], hi[1] - 10) - sp, max(sh[0], hi[0]) + sp, max(sh[1], hi[1]) + sp]))
    json.dump(jobs, open(f'work/boats/jobs-{b}.json', 'w'), indent=1)
    print('   p=0 box', np.round(jobs[0]['mesh_box'], 1), ' p=.5 box', np.round(jobs[20]['mesh_box'], 1))
