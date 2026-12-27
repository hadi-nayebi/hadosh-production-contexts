import bpy, json, sys
a = sys.argv[sys.argv.index('--') + 1]
def sig(objs):
    d = {}
    for o in objs:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in ad.action.fcurves:
            d[(o.name, fc.data_path, fc.array_index)] = [round(k.co[1], 7) for k in fc.keyframe_points] + [round(k.co[0], 3) for k in fc.keyframe_points]
    return d
new = sig(bpy.data.objects)
with bpy.data.libraries.load(a) as (src, dst): dst.objects = src.objects
old = sig(dst.objects)
diff = [k for k in set(new) | set(old) if new.get(k) != old.get(k)]
json.dump(dict(changed=[list(k) for k in diff], n_curves=len(new)), open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W12L/verify_sig.json', 'w'))
print('DIFF', len(new), diff)
