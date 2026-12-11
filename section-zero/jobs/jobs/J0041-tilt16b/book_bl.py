# J0041 (99156251) own Blender script, based on Ravi's render_tilt_book.py (same model, placement, lights, scale) but
# filmed through the J0041 tilt camera K(p) pulled back into push-camera (q) coords: jobs.json carries eye/pitch/F/u0/v0.
# Run: blender -b -Y --python book_bl.py -- OUT JOBS.json [dump]     (-Y: auto-run scripts OFF)
import bpy, sys, math, json
import numpy as np
from mathutils import Vector
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/b009-assets')
from cam import pose, plane_point
args = sys.argv[sys.argv.index('--') + 1:]
out = args[0]; jobs = json.load(open(args[1])); mode = args[2] if len(args) > 2 else 'book'
BOOK_SCALE = 1.034
args = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/section-zero/assets-intake/oned/Workshop-Assets.blend')
s = bpy.context.scene
s.frame_set(47)
base = bpy.data.objects['Dictionary • articulated spine']
objs = [o for o in base.children_recursive if o.type == 'MESH']
if mode == 'dump':
    dims = {o.name: [list(o.dimensions), list(o.matrix_world.translation)] for o in s.objects if o.type == 'MESH'}
for o in s.objects:
    if o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE', 'LIGHT'):
        o.hide_render = o not in objs
rig = bpy.data.objects.new('Ravi book rig', None); s.collection.objects.link(rig)
base.animation_data_clear(); base.location = (0, 0, 0); base.rotation_euler = (0, 0, 0); base.scale = (1, 1, 1)
base.parent = rig
def verts():
    bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); sets = []
    for o in objs:
        a = o.evaluated_get(dep); p = np.empty(len(a.data.vertices) * 3, dtype='f'); a.data.vertices.foreach_get('co', p)
        m = np.asarray(a.matrix_world); sets.append(p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    return np.concatenate(sets)
def screen(cam, x):
    v = x - np.array(cam['eye']); si, cs = math.sin(cam['pitch']), math.cos(cam['pitch']); z = v[:, 1] * cs - v[:, 2] * si
    return np.array([640 + cam['f'] * v[:, 0] / z, 360 + cam['verticalShift'] - cam['f'] * (v[:, 1] * si + v[:, 2] * cs) / z]).T
# --- placement: identical to ../render_book.py ---
c0 = pose(0); u, v, goalw, yaw = 439, 474, 204, 6
rig.rotation_euler[2] = math.radians(yaw); rig.location = Vector(plane_point(c0, u, v))
for i in range(6):
    arr = verts(); pp = screen(c0, arr); l, t = pp.min(axis=0); r, b = pp.max(axis=0)
    rig.scale *= goalw / (r - l)
    rig.location += Vector(plane_point(c0, u, v)) - Vector(plane_point(c0, (l + r) / 2, b))
    rig.location.z -= float(arr[:, 2].min())
bpy.context.view_layer.update(); ground = rig.location.copy()
s.frame_set(1)
vtx = verts(); center = (vtx.min(axis=0) + vtx.max(axis=0)) / 2
rig.location.x += (62.591 - 698) / 181 - center[0] - 0.177
rig.location.y += (366 - 256.439) / 181 - center[1] + 0.785
bpy.context.view_layer.update()
# --- the push's constant book scale, applied physically about the table point under screen (0,0) at pose 55
#     (pose 55 is near-orthographic, d=1800, so this equals a screen scale about (0,0); the book stays on the table) ---
ztop = float(verts()[:, 2].max())
P = Vector(plane_point(pose(55), 0, 0, 0))
rig.location = P + (rig.location - P) * BOOK_SCALE; rig.scale = rig.scale * BOOK_SCALE
bpy.context.view_layer.update()
if mode == 'dump':
    x = verts(); np.save(f'{out}/book_world_verts.npy', x)
    json.dump({'dims': dims, 'ztop_unscaled': ztop, 'pivot': list(P), 'zmin': float(x[:, 2].min()), 'zmax': float(x[:, 2].max()),
               'pose55_bounds': screen(pose(55), x).min(axis=0).tolist() + screen(pose(55), x).max(axis=0).tolist()},
              open(f'{out}/dump.json', 'w'), indent=1)
    sys.exit(0)
def aim(o, pt): o.rotation_euler = (Vector(pt) - o.location).to_track_quat('-Z', 'Y').to_euler()
def light(name, off, col, en, size):
    d = bpy.data.lights.new(name, 'AREA'); o = bpy.data.objects.new(name, d); s.collection.objects.link(o)
    o.location = ground + Vector(off); aim(o, ground); d.color = col; d.energy = en; d.shape = 'DISK'; d.size = size
light('Window high left', (-7, 1.6, 8), (1, .86, .67), 1700, 6.4)
light('Room front fill', (0, -8, 5), (1, .90, .77), 740, 8)
light('Soft bounce', (4, 3, 5), (.86, .90, 1), 270, 5)
w = bpy.data.worlds.new('Diffuse workshop'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.52, .53, .49, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .45
cd = bpy.data.cameras.new('Tilt camera'); co = bpy.data.objects.new('Tilt camera', cd); s.collection.objects.link(co); s.camera = co
cd.type = 'PERSP'; cd.sensor_width = 36; cd.sensor_fit = 'HORIZONTAL'; cd.clip_end = 10000
s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = False
s.render.film_transparent = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
s.render.resolution_x = 1280; s.render.resolution_y = 720; s.render.resolution_percentage = 145
s.view_settings.view_transform = 'AgX'; s.render.use_border = True; s.render.use_crop_to_border = False
s.render.threads_mode = 'FIXED'; s.render.threads = 2
meta = {}
R = 1.45
for j in jobs:
    co.location = j['eye']; co.rotation_euler = (math.pi / 2 - j['pitch'], 0, 0)
    cd.lens = j['F'] * 36 / 1280; cd.shift_x = -(j['u0'] - 640) / 1280; cd.shift_y = (j['v0'] - 360) / 1280
    x = verts(); d = x - np.array(j['eye']); si, cs = math.sin(j['pitch']), math.cos(j['pitch']); z = d[:, 1] * cs - d[:, 2] * si
    xy = np.stack([j['u0'] + j['F'] * d[:, 0] / z, j['v0'] - j['F'] * (d[:, 1] * si + d[:, 2] * cs) / z], 1)
    pad = 7
    bb = [max(0, math.floor(xy[:, 0].min()) - pad), max(0, math.floor(xy[:, 1].min()) - pad),
          min(1280, math.ceil(xy[:, 0].max()) + pad), min(720, math.ceil(xy[:, 1].max()) + pad)]
    if bb[2] <= bb[0] or bb[3] <= bb[1]: meta[j['name']] = None; continue
    s.render.border_min_x = bb[0] / 1280; s.render.border_max_x = bb[2] / 1280
    s.render.border_min_y = 1 - bb[3] / 720; s.render.border_max_y = 1 - bb[1] / 720
    s.render.filepath = f"{out}/{j['name']}.png"; bpy.ops.render.render(write_still=True)
    meta[j['name']] = {'bounds': [float(xy[:, 0].min()), float(xy[:, 1].min()), float(xy[:, 0].max()), float(xy[:, 1].max())]}
json.dump(meta, open(f"{out}/{jobs[0]['name']}-meta.json", 'w'), indent=1)
