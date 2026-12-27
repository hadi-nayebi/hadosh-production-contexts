"""U5-grid probe (read-only, no save): what g3_build_u5v7.py + the G5 camera key assume on the edits scene."""
import bpy, json, sys
sc = bpy.context.scene
out = {}
cam = sc.camera
out['camera'] = dict(name=cam.name, parent=cam.parent.name if cam.parent else None,
                     constraints=[c.type for c in cam.constraints], rotation_mode=cam.rotation_mode,
                     drivers=bool(cam.animation_data and cam.animation_data.drivers))
fcs = cam.animation_data.action.fcurves if cam.animation_data and cam.animation_data.action else []
ch = {}
for fc in fcs:
    ks = [k.co.x for k in fc.keyframe_points]
    ch['%s[%d]' % (fc.data_path, fc.array_index)] = dict(n=len(ks), first=min(ks) if ks else None, last=max(ks) if ks else None,
        in_2972_3236=sum(1 for k in ks if 2972 <= k <= 3236), interp=sorted({k.interpolation for k in fc.keyframe_points}))
out['camera_fcurves'] = ch
out['cam_data_keys'] = [fc.data_path for fc in (cam.data.animation_data.action.fcurves if cam.data.animation_data and cam.data.animation_data.action else [])]
out['frame_range'] = [sc.frame_start, sc.frame_end]
names = [o.name for o in sc.objects]
out['n_objects'] = len(names)
out['hearth'] = 'Distant | hearth' in names
out['shafts'] = sorted(n for n in names if n.startswith('Shaft |'))
out['axis_templates'] = {n: (n in names) for n in ('Axis size + 0', 'Axis history + 0', 'Axis speed + 0')}
out['existing_grid_objs'] = sum(1 for n in names if n.startswith(('Origin grid', 'Common grid')))
out['existing_grammar'] = sorted(n for n in names if n.startswith(('Dash |', 'Glow run', 'Landed axis')))[:5]
out['collections_grammar'] = [c.name for c in bpy.data.collections if c.name.startswith('Grammar')]
out['b040_images'] = [im.name for im in bpy.data.images if 'B040' in im.name]
out['common_run'] = 'Common run' in names
# shafts: parent / rotation mode / location keys (dash/glow pieces copy their f1600 world transform)
sh = []
for n in out['shafts'][:3]:
    o = sc.objects[n]
    sh.append(dict(n=n, parent=o.parent.name if o.parent else None, rot=o.rotation_mode,
                   keyed=sorted({fc.data_path for fc in o.animation_data.action.fcurves}) if o.animation_data and o.animation_data.action else []))
out['shaft_sample'] = sh
# camera world matrix on boundary frames vs the look-back path
import json as _j
P = _j.load(open('/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/camera-lookback-v7fixed.json'))['path']
from mathutils import Quaternion, Vector
dif = {}
for f in (2971, 2972, 3000, 3075, 3236):
    sc.frame_set(f)
    m = cam.matrix_world
    if str(f) in P:
        p = Vector(P[str(f)]['pos']); q = Quaternion(P[str(f)]['quat_wxyz'])
        dif[f] = dict(pos_err=(m.translation - p).length, ang_err_deg=m.to_quaternion().rotation_difference(q).angle * 57.2958)
    else:
        dif[f] = dict(pos=list(m.translation))
out['cam_vs_lookback'] = dif
print('PROBE_G3', json.dumps(out, default=str))
