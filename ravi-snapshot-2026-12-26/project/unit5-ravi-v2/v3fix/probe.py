import bpy, json, os, sys
sys.path.insert(0, os.path.join(os.getcwd(), 'project'))
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc = bpy.context.scene
P = '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/'
out = {'frames': [sc.frame_start, sc.frame_end], 'objects': len(bpy.data.objects)}
# every text object + every Tag object
texts = []
for o in bpy.data.objects:
    if o.type == 'FONT' or o.name.startswith('Tag'):
        texts.append(dict(name=o.name, type=o.type,
                          body=getattr(o.data, 'body', None),
                          font=(o.data.font.name if o.type=='FONT' and o.data.font else None)))
out['tag_and_text_objects'] = texts
def bbox_px(o, f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); eo = o.evaluated_get(dg)
    pts = [w2c(sc, sc.camera, eo.matrix_world @ Vector(c)) for c in eo.bound_box]
    xs = [p.x*1280 for p in pts]; ys = [(1-p.y)*720 for p in pts]
    return [round(min(xs),1), round(min(ys),1), round(max(xs),1), round(max(ys),1)]
def alpha_fc(o):
    if o.animation_data and o.animation_data.action:
        x = [fc for fc in o.animation_data.action.fcurves if fc.data_path=='color' and fc.array_index==3]
        return x[0] if x else None
def scale_fc(o):
    if o.animation_data and o.animation_data.action:
        x = [fc for fc in o.animation_data.action.fcurves if fc.data_path=='scale' and fc.array_index==0]
        return x[0] if x else None
for boat in ('speedboat','houseboat'):
    for part in ('lettering','porcelain','rim','leader'):
        o = bpy.data.objects.get(f'Tag | {boat} \u2022 {part}')
        if not o: continue
        af, sf = alpha_fc(o), scale_fc(o)
        vis = []
        for f in range(sc.frame_start, sc.frame_end+1):
            a = af.evaluate(f) if af else o.color[3]
            s = sf.evaluate(f) if sf else o.scale.x
            if a > 0.01 and abs(s) > 1e-7:
                vis.append(f)
        d = dict(visible_range=[min(vis), max(vis)] if vis else None,
                 visible_count=len(vis),
                 alpha_keys=[[round(k.co.x), round(k.co.y,4)] for k in af.keyframe_points] if af else None,
                 scale_key_frames=[round(k.co.x) for k in sf.keyframe_points] if sf else None,
                 scale_at_hold={str(f): (round(sf.evaluate(f),8) if sf else o.scale.x) for f in (440,500,530)},
                 bbox={str(f): bbox_px(o,f) for f in (440,500,530)})
        out[f'{boat}/{part}'] = d
# signature of every curve (times + values) for before/after compare
sig = {}
for a in bpy.data.actions:
    for fc in a.fcurves:
        sig[f"{a.name}|{fc.data_path}[{fc.array_index}]"] = [[round(k.co.x,3), round(k.co.y,8)] for k in fc.keyframe_points]
json.dump(sig, open(P+'v3fix/sig-before.json','w'))
out['sig_curves'] = len(sig)
json.dump(out, open(P+'v3fix/probe.json','w'), indent=1)
print(json.dumps(out, indent=1))
