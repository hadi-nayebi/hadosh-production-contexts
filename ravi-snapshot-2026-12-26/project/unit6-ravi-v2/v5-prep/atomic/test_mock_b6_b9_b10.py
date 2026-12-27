"""Mock bpy harness (reuses the A04-A07 mock classes): Unit 6-like objects, camera STILL f1-40 then
MOVING (orbit 30 deg) f41-120. Lens-pinned label with a grow arc during the still part, lens-pinned leader,
screen-derived heads, a vessel-anchored label (must defer). Checks camera independence after the edits."""
import sys, os, types, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.abspath(os.path.join(HERE, '../../../origin-grid/stability/atomic'))
sys.path[:0] = [HERE, A]
src = open(os.path.join(A, 'test_mock_a04_a06_a07.py')).read().split('fr = np.arange')[0]
exec(src)                                     # FC/KP/Obj/key/bpy/mathutils mocks
fr = np.arange(1, 121); objs = {}
cam = Obj('Camera', 'CAMERA'); cam.data = types.SimpleNamespace(lens=35, sensor_width=36, sensor_fit='AUTO')
sc = types.SimpleNamespace(frame_start=1, frame_end=120, camera=cam, render=types.SimpleNamespace(resolution_x=1280, resolution_y=720))
bpy.context = types.SimpleNamespace(scene=sc); bpy.data = types.SimpleNamespace(objects=objs)
F = 1280 * 35 / 36
ang = np.radians(np.r_[np.zeros(40), np.linspace(0, 30, 80)])
cq = np.stack([np.cos(ang / 2), 0 * ang, np.sin(ang / 2), 0 * ang], 1)
cpos = np.stack([5 * np.sin(ang), 0.3 + 0 * ang, 5 * np.cos(ang)], 1)
key(cam, 'location', fr, cpos); key(cam, 'rotation_quaternion', fr, cq)
def pinned(p, i, z, dpx=(0, 0)):
    L, U, B = G.cam_basis(cq[i]); px = G.project(cpos[i], cq[i], p, F) + dpx
    return cpos[i] + (L * (px[0] - 640) / F + U * (360 - px[1]) / F - B) * z
def add(o): objs[o.name] = o; return o
root = np.array([-1.0, 0, 0]); pins = {}
for k, pin in (('houseboat', [0.6, 0.4, 0.2]), ('cutter', [0.5, -0.5, -0.1])):
    pin_t = np.array(pin) + np.outer(np.linspace(0, .1, len(fr)), [0, 1, 0]); pins[k] = pin_t
    H, S, P = add(Obj('Head | ' + k)), add(Obj('Shaft | ' + k)), add(Obj('Pin | ' + k))
    hl, keep = .05, .02; hloc, hq, sq, ss = [], [], [], []
    for i in range(len(fr)):
        bad = G.unit(pin_t[i] - pinned(root, i, np.linalg.norm(pin_t[i] - cpos[i])))
        cap = pin_t[i] - bad * keep; neck = cap - bad * hl; se = neck + bad * hl * .02
        hloc.append(neck); hq.append(G.track_quat_z_y(bad)); sq.append(G.track_quat_z_y(se - root)); ss.append([.01, .01, np.linalg.norm(se - root)])
    key(H, 'location', fr, hloc); key(H, 'rotation_quaternion', fr, hq); H.scale = [.02, .02, hl]
    key(S, 'rotation_quaternion', fr, sq); key(S, 'scale', fr, ss); S.location = list(root)
    key(P, 'location', fr, pin_t); P.scale = [.03] * 3
# label: fixed pixel offset from the pin, grows f5-20 along an arc (camera still), settled after
lab = add(Obj('ID houseboat')); g = np.clip((fr - 5) / 15, 0, 1)
arc = np.stack([-80 * (1 - g), -40 * np.sin(np.pi * g)], 1)
key(lab, 'location', fr, [pinned(pins['houseboat'][i], i, .83, np.array([120, -60]) + arc[i]) for i in range(len(fr))])
key(lab, 'rotation_quaternion', fr, cq); key(lab, 'scale', fr, np.outer(np.maximum(g, .03) * .002, [1, 1, 1]))
# leader: pin pixel -> label pixel, lens-pinned at 1.10
ld = add(Obj('ID houseboat • leader')); a0 = [pinned(pins['houseboat'][i], i, 1.10, (10, 6)) for i in range(len(fr))]
a1 = [pinned(pins['houseboat'][i], i, 1.10, np.array([60, -60]) + arc[i]) for i in range(len(fr))]
key(ld, 'location', fr, a0); key(ld, 'rotation_quaternion', fr, [G.track_quat_z_y(b - a) for a, b in zip(a0, a1)])
key(ld, 'scale', fr, [[.0006, .0006, np.linalg.norm(b - a)] for a, b in zip(a0, a1)])
# vessel rim lens-pinned + its Role label -> must defer
rim = add(Obj('houseboat | rim')); key(rim, 'location', fr, [pinned(np.array([0, 0, 0]), i, 1.4, (100, 0)) for i in range(len(fr))])
role = add(Obj('Role houseboat')); key(role, 'location', fr, [pinned(np.array([0, 0, 0]), i, .83, (100, 100)) for i in range(len(fr))])
key(role, 'rotation_quaternion', fr, cq); role.scale = [.002] * 3
import bpy_tracks as T
from pathlib import Path
import b6_u6_heads_world_dir as b6, b9_u6_labels_world_anchor as b9, b10_u6_lines_world_rods as b10
for m in (T, b6, b9, b10): pass
T.REPORTS = Path('/tmp/b-mock-reports')
r6 = b6.run(); r9 = b9.run(); r10 = b10.run()
off = T.read(lab, 'location', fr) - pins['houseboat']
print('label offset ptp moving f41-120:', np.ptp(off[40:], 0).max())
st = T.read(ld, 'location', fr) - pins['houseboat']; print('leader start offset ptp moving:', np.ptp(st[40:], 0).max())
print('label grow arc kept (still part) px span:', np.ptp(off[4:20], 0).max() > 1e-4)
assert np.ptp(off[40:], 0).max() < 1e-9 and np.ptp(st[40:], 0).max() < 1e-9
assert r9['labels']['Role houseboat']['spans'][0].get('deferred'), 'Role should defer (vessel lens-pinned)'
print('B6 rekeyed', r6['totals'], 'turn max', r6['heads']['Head | houseboat']['turn_deg_max'])
print('B9 ref span', r9['labels']['ID houseboat']['spans'][0])
print('B10', r10['lines']['ID houseboat • leader']['spans'][0])
print('MOCK PASS')
