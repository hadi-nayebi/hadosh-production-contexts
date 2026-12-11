# J0083 (P059) copy of J0041 boat_bl.py; only change: P059_PCT env sets resolution % (proxies 50).
# J0041 (99156251) own Blender script for the #10a boat views. Opens an atlas boat model (-Y: auto-run scripts OFF; the
# file is used as data only), keeps its own materials and its three area lights (they travel with the boat, so the glaze
# looks exactly like the atlas sprites), and films it through the J0041 tilt camera K(p).
# Run: blender -b -Y MODEL.blend --python boat_bl.py -- OUT dump
#      blender -b -Y MODEL.blend --python boat_bl.py -- OUT render JOBS.json PLACE.json SAMPLES
# PLACE = {x, y, z, yaw, s}: boat origin -> world (x,y,z), rotated yaw about z, scaled s.
# Pass A  <name>.png        : boat only, transparent film.
# Pass B  <name>-sh.png     : shadow only: shadow catcher at the tray floor, one sun from the table light direction
#                             (LIGHT_DIR (8,-10), throw K = 0.28 per unit height = Ravi's book shadow), boat invisible to camera.
import bpy, sys, json, math, os
import numpy as np
from mathutils import Vector, Euler
a = sys.argv[sys.argv.index('--') + 1:]
out, mode = a[0], a[1]
s = bpy.context.scene
geo = [o for o in s.objects if o.type in ('MESH', 'CURVE') and not o.hide_render]
lights = [o for o in s.objects if o.type == 'LIGHT']
dep = bpy.context.evaluated_depsgraph_get()
if mode == 'dump':
    P = []
    for o in geo:
        e = o.evaluated_get(dep); m = e.to_mesh()
        p = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', p)
        M = np.asarray(o.matrix_world); P.append(p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); e.to_mesh_clear()
    P = np.concatenate(P); np.save(out, P)
    print('DUMP', len(P), P.min(0), P.max(0), s.render.engine, s.view_settings.view_transform, s.view_settings.look, s.cycles.samples, flush=True)
    sys.exit(0)
jobs = json.load(open(a[2])); pl = json.load(open(a[3])); samples = int(a[4]) if len(a) > 4 else 24
rig = bpy.data.objects.new('J0041 boat rig', None); s.collection.objects.link(rig)
for o in geo + lights:
    mw = o.matrix_world.copy(); o.parent = rig; o.matrix_world = mw
rig.location = (pl['x'], pl['y'], pl['z']); rig.rotation_euler = (0, 0, pl['yaw']); rig.scale = (pl['s'],) * 3
for L in lights: L.data.energy *= pl['s'] ** 2; L.scale = (1, 1, 1)   # area-light power scales with area: keep irradiance
cam = s.camera
cam.data.type = 'PERSP'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.clip_start = 0.01; cam.data.clip_end = 5000
s.render.film_transparent = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
s.render.resolution_x = 1280; s.render.resolution_y = 720; s.render.resolution_percentage = int(os.environ.get('P059_PCT', '100'))
s.render.engine = 'CYCLES'; s.cycles.use_denoising = False; s.render.threads_mode = 'FIXED'; s.render.threads = 2
s.render.use_border = True; s.render.use_crop_to_border = False
# shadow pass rig
bpy.ops.mesh.primitive_plane_add(size=40, location=(pl['x'], pl['y'], pl['zf'])); catcher = bpy.context.active_object
catcher.is_shadow_catcher = True; catcher.hide_render = True
sd = bpy.data.lights.new('J0041 table sun', 'SUN'); sd.energy = 4.0; sd.angle = math.radians(pl.get('sun_angle_deg', 8))
sun = bpy.data.objects.new('J0041 table sun', sd); s.collection.objects.link(sun); sun.hide_render = True
ld = np.array([8.0, -10.0]); ld /= np.linalg.norm(ld); K = 0.28
d = Vector((ld[0] * K, ld[1] * K, -1.0)).normalized()          # direction light travels
sun.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
bpy.context.view_layer.update()
for j in jobs:
    cam.location = j['eye']; cam.rotation_euler = Euler((math.pi / 2 - j['pitch'], 0, 0))
    cam.data.lens = j['F'] * 36 / 1280; cam.data.shift_x = -(j['u0'] - 640) / 1280; cam.data.shift_y = (j['v0'] - 360) / 1280
    for tag, bb in (('', j['border']), ('-sh', j['border_sh'])):
        x0, y0, x1, y1 = bb
        s.render.border_min_x = max(0, x0) / 1280; s.render.border_max_x = min(1280, x1) / 1280
        s.render.border_min_y = 1 - min(720, y1) / 720; s.render.border_max_y = 1 - max(0, y0) / 720
        shadow = tag == '-sh'
        catcher.hide_render = not shadow; sun.hide_render = not shadow
        for L in lights: L.hide_render = shadow
        for o in geo: o.visible_camera = not shadow
        s.cycles.samples = 16 if shadow else samples; s.cycles.use_denoising = shadow
        bpy.context.view_layer.update()
        s.render.filepath = f"{out}/{j['name']}{tag}.png"; bpy.ops.render.render(write_still=True)
print('DONE', len(jobs), flush=True)
