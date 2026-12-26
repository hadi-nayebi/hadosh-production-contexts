"""C4-photos, Units 3 and 4: the B033 / B040 photograph print gets a real world spot.

Old (opening/exposure.py:35-47): the print root 'B0xx | Photograph' is PARENTED TO THE CAMERA at depth 4,
pixel box centred (160,102), so it rides the lens. New: unparented, one constant world transform built
with the camera frozen at the shot's main key f_ref (print_world_core.frozen), then pushed back along its
own pixel rays to just in front of the nearest physical surface behind it (map / bench), scaled about the
f_ref eye so every pixel at f_ref is unchanged. Size and orientation are fixed in the world; only the
authored on/off scale keys remain (multiplied by the same factor). The exposure image (J44 / v4c B040
re-exposure) is never touched: its packed bytes are hashed before and after.

Run (inside the render slot, after any other edit of the same scene):
  A_SAVE=<out>.blend blender -b <in>.blend -t 2 --python c4p_u34_print_world.py
Env: C4_REF=<frame> overrides f_ref; C4_PUSH=0 keeps the authored depth; C4_MARGIN (default 0.01).
Saves only if every assert passes; refuses to overwrite the input or an existing file.
"""
import bpy, os, sys, json, time, hashlib
import numpy as np
from mathutils import Matrix, Vector
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import print_world_core as pw

T0 = time.time()
sc = bpy.context.scene
unit = int(sc.get('unit', 0)); assert unit in (3, 4), f'scene unit {unit}: this script is for Units 3/4'
cue = {3: 'B033', 4: 'B040'}[unit]
JOB = f'C4P-U{unit}'
out = os.environ.get('A_SAVE'); assert out, 'set A_SAVE'
out = os.path.abspath(out)
assert out != os.path.abspath(bpy.data.filepath), 'refusing to overwrite the input scene'
assert not os.path.exists(out), f'refusing to overwrite existing {out}'
assert '/deliver/' not in out, 'never write into a deliver folder'

cam = sc.camera
root = bpy.data.objects.get(cue + ' | Photograph'); assert root, 'print root missing'
assert root.parent == cam, f'print root parent is {root.parent}; expected the camera (already fixed?)'
assert not root.constraints, 'print root has constraints'
mat = bpy.data.materials[cue + ' | Photograph']
def img_sha():
    im = mat.node_tree.nodes['Exposure'].image
    return im.name, hashlib.sha256(im.packed_file.data).hexdigest(), mat.get('capture_sha256')
sha_before = img_sha()
parts = [root] + list(root.children_recursive)
F = sc.render.resolution_x * cam.data.lens / cam.data.sensor_width
assert cam.data.sensor_fit in ('AUTO', 'HORIZONTAL')

# ---- visible window from the root's own scale keys (cheap fcurve reads) ----
act = root.animation_data.action if root.animation_data else None
assert act, 'print root has no keys'
paths = sorted({fc.data_path for fc in act.fcurves})
def root_scale(f):
    s = list(root.scale)
    for i in range(3):
        fc = act.fcurves.find('scale', index=i)
        if fc: s[i] = fc.evaluate(f)
    return min(abs(v) for v in s)
allf = range(sc.frame_start, sc.frame_end + 1)
vis = [f for f in allf if root_scale(f) > 1e-6]
assert vis, 'print never visible'
win = list(range(vis[0], vis[-1] + 1))

# ---- per-frame camera and old world matrices over the window ----
cams, olds = [], []
for f in win:
    sc.frame_set(f)
    cams.append(np.array(cam.matrix_world)); olds.append(np.array(root.matrix_world))
smax = max(root_scale(f) for f in win)
full = [i for i, f in enumerate(win) if root_scale(f) >= smax * (1 - 1e-6)]
# main key: the middle of the longest camera-still run among full-size frames
best = []; cur = []
for i in full:
    if cur and i == cur[-1] + 1 and pw.same_pose(cams[i], cams[cur[-1]]): cur.append(i)
    else: cur = [i]
    if len(cur) > len(best): best = list(cur)
