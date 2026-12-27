"""Mock test for print_world_core (A09 / C4-photos). Plain python, no bpy.
Synthetic moving camera; checks the exact properties the bpy scripts assert."""
import numpy as np, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import print_world_core as pw

F = 1280 * 35 / 36
def cam(t):
    """Camera dollies in and pans 20 deg over t in [0,1]; still for t>=0.5 (main key region)."""
    u = min(t, 0.5) / 0.5
    a = np.radians(20 * (1 - u)); M = np.eye(4)
    M[:3, :3] = [[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]
    M[:3, 3] = [0.3 * (1 - u), 0.2, 6 - 2 * u]; return M
def rel(depth, px=(160, 102), size=0.4, grow=1.0, slide=0.0):
    """Camera-relative print pose (screen-pinned), like exposure.py / stage.screen()."""
    M = np.eye(4); M[:3, :3] *= size * grow
    M[:3, 3] = [(px[0] - 640) / F * depth, (360 - px[1] + slide) / F * depth, -depth]; return M

ok = 0
fr = np.linspace(0, 1, 61); cams = [cam(t) for t in fr]
iref = 45; Cref = cams[iref]; eye = Cref[:3, 3]

# 1) Unit 3/4 style: constant camera-relative print (parented to camera at depth 4)
old = [c @ rel(4) for c in cams]
assert pw.rides_camera(cams, old); ok += 1
new = [pw.frozen(Cref, c, o) for c, o in zip(cams, old)]
pw.check_world_constant(new); ok += 1
assert not pw.rides_camera(cams, new); ok += 1
p_old, _ = pw.project(Cref, old[iref][:3, 3], F); p_new, _ = pw.project(Cref, new[iref][:3, 3], F)
assert np.abs(p_old - p_new).max() < 1e-9; ok += 1
ch = pw.changed_frames(range(61), cams, Cref, [True] * 61)
assert ch == list(range(0, 30)), ch; ok += 1   # camera still from t=0.5 (frame 30) on: those frames identical

# 2) depth push keeps every pixel at f_ref, never moves closer
s, why = pw.surface_scale([1.8, 2.1, None, 1.9], 1.0, 0.01)
assert abs(s - 1.8 * 0.99) < 1e-12, s; ok += 1
pushed = pw.scale_about(new[iref], eye, s)
corner = np.array([0.5, 0.5, 0, 1.0])
a, za = pw.project(Cref, (new[iref] @ corner)[:3], F); b, zb = pw.project(Cref, (pushed @ corner)[:3], F)
assert np.abs(a - b).max() < 1e-9 and abs(zb / za - s) < 1e-9; ok += 1
assert pw.surface_scale([0.7, 0.9], 1.0)[0] == 1.0; ok += 1          # surface in front: keep depth
assert pw.surface_scale([None, float('inf')], 1.0)[0] == 1.0; ok += 1  # no surface: keep depth

# 3) Unit 5 style: authored grow + slide relative to the camera, camera moving meanwhile
olds5 = [c @ rel(43, (640, 360), 1.0, grow=min(1, t / 0.3) + 1e-3, slide=97 * max(0, t - 0.8) / 0.2) for c, t in zip(cams, fr)]
new5 = [pw.frozen(Cref, c, o) for c, o in zip(cams, olds5)]
# authored-still frames (t 0.3..0.8, camera moving until 0.5) are world-constant
still = [i for i, t in enumerate(fr) if 0.31 <= t <= 0.79]
pw.check_world_constant([new5[i] for i in still]); ok += 1
assert not pw.rides_camera(cams[:30], new5[:30]); ok += 1
# where the camera equals Cref the new pose equals the old exactly (picture identical)
for i in range(30, 61): assert np.abs(new5[i] - olds5[i]).max() < 1e-9
ok += 1
# underline at depth 1.10 pushed onto the print face (0.995 x 43): same pixels at f_ref, stays on the print later
line_old = [c @ rel(1.10, (640, 400), 0.01) for c in cams]
sl = 0.995 * 43 / 1.10
line_new = [pw.scale_about(pw.frozen(Cref, c, o), eye, sl) for c, o in zip(cams, line_old)]
a, _ = pw.project(Cref, line_old[iref][:3, 3], F); b, zb = pw.project(Cref, line_new[iref][:3, 3], F)
assert np.abs(a - b).max() < 1e-9 and abs(zb - 0.995 * 43) < 1e-9; ok += 1
# when the camera moves (frame 0), underline and print keep their relative screen offset (both at ~print depth)
u0, _ = pw.project(cams[0], line_new[0][:3, 3], F); p0, _ = pw.project(cams[0], new5[0][:3, 3], F)
ur, _ = pw.project(Cref, line_new[iref][:3, 3], F); prf, _ = pw.project(Cref, new5[iref][:3, 3], F)
drift = np.abs((u0 - p0) - (ur - prf)).max()
assert drift < 2.0, drift; ok += 1     # < 2 px drift; the unpushed underline would slide off the print
unp, _ = pw.project(cams[0], pw.frozen(Cref, cams[0], line_old[0])[:3, 3], F)
assert np.abs((unp - p0) - (ur - prf)).max() > 10 * max(drift, 0.1); ok += 1

# 4) still camera across the whole window: nothing changes, no render needed
cs = [cam(0.9)] * 20
assert pw.changed_frames(range(20), cs, cs[5], [True] * 20) == []; ok += 1
assert pw.runs([1, 2, 3, 7, 8, 10]) == [(1, 3), (7, 8), (10, 10)]; ok += 1
print(f'PASS {ok}/17 cases')
