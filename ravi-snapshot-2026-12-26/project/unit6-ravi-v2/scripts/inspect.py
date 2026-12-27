import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view as w2c
s = bpy.context.scene
out = sys.argv[sys.argv.index('--') + 1]
res = {'frame_end': s.frame_end, 'objects': []}
def fc_summary(o):
    r = {}
    ad = o.animation_data
    if not ad or not ad.action: return r
    for fc in ad.action.fcurves:
        k = [p.co[0] for p in fc.keyframe_points]
        if not k: continue
        r[f"{fc.data_path}[{fc.array_index}]"] = [len(k), k[0], k[-1]]
    return r
for o in s.objects:
    d = {'name': o.name, 'type': o.type, 'parent': o.parent.name if o.parent else None,
         'body': getattr(o.data, 'body', None) if o.type == 'FONT' else None,
         'size': getattr(o.data, 'size', None) if o.type == 'FONT' else None,
         'props': {k: (v if isinstance(v, (int, float, str)) else str(v)) for k, v in o.items() if not k.startswith('_')},
         'fc': fc_summary(o)}
    res['objects'].append(d)
json.dump(res, open(out, 'w'), indent=0)
print('objects', len(res['objects']))
