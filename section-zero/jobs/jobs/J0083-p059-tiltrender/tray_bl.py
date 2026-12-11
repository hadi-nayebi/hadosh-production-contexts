# J0083 (P059) copy of J0041 tray_bl.py; only change: P059_PCT env sets resolution % (proxies 50). Recipe otherwise identical. Run: blender -b -Y Stoneware-Tray.blend --python tray_bl.py -- OUT MODE [jobs.json]
# -Y = auto-run scripts OFF. Opens ChatGPT's tray model only as data (no embedded code runs).
# MODE dump  : writes world-space vertices of the tray mesh (rotation x = 0, as in the 1D crane renders) -> OUT/tray_verts.npy
# MODE render: jobs.json = list of {name, eye[3], pitch, f, cx, cy, scale, centre[3], border[x0,y0,x1,y1]}.
#   Camera: pinhole at eye, looking along +y rotated by pitch (cam.py convention: rotation_euler x = pi/2 - pitch),
#   screen u = cx + f*X/Z, v = cy - f*Y/Z  (1280x720 frame px). Tray scaled uniformly by `scale` about world point `centre`
#   (its contact with the table stays on z=0). Transparent film, Cycles, samples from argv.
import bpy, sys, json, math, os
import numpy as np
from mathutils import Vector, Euler
a = sys.argv[sys.argv.index('--') + 1:]
out, mode = a[0], a[1]
s = bpy.context.scene
body = next(o for o in s.objects if o.type == 'MESH')
body.rotation_euler.x = 0.0
bpy.context.view_layer.update()
if mode == 'dump':
    dep = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(dep)
    p = np.empty(len(e.data.vertices) * 3, 'f'); e.data.vertices.foreach_get('co', p)
    m = np.asarray(e.matrix_world); w = p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    np.save(out + '/tray_verts.npy', w)
    json.dump({'loc': list(body.location), 'scale': list(body.scale), 'n': len(w),
               'min': w.min(0).tolist(), 'max': w.max(0).tolist(), 'engine': s.render.engine,
               'view_transform': s.view_settings.view_transform, 'look': s.view_settings.look,
               'exposure': s.view_settings.exposure, 'samples': s.cycles.samples}, open(out + '/tray_dump.json', 'w'), indent=1)
    sys.exit(0)
jobs = json.load(open(a[2])); samples = int(a[3]) if len(a) > 3 else 24
cam = s.camera
s.render.film_transparent = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
s.render.resolution_x = 1280; s.render.resolution_y = 720; s.render.resolution_percentage = int(os.environ.get('P059_PCT', '100'))
s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = False
s.render.threads_mode = 'FIXED'; s.render.threads = 2
s.render.use_border = True; s.render.use_crop_to_border = False
cam.data.type = 'PERSP'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.clip_end = 5000
base_loc = body.location.copy(); base_scale = body.scale.copy()
for j in jobs:
    c = Vector(j['centre']); k = j['scale']
    body.scale = base_scale * k; body.location = c + (base_loc - c) * k
    cam.location = j['eye']; cam.rotation_euler = Euler((math.pi / 2 - j['pitch'], 0, 0))
    cam.data.lens = j['f'] * 36 / 1280
    cam.data.shift_x = -(j['cx'] - 640) / 1280; cam.data.shift_y = (j['cy'] - 360) / 1280   # Blender: +shift moves the window -> image content the other way
    x0, y0, x1, y1 = j['border']
    s.render.border_min_x = max(0, x0) / 1280; s.render.border_max_x = min(1280, x1) / 1280
    s.render.border_min_y = 1 - min(720, y1) / 720; s.render.border_max_y = 1 - max(0, y0) / 720
    bpy.context.view_layer.update()
    s.render.filepath = out + '/' + j['name'] + '.png'; bpy.ops.render.render(write_still=True)
