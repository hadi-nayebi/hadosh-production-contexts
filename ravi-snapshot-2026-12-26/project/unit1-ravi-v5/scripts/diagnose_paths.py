"""Dump the actual flight path of each flying label: keys, interpolation, per-frame world pos and camera pixel pos.
Run: blender -b X.blend -P diagnose_paths.py -- OUT.json"""
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; cam = sc.camera
W, H = sc.render.resolution_x, sc.render.resolution_y
NAMES = ['B001 | Words', 'B001 | Numbers', 'B002 | English', 'B003 | First numbers', 'B007 | On the back bench']
res = {}
for n in NAMES:
    o = bpy.data.objects[n]
    act = o.animation_data.action
    lf, cf = int(o['launch_frame']), list(o['contact_frames'])
    keys = {}
    for c in act.fcurves:
        if c.data_path in ('location', 'scale'):
            ks = [k for k in c.keyframe_points if lf - 8 <= k.co.x <= cf[0] + 1]
            keys['%s[%d]' % (c.data_path, c.array_index)] = dict(n_keys_in_flight=len(ks), interp=sorted({k.interpolation for k in ks}),
                                                                  first=[(round(k.co.x, 2), round(k.co.y, 4)) for k in ks[:3]])
    fr = []
    first_vis = None
    for f in range(lf - 8, cf[0] + 2):
        sc.frame_set(f)
        p = o.matrix_world.translation.copy()
        v = world_to_camera_view(sc, cam, p)
        s = o.matrix_world.to_scale().x
        if s > 1e-3 and first_vis is None: first_vis = f
        fr.append(dict(f=f, loc=[round(x, 4) for x in o.location], world=[round(x, 4) for x in p], scale=round(s, 4),
                       px=[round(v.x * W, 1), round((1 - v.y) * H, 1)], cam=[round(x, 4) for x in cam.matrix_world.translation]))
    res[n] = dict(launch_frame=lf, contact_frames=cf, arc_height=o.get('arc_height'), parent=o.parent.name if o.parent else None,
                  first_visible=first_vis, keys=keys, frames=fr)
json.dump(res, open(OUT, 'w'), indent=1)
print('OK')
