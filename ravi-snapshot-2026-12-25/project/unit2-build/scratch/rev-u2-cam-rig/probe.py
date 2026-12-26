"""Independent REV-U2-CAM-RIG probe: not fit_cam_rig.proof.
- Euclidean worst over object origins (builder used Chebyshev)
- dense grid on tray plane z=0.08 + z=1.2 plane, points inside frame+100 under dump cam
- camera position error (u) and rotation angle error (rad) per frame vs dump
- dolly / aim-remap value ranges + monotonicity, fine-sampled
- isolated known-bads: straight rails w/ Damped, straight+TrackTo (builder's), no remap,
  TrackTo on curved, end+0.02, aim target+0.02, dolly keys shifted +1 frame
"""
import copy, json, math, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as E, sparse_keys as S
P = lambda *a: os.path.join(ROOT, *a)
cam = json.load(open(P('unit2-build/spec/camera.json'))); rig = cam['rig']
ev = json.load(open(P('unit2-build/dump/fix1.json')))
kidx = {n: i for i, n in enumerate(ev['keys'])}
CAM = 'Camera | Wide → Tray'
idx = np.array([i for n, i in kidx.items() if n != CAM and not n.startswith('Clear plate | ')])
mw = np.memmap(P('unit2-build/dump/fix1.mw.f32'), dtype=np.float32, mode='r').reshape(2748, -1, 12)

def dump_cam(f):
    A = np.eye(4); A[:3, :] = np.asarray(mw[f-1, kidx[CAM], :], float).reshape(3, 4); return A

def proj(M, pts):
    rel = (np.linalg.inv(M) @ np.concatenate([pts, np.ones((len(pts), 1))], 1).T).T
    z = -rel[:, 2]; fpx = 35.0/36.0*1280
    return np.stack([640+fpx*rel[:, 0]/z, 360-fpx*rel[:, 1]/z], 1), z

# dense grids on two planes
gx, gy = np.meshgrid(np.linspace(-3, 3, 121), np.linspace(-3, 3, 121))
grid = np.vstack([np.stack([gx.ravel(), gy.ravel(), np.full(gx.size, z)], 1) for z in (0.08, 1.2)])

def measure(r, frames):
    worst_e = worst_g = pos_e = rot_e = 0.0; wf = gf = None; npts = 0
    for f in frames:
        A = dump_cam(f); B = E.camera_rig_matrix(dict(rig=r), f)
        if not np.isfinite(B).all():
            return dict(worst_euclid=float('inf'), frame=f)
        pts = np.stack([mw[f-1, idx, 3], mw[f-1, idx, 7], mw[f-1, idx, 11]], 1).astype(float)
        p0, z0 = proj(A, pts); p1, _ = proj(B, pts)
        ok = (z0 > 0.1) & (p0[:, 0] > -100) & (p0[:, 0] < 1380) & (p0[:, 1] > -100) & (p0[:, 1] < 820)
        npts = max(npts, int(ok.sum()))
        e = float(np.linalg.norm(p0[ok]-p1[ok], axis=1).max())
        if e > worst_e: worst_e, wf = e, f
        g0, gz = proj(A, grid); g1, _ = proj(B, grid)
        gok = (gz > 0.1) & (g0[:, 0] > -100) & (g0[:, 0] < 1380) & (g0[:, 1] > -100) & (g0[:, 1] < 820)
        ge = float(np.linalg.norm(g0[gok]-g1[gok], axis=1).max())
        if ge > worst_g: worst_g, gf = ge, f
        pos_e = max(pos_e, float(np.linalg.norm(A[:3, 3]-B[:3, 3])))
        R = A[:3, :3].T @ B[:3, :3]
        rot_e = max(rot_e, math.acos(max(-1.0, min(1.0, (np.trace(R)-1)/2))))
    return dict(worst_euclid=worst_e, frame=wf, grid_worst=worst_g, grid_frame=gf,
                pos_err_u=pos_e, rot_err_rad=rot_e, points=npts)

print('LIVE all frames:', measure(rig, range(1, 2749)))
print('LIVE static hold f60-2748 only:', measure(rig, range(60, 2749)))

def bad(label, mutate):
    r = copy.deepcopy(rig); mutate(r)
    m = measure(r, range(1, 60))
    print('KNOWN-BAD %-28s euclid %.4f px (grid %.4f) frame %s' % (label, m['worst_euclid'], m.get('grid_worst', float('nan')), m['frame']))
bad('straight rails + Damped', lambda r: r.update(camera_rail=None, aim_rail=None, aim_remap_keys=None))
bad('straight rails + TrackTo', lambda r: r.update(camera_rail=None, aim_rail=None, aim_remap_keys=None, constraint='TRACK_TO'))
bad('no aim remap', lambda r: r.update(aim_remap_keys=None))
bad('TrackTo on curved rails', lambda r: r.update(constraint='TRACK_TO'))
bad('end +0.02 x', lambda r: r.update(end=[r['end'][0]+0.02, r['end'][1], r['end'][2]]))
bad('target +0.02 x', lambda r: r.update(target=[r['target'][0]+0.02, r['target'][1], r['target'][2]]))
bad('dolly keys +1 frame', lambda r: [k.update(co=[k['co'][0]+1, k['co'][1]], hl=[k['hl'][0]+1, k['hl'][1]], hr=[k['hr'][0]+1, k['hr'][1]]) for k in r['dolly_keys']])
bad('rail mid point +0.02', lambda r: r['camera_rail'][4].update(co=[r['camera_rail'][4]['co'][0]+0.02, r['camera_rail'][4]['co'][1], r['camera_rail'][4]['co'][2]]))

# dolly / remap ranges, fine sampled incl. extrapolation behaviour of the mirror eval
fs = np.linspace(1, 2748, 200001)
dv = np.array([S.eval_fcurve(rig['dolly_keys'], float(f), 'CONSTANT') for f in fs])
print('dolly min %.9f max %.9f monotonic_nondec %s' % (dv.min(), dv.max(), bool((np.diff(dv) >= -1e-12).all())))
xs = np.linspace(0, 1, 200001)
av = np.array([S.eval_fcurve(rig['aim_remap_keys'], float(x), 'CONSTANT') for x in xs])
print('remap min %.9f max %.9f monotonic_nondec %s remap(0)=%.9f remap(1)=%.9f'
      % (av.min(), av.max(), bool((np.diff(av) >= -1e-12).all()), av[0], av[-1]))
print('remap key x monotonic:', all(rig['aim_remap_keys'][i]['co'][0] < rig['aim_remap_keys'][i+1]['co'][0] for i in range(len(rig['aim_remap_keys'])-1)))
# endpoints authoritative: rail first/last co vs start/end/look/target
print('cam rail ends == start/end:', rig['camera_rail'][0]['co'] == rig['start'], rig['camera_rail'][-1]['co'] == rig['end'])
print('aim rail ends == look/target:', rig['aim_rail'][0]['co'] == rig['look'], rig['aim_rail'][-1]['co'] == rig['target'])
# frame 1 and 59 rig pose vs dump
for f in (1, 58, 59, 60, 2748):
    A = dump_cam(f); B = E.camera_rig_matrix(cam, f)
    print('f%d pos_err %.3e rig_pos %s dump_pos %s' % (f, np.linalg.norm(A[:3,3]-B[:3,3]),
          np.round(B[:3,3],6).tolist(), np.round(A[:3,3],6).tolist()))
