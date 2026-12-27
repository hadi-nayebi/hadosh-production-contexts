import bpy, sys
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
for o in bpy.data.objects:
    if 'boat' in o.name.lower() and ('root' in o.name.lower() or 'ness' in o.name.lower()) or 'ness' in o.name.lower():
        fcs = L.fcurves(o)
        print('OBJ', repr(o.name), len(fcs), o.parent.name if o.parent else None)
        for fc in fcs:
            ks=[k.co[0] for k in fc.keyframe_points]
            vals=[fc.evaluate(f) for f in range(2600,2730)]
            if max(vals)-min(vals)>1e-6:
                ch=[f for f in range(2601,2730) if abs(fc.evaluate(f)-fc.evaluate(f-1))>1e-7]
                print('  ', fc.data_path, fc.array_index, 'keys', ks[0] if ks else None, ks[-1] if ks else None, len(ks), 'changes', ch[:1], ch[-1:], 'range', round(min(vals),4), round(max(vals),4))
