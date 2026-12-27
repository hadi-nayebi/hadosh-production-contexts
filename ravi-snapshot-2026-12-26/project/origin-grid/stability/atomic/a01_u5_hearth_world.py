"""Atomic A01 (Unit 5): 'Distant | hearth' + '| heart' spheres where they mark the DISTANT ORIGIN.
Semantic anchor (U5-apply fix, Dec 24 16:15) = the COMMON REAR of the 13 arrows: memory.py:182 draws every
'Shaft | <boat>' from `rear` and puts the hearth at the projection of `rear` ("the rear end projects through the
visible amber contact"). Measured in the v7 base: all 13 shaft origins coincide (spread 0) at the local origin O
until t 27.9 s, then slide to FAR by t 33.0 s (ends exactly at FARw). So the hearth sits on that world point,
read from the scene's own shafts every frame (no camera). The first version anchored FAR for the whole span,
1.02 u from where the arrows start for t 6-28 s; the ray fit (meets O) exposed it.
Span = the memory part (base t < 33 s, memory.py:232-236). From t >= 33 s the same two objects are the
joint light() of direction.py and belong to A03 (anchored on the A02 world joint), so A01 never touches them.
World radius: one constant per object, = old median on-screen radius (px) x median camera depth of FAR / F,
so it reads the same size at the typical camera distance and then shows real perspective.
The old least-squares ray fit is kept ONLY as a cross-check: its distance to FAR is printed, never used.
Asserts every visible frame: location == common rear (1e-6), rear spread <= 0.005 u, scale constant, camera-relative position NOT constant.
Run: blender -b <v7 base>.blend -t 2 -P a01_u5_hearth_world.py
(saves in place only after every assert passes; set A_OUT to save elsewhere)."""
import bpy, numpy as np, os, sys, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u5_world as uw

sc = bpy.context.scene; cam = sc.camera
NAMES = ['Distant | hearth', 'Distant | hearth | heart']
T_SPLIT = 33.0                                             # direction.shot/vectors take over at t >= 33
frames_all = [f for f in range(sc.frame_start, sc.frame_end + 1) if uw.t_of(f) < T_SPLIT]
P = np.array(uw.FARw)
rep = {'FARw': P.round(6).tolist()}
SHAFTS = [bpy.data.objects['Shaft | ' + k] for k in uw.g.names]
REAR, REAR_SPREAD = {}, {}
for f in frames_all:                                       # scene geometry: where the 13 arrows start
    sc.frame_set(f)
    Q = np.array([s.matrix_world.translation for s in SHAFTS])
    REAR[f] = np.median(Q, axis=0); REAR_SPREAD[f] = float(np.ptp(Q, axis=0).max())
rep['rear_spread_max'] = max(REAR_SPREAD.values()); rep['rear_spread_worst_frame'] = max(REAR_SPREAD, key=REAR_SPREAD.get)
assert rep['rear_spread_max'] <= 0.005, ('13 shafts do not share one rear point', rep['rear_spread_max'])
rep['rear_first_last'] = [REAR[frames_all[0]].round(6).tolist(), REAR[frames_all[-1]].round(6).tolist()]
rep['rear_end_to_FAR'] = float(np.linalg.norm(REAR[frames_all[-1]] - P))
for n in NAMES:
    o = bpy.data.objects.get(n); assert o, n
    frames, rays_c, rays_d, px, dep = [], [], [], [], []
    for f in frames_all:
        sc.frame_set(f)
        if not uw.visible(o): continue
        c = np.array(cam.matrix_world.translation); p = np.array(o.matrix_world.translation)
        d = p - c; rays_c.append(c); rays_d.append(d / np.linalg.norm(d)); frames.append(f)
        px.append(o.scale[0] * uw.F_PX / uw.depth(cam, p))   # old on-screen radius in pixels
        dep.append(uw.depth(cam, REAR[f]))
    assert len(frames) > 2, (n, len(frames))
    # cross-check only: where the old pin's camera rays meet
    A = np.zeros((3, 3)); b = np.zeros(3)
    for c, d in zip(rays_c, rays_d):
        M = np.eye(3) - np.outer(d, d); A += M; b += M @ c
    cond = float(np.linalg.cond(A))
    ray_pt = np.linalg.solve(A, b) if cond < 1e8 else None
    ray_vs_far = float(np.linalg.norm(ray_pt - P)) if ray_pt is not None else None
    ray_vs_O = float(np.linalg.norm(ray_pt - np.array(uw.Ow))) if ray_pt is not None else None
    assert min(dep) > 0, f'{n}: rear behind the camera on some visible frame'
    px_med, dep_med = statistics.median(px), statistics.median(dep)
    R = px_med * dep_med / uw.F_PX                            # fixed world radius
    for f in frames:
        o.location = REAR[f]; o.scale = (R, R, R)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    # hidden keys around the visible run (bake zero rows) are left as they are.
    camrel = []
    for f in frames:                                          # EVERY visible frame
        sc.frame_set(f)
        assert np.allclose(o.matrix_world.translation, REAR[f], atol=1e-6), (n, f, 'not at the common rear')
        assert abs(o.scale[0] - R) < 1e-9, (n, f, 'radius not constant')
        camrel.append(np.array(uw.cam_space(cam, REAR[f])))
    spread = float(np.ptp(np.array(camrel), axis=0).max())
    assert spread > 1e-4, f'{n}: camera-relative position constant (spread {spread:.2e}): camera static over span'
    px_new = [R * uw.F_PX / d for d in dep]
    rep[n] = dict(frames=[frames[0], frames[-1], len(frames)], world_radius=R, old_px_median=px_med,
                  old_px_range=[min(px), max(px)], new_px_range=[min(px_new), max(px_new)],
                  far_depth_median=dep_med, ray_fit_cond=cond,
                  ray_fit_point=None if ray_pt is None else ray_pt.round(6).tolist(),
                  ray_fit_distance_to_FAR=ray_vs_far, ray_fit_distance_to_O=ray_vs_O, camrel_spread=spread)
uw.report('A01 REPORT', rep)
out = os.getenv('A_OUT') or bpy.data.filepath
bpy.ops.wm.save_as_mainfile(filepath=out)
print('A01 SAVED', out)
