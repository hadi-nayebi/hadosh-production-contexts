"""U4-KIT-TIPZ Blender proof: build scoped spec copy (fill applied on copy) via
kit/build_unit.py main, then dump evaluated Head world positions every integer
frame f1-1962 for the 13 head_z boats. Run under render-slot/blender.lock:
  blender -b --factory-startup --python work/u4-kit-tipz/blender_proof.py -- \
      work/u4-kit-tipz/spec-copy work/u4-kit-tipz/u4-headz-proof.blend --range 1-680
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import bpy  # noqa: E402
import build_unit  # noqa: E402

build_unit.main()   # argv after '--': <spec> <out.blend> --range 1-680 (scoped copy)

spec = os.path.join(ROOT, 'work/u4-kit-tipz/spec-copy')
arrows = json.load(open(os.path.join(spec, 'arrows.json')))
boats = [it['id'] for it in arrows['map_arrows']['items'] if 'head_z' in it]
print('HEADZ boats', len(boats), boats)
sc = bpy.context.scene
out = {'boats': boats, 'frames': {}, 'rig': {}}
for b in boats:
    root = bpy.data.objects['Vector | %s' % b]
    length = bpy.data.objects['Length | %s' % b]
    head = bpy.data.objects['Head | %s' % b]
    def fc(ob, path, idx):
        ad = ob.animation_data
        f = ad.action.fcurves.find(path, index=idx) if ad and ad.action else None
        return None if f is None else {'keys': len(f.keyframe_points),
                                       'ipo': sorted({p.interpolation for p in f.keyframe_points}),
                                       'extrapolation': f.extrapolation,
                                       'first': list(f.keyframe_points[0].co),
                                       'last': list(f.keyframe_points[-1].co)}
    out['rig'][b] = {
        'root_location': list(root.location), 'root_rotation_mode': root.rotation_mode,
        'root_quat_fc': [fc(root, 'rotation_quaternion', i) for i in range(4)],
        'root_location_fc': [fc(root, 'location', i) for i in range(3)],
        'length_scale0_fc': fc(length, 'scale', 0),
        'head_location0_fc': fc(head, 'location', 0),
        'head_location12': list(head.location[1:]), 'length_scale12': list(length.scale[1:]),
    }
heads = {b: bpy.data.objects['Head | %s' % b] for b in boats}
for f in range(1, 1963):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    out['frames'][str(f)] = {b: list(heads[b].evaluated_get(dg).matrix_world.translation)
                             for b in boats}
    if f % 500 == 0:
        print('HEADZ dumped to frame', f, flush=True)
dst = os.path.join(ROOT, 'work/u4-kit-tipz/head-dump.json')
json.dump(out, open(dst, 'w'))
print('HEADZ DUMP OK', dst, 'frames', len(out['frames']))
