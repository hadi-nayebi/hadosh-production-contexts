"""Read-only probe of the real Unit 5 v7 base for the U5-apply chain (A01..A09). Never saves.
Prints JSON lines: object facts each script assumes + frame_set timing + lens depths."""
import bpy, json, time, sys, os, fnmatch
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/arrows-and-gaps/work/generators/unit-05'))
sc = bpy.context.scene; cam = sc.camera
out = {'file': bpy.data.filepath, 'range': [sc.frame_start, sc.frame_end], 'n_objects': len(bpy.data.objects)}
PAT = ['Distant | hearth*', 'Common run*', 'Head | *', 'Shaft | *', 'Pin | *', 'Tag | *', 'Wire boat | *',
       'Memory 0*', 'Print accent*', 'Print example*']
def facts(o):
    ad = o.animation_data; act = ad.action if ad else None
    paths = sorted({fc.data_path for fc in act.fcurves}) if act else []
    return dict(type=o.type, parent=o.parent.name if o.parent else None, constraints=[c.type for c in o.constraints],
                drivers=len(ad.drivers) if ad else 0, nla=len(ad.nla_tracks) if ad else 0, rot=o.rotation_mode,
                keyed=paths, hide_render=o.hide_render, plate=o.get('plate'))
groups = {}
for o in bpy.data.objects:
    for p in PAT:
        if fnmatch.fnmatch(o.name, p):
            groups.setdefault(p, {})[o.name] = facts(o); break
arcs = [o.name for o in bpy.data.objects if o.name.startswith('Arc | ')]
out['arc_count'] = len(arcs); out['arc_sample'] = {n: facts(bpy.data.objects[n]) for n in arcs[:3]}
# summarise anomalies per group
anom = {}
for p, d in groups.items():
    a = {n: f for n, f in d.items() if f['parent'] or f['constraints'] or f['drivers'] or f['nla'] or
         (f['type'] != 'CAMERA' and f['rot'] != 'QUATERNION')}
    anom[p] = dict(count=len(d), anomalies=a, keyed_union=sorted({k for f in d.values() for k in f['keyed']}))
out['groups'] = anom
out['names'] = {p: sorted(d) for p, d in groups.items() if p not in ('Arc | *',)}
try:
    import arrows as KIT
    g = KIT.baked_groups([o.name for o in bpy.data.objects])
    out['baked_arrow_groups'] = {k: [v[0], v[1]] for k, v in g.items()}
except Exception as e:
    out['baked_arrow_groups_error'] = repr(e)
out['camera'] = facts(cam)
# frame_set timing + lens depths
def depth(p): return -(cam.matrix_world.inverted() @ p).z
SAMPLE = ['Distant | hearth', 'Common run', 'Head | canoe', 'Tag | speedboat • porcelain', 'Wire boat | carrack | detail',
          'Wire boat | carrack | line', 'Memory 01 • the tray', 'Memory 02 • speed']
dep = {}; ts = []
for f in (300, 900, 1500, 1785, 2300, 2600, 3100):
    t = time.time(); sc.frame_set(f); ts.append(round(time.time() - t, 3))
    dep[f] = {n: round(depth(bpy.data.objects[n].matrix_world.translation), 4) for n in SAMPLE if n in bpy.data.objects}
out['frame_set_s'] = ts; out['lens_depth'] = dep
print('PROBE ' + json.dumps(out, default=str))
