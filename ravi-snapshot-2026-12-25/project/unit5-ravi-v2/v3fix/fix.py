import bpy, json, os, sys, time
sys.path.insert(0, os.path.join(os.getcwd(), 'project'))
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc = bpy.context.scene
P = '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/'
FACTOR = float(os.environ.get('FACTOR', '1.3333333333'))
T0 = time.time()
log = {'factor': FACTOR}
def bbox_px(o, f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); eo = o.evaluated_get(dg)
    pts = [w2c(sc, sc.camera, eo.matrix_world @ Vector(c)) for c in eo.bound_box]
    xs = [p.x*1280 for p in pts]; ys = [(1-p.y)*720 for p in pts]
    org = w2c(sc, sc.camera, eo.matrix_world.translation)
    return dict(box=[round(min(xs),1), round(min(ys),1), round(max(xs),1), round(max(ys),1)],
                origin=[round(org.x*1280,1), round((1-org.y)*720,1)])
boats = ('speedboat', 'houseboat')
# every boat tag in the unit (probe: only these two Tag lettering objects exist)
tags = [o.name for o in bpy.data.objects if o.name.startswith('Tag |') and o.name.endswith('\u2022 lettering')]
log['all_boat_tags'] = tags
assert sorted(tags) == sorted([f'Tag | {b} \u2022 lettering' for b in boats]), tags
for boat in boats:
    let = bpy.data.objects[f'Tag | {boat} \u2022 lettering']
    log[boat] = {'before': {str(f): bbox_px(let, f) for f in (440,500,530)}}
    changed = 0
    for fc in let.animation_data.action.fcurves:
        if fc.data_path != 'scale':
            continue
        for k in fc.keyframe_points:
            k.co.y *= FACTOR; k.handle_left.y *= FACTOR; k.handle_right.y *= FACTOR
            changed += 1
        fc.update()
    log[boat]['scale_keys_scaled'] = changed
    log[boat]['after'] = {str(f): bbox_px(let, f) for f in (440,500,530)}
    for part in ('porcelain','rim'):
        o = bpy.data.objects[f'Tag | {boat} \u2022 {part}']
        log[boat][part] = {str(f): bbox_px(o, f) for f in (440,500,530)}
# signature after
sig = {}
for a in bpy.data.actions:
    for fc in a.fcurves:
        sig[f"{a.name}|{fc.data_path}[{fc.array_index}]"] = [[round(k.co.x,3), round(k.co.y,8)] for k in fc.keyframe_points]
json.dump(sig, open(P+'v3fix/sig-after.json','w'))
log['sig_curves'] = len(sig)
bpy.ops.wm.save_as_mainfile(filepath=P+'project/Direction-05-Ravi-v3.blend', compress=True)
log['saved'] = 'project/Direction-05-Ravi-v3.blend'
# proofs
import light
r = light.Renderer(sc)
os.makedirs(P+'v3fix/proofs', exist_ok=True)
for f in (440,500,530):
    sc.frame_set(f)
    open(f'{P}v3fix/proofs/f{f}.rgb','wb').write(r.render())
    print('wrote proof', f)
r.close()
log['seconds'] = round(time.time()-T0,1)
json.dump(log, open(P+'v3fix/fix-log.json','w'), indent=1)
print('FIXLOG', json.dumps(log))
