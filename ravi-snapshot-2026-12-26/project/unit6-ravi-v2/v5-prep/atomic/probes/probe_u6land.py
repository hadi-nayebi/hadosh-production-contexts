"""U6-land probe (read-only): House mean arrow (copy) head/shaft + House mean point per frame, any scene.
blender -b SCENE -t 2 --python-exit-code 1 -P probe_u6land.py -- OUT.json [frame_set]
Uses matrix_world via frame_set (works on parented/pinned v4b too)."""
import sys, json, bpy, numpy as np
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
sc = bpy.context.scene; cam = sc.camera
F = sc.render.resolution_x * cam.data.lens / cam.data.sensor_width
names = [n for n in ('House mean • head', 'House mean • shaft', 'House mean point', 'Mean • head', 'Step • original • head') if n in bpy.data.objects]
extra = [o.name for o in bpy.data.objects if 'House mean' in o.name and o.name not in names]
names += extra[:12]
frames = sorted(set(list(range(1630, 2100, 20)) + list(range(2100, 2347, 6)) + [1650, 1700, 1795, 1834, 1900, 2100, 2162, 2200, 2250, 2273, 2300, 2340, 2346]))
def obj_alpha(o):
    try: return float(o.color[3])
    except Exception: return None
out = dict(scene=bpy.data.filepath, F=F, names=names, frames={})
for f in frames:
    sc.frame_set(f)
    cw = cam.matrix_world; ci = cw.inverted()
    row = dict(cam=list(cw.translation))
    for n in names:
        o = bpy.data.objects[n]; M = o.matrix_world
        p = M.translation; pc = ci @ p; z = -pc.z
        # local +Z axis tip (head mesh 0..1 along +Z) and radius from x scale
        tip = M @ Vector((0, 0, 1)); tc = ci @ tip
        sx = (M.to_3x3() @ Vector((1, 0, 0))).length; sz = (M.to_3x3() @ Vector((0, 0, 1))).length
        def px(c): return [640 + F * c.x / max(1e-9, -c.z), 360 - F * c.y / max(1e-9, -c.z)]
        row[n] = dict(depth=round(z, 5), px=[round(v, 1) for v in px(pc)], tip_px=[round(v, 1) for v in px(tc)],
                      tip_depth=round(-tc.z, 5), r_world=sx, len_world=sz, base_px=round(2 * sx * F / max(1e-9, z), 2),
                      alpha=obj_alpha(o), hide=bool(o.hide_render), visible=o.visible_get())
    out['frames'][f] = row
json.dump(out, open(OUT, 'w'), indent=0)
print('PROBE OK', OUT, len(frames), names)
