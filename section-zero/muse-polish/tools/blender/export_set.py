"""Muse tool: read ChatGPT's Centered-Tabletop-Study.blend AS DATA (autoexec disabled) and write
the set data (camera, tabletop plane, lights) as JSON for the scene's "set" section.
blender -b --disable-autoexec Centered-Tabletop-Study.blend -P export_set.py -- OUT.json
The HTML never reads .blend; the scene JSON is the source of truth."""
import bpy, json, sys, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; cam = sc.camera; W, H = sc.render.resolution_x, sc.render.resolution_y
def px(p):
    v = world_to_camera_view(sc, cam, Vector(p)); return [round(v.x * W, 2), round((1 - v.y) * H, 2)]
tab = bpy.data.objects['Measured corners • tabletop plane']
corners = [list(map(lambda x: round(x, 4), tab.matrix_world @ v.co)) for v in tab.data.vertices]
# homography plane(x,y,z=0) -> screen px from 4 corners (DLT)
import itertools
def homog(src, dst):
    import numpy as np
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]
    _, _, Vt = np.linalg.svd(np.array(A)); h = Vt[-1] / Vt[-1][-1]; return [[round(float(h[i*3+j]), 8) for j in range(3)] for i in range(3)]
try:
    Hm = homog([c[:2] for c in corners[:4]], [px(c) for c in corners[:4]])
except Exception as e:
    Hm = str(e)
lights = []
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        d = o.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        lights.append({'name': o.name, 'type': o.data.type, 'energy': o.data.energy, 'location': [round(x, 3) for x in o.location],
                       'direction': [round(x, 4) for x in d]})
cd = cam.data
data = {
    'source': 'Centered-Tabletop-Study.blend (ChatGPT 1D-Approved), read as data with autoexec disabled by tools/blender/export_set.py',
    'units': 'Blender metres; screen in film px (1280x720, y down)',
    'camera': {'name': cam.name, 'location': [round(x, 4) for x in cam.location], 'rotation_euler_deg': [round(math.degrees(x), 3) for x in cam.rotation_euler],
               'lens_mm': round(cd.lens, 3), 'sensor_width_mm': cd.sensor_width, 'shift': [cd.shift_x, cd.shift_y], 'resolution': [W, H]},
    'tabletop': {'plane_z': 0, 'corners_world': corners, 'corners_screen': [px(c) for c in corners],
                 'homography_plane_to_screen': Hm,
                 'note': 'maps a tabletop point (x, y) in metres to screen px: [u,v,w] = H [x,y,1]; px = u/w, v/w'},
    'lights': lights,
}
json.dump(data, open(out, 'w'), indent=1)
print(json.dumps(data['tabletop']['corners_screen']))
