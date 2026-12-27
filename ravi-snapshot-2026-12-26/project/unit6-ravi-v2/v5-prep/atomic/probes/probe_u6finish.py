"""U6-finish read-only probe of s2 (no save): what B13 (arrow_world_baked) and B11 (b11_drum_world) assume."""
import sys, os, json
from pathlib import Path
A = Path('/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/atomic')
sys.path[:0] = [str(A), '/home/hatch/workspace/projects/section-zero-blender/kit']
import bpy, numpy as np
import bpy_tracks as T
import arrows as KIT
out = {}
names = [o.name for o in bpy.data.objects]
g = KIT.baked_groups(names)
fr = T.frames()
C, Q, F = T.cam_track(fr)
out['frames'] = [int(fr[0]), int(fr[-1]), len(fr)]
out['F'] = F
ar = {}
for k, (h, sh) in g.items():
    o = bpy.data.objects[h]
    ar[k] = dict(head=h, shafts=sh, parent=o.parent.name if o.parent else None, rot=o.rotation_mode,
                 cons=len(o.constraints), anim=bool(o.animation_data and o.animation_data.action),
                 shaft_rot=[bpy.data.objects[s].rotation_mode for s in sh][:3],
                 shaft_parent=[(bpy.data.objects[s].parent.name if bpy.data.objects[s].parent else None) for s in sh][:3])
out['arrows'] = ar
out['n_arrows'] = len(g)
# drums
parts = [o for o in bpy.data.objects if o.name.startswith(('Drum 1 ', 'Drum 2 ', 'Drum 3 '))]
out['drum_parts'] = len(parts)
out['drum_parent'] = sorted({o.parent.name if o.parent else '-' for o in parts})
out['drum_rot'] = sorted({o.rotation_mode for o in parts})
out['drum_cons'] = sum(len(o.constraints) for o in parts)
out['boatness_end'] = 'Boatness end' in bpy.data.objects
def qmul(a, b):
    w1, x1, y1, z1 = a.T; w2, x2, y2, z2 = b.T
    return np.stack([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2], 1)
def qconj(q): return q * np.array([1, -1, -1, -1])
def qrot(q, v):
    p = np.concatenate([np.zeros((len(v), 1)), v], 1); return qmul(qmul(q, p), qconj(q))[:, 1:]
moved = np.r_[False, (np.abs(np.diff(C, axis=0)).max(1) > 1e-7) | (np.abs(np.diff(Q, axis=0)).max(1) > 1e-7)]
still = {}
for o in parts:
    n = o.name
    if not n.endswith(('rim', 'housing', 'well', 'lamp')): continue
    tr = T.read_all(T.ob(n), fr); vis = T.visible(tr)
    if not vis.any(): continue
    rel = qrot(qconj(Q), tr['location'] - C)   # camera-relative position
    idx = np.flatnonzero(vis)
    dev = np.abs(rel[vis] - np.median(rel[vis], 0)).max(1)
    bad = idx[dev > 1e-6]
    still[n] = dict(vis=[int(fr[idx[0]]), int(fr[idx[-1]])], camrel_ptp=float(np.ptp(rel[vis], 0).max()),
                    depth_med=float(-np.median(rel[vis][:, 2])), n_off=int(len(bad)),
                    off_frames=[int(fr[i]) for i in bad[:12]], off_all_moving=bool(all(moved[i] or (i+1 < len(fr) and moved[i+1]) for i in bad)),
                    scale_ptp=float(np.ptp(tr['scale'][vis], 0).max()))
out['drum_still'] = still
mv = np.flatnonzero(moved)
runs = []
for i in mv:
    if runs and i == runs[-1][1] + 1: runs[-1][1] = i
    else: runs.append([i, i])
out['camera_move_runs'] = [[int(fr[a]), int(fr[b])] for a, b in runs]
print('PROBE ' + json.dumps(out))
Path(__file__).with_suffix('.json').write_text(json.dumps(out, indent=1))