iref = best[len(best) // 2]
if os.getenv('C4_REF'): iref = win.index(int(os.environ['C4_REF']))
fref = win[iref]; Cref = cams[iref]; eye = Cref[:3, 3]; fwd = -Cref[:3, 2]

# ---- old pixel box at f_ref (rim corners), used for the identity assert ----
rim = next(p for p in parts if p.name.startswith('Photo | rim'))
sc.frame_set(fref)
rim_w = [np.array(rim.matrix_world @ v.co) for v in rim.data.vertices]
px_old = np.array([pw.project(Cref, p, F)[0] for p in rim_w])

# ---- depth push: rays through a 7x7 grid of the print, skip the print and camera-borne objects ----
deps = bpy.context.evaluated_depsgraph_get()
def camera_borne(o):
    while o is not None:
        if o == cam or o.get('photo_surface'): return True
        o = o.parent
    return False
corner = [np.array(rim.matrix_world @ Vector(c)) for c in rim.bound_box]
ratios = []; hit_names = set()
bb = np.array(corner); c0 = bb.mean(0)
Rref = np.array(root.matrix_world)[:3, :3]; ax = Rref[:, 0] / np.linalg.norm(Rref[:, 0]); ay = Rref[:, 1] / np.linalg.norm(Rref[:, 1])
hx = max(abs((p - c0) @ ax) for p in bb); hy = max(abs((p - c0) @ ay) for p in bb)
for u in np.linspace(-1, 1, 7):
    for v in np.linspace(-1, 1, 7):
        p = c0 + ax * hx * u + ay * hy * v
        d = p - eye; dp = d @ fwd; dirn = Vector(d / np.linalg.norm(d)); o = Vector(eye) + dirn * 1e-4
        for _ in range(40):
            ok, loc, nrm, idx, hob, _m = sc.ray_cast(deps, o, dirn)
            if not ok: break
            if camera_borne(hob) or hob.hide_render or hob in parts:
                o = loc + dirn * 1e-5; continue
            ratios.append(float((np.array(loc) - eye) @ fwd) / dp); hit_names.add(hob.name); break
push = os.getenv('C4_PUSH', '1') != '0'
s, reason = pw.surface_scale(ratios, 1.0, float(os.getenv('C4_MARGIN', '0.01'))) if push else (1.0, 'C4_PUSH=0')

# ---- write: unparent, one constant world transform; scale keys x (s * world scale of the old parent chain) ----
basis_ref = np.array(root.matrix_basis)
Mref = pw.scale_about(Cref @ np.array(root.matrix_parent_inverse) @ basis_ref, eye, s)
loc, R, scl = pw.decompose(Mref)
k_world = float(np.linalg.norm((Cref @ np.array(root.matrix_parent_inverse))[:3, 0])) * s
assert all(abs(np.linalg.norm((Cref @ np.array(root.matrix_parent_inverse))[:3, j]) * s - k_world) < 1e-6 for j in range(3)), 'non-uniform parent scale'
loc_keys = [fc for fc in act.fcurves if fc.data_path in ('location', 'rotation_euler', 'rotation_quaternion', 'delta_location')]
assert not loc_keys, f'print root has location/rotation keys {[(f.data_path, f.array_index) for f in loc_keys]}: handle per frame before using this script'
root.parent = None
root.matrix_parent_inverse = Matrix.Identity(4)
root.rotation_mode = 'QUATERNION'
from mathutils import Matrix as M3
root.location = Vector(loc)
root.rotation_quaternion = M3([list(r) for r in R]).to_quaternion()
root.scale = Vector(tuple(v * k_world for v in root.scale))
for fc in act.fcurves:
    if fc.data_path == 'scale':
        for kp in fc.keyframe_points:
            kp.co[1] *= k_world; kp.handle_left[1] *= k_world; kp.handle_right[1] *= k_world
        fc.update()

# ---- asserts every window frame ----
news, keyed = [], []
for f in win:
    sc.frame_set(f); news.append(np.array(root.matrix_world)); keyed.append(np.array(root.scale) * 1.0)
wl, wr = pw.check_world_constant(news, keyed)
sc.frame_set(fref)
rim_new = [np.array(rim.matrix_world @ v.co) for v in rim.data.vertices]
px_new = np.array([pw.project(Cref, p, F)[0] for p in rim_new])
px_err = float(np.abs(px_new - px_old).max()); assert px_err <= 0.01, ('f_ref pixels moved', px_err)
moves = pw.camera_moves(cams)
if moves:
    assert not pw.rides_camera(cams, news), 'print still rides the camera'
visible = [root_scale(f) > 1e-6 for f in win]
changed = pw.changed_frames(win, cams, Cref, visible)
assert img_sha() == sha_before, 'exposure image changed (J44 / re-exposure must stay intact)'
assert root.parent is None and all(p.parent in parts for p in parts[1:]), 'print parts must stay under the root'

rep = dict(job=JOB, scene=bpy.data.filepath, out=out, cue=cue, f_ref=fref, window=[win[0], win[-1]],
           camera_moves_in_window=moves, changed_frames=pw.runs(changed), changed_count=len(changed),
           depth_scale=s, depth_reason=reason, rays_hit=len(ratios), surfaces=sorted(hit_names)[:12],
           old_depth=float((np.array(olds[iref])[:3, 3] - eye) @ fwd), new_depth=float((loc - eye) @ fwd),
           new_world_location=loc.tolist(), worst_loc_drift=wl, worst_rot_drift=wr, fref_pixel_err=px_err,
           image=sha_before[0], image_sha256=sha_before[1], seconds=round(time.time() - T0, 1),
           verdict='PASS')
if not changed:
    rep['note'] = 'camera equals the f_ref pose on every visible frame: the picture is pixel-identical, no render needed'
(HERE / 'reports').mkdir(exist_ok=True)
(HERE / 'reports' / f'{JOB}.json').write_text(json.dumps(rep, indent=1, default=float))
print(JOB, 'REPORT', json.dumps(rep, default=float))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print(JOB, 'SAVED', out)
