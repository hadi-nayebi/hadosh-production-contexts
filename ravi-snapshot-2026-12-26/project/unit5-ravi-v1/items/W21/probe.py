import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts')
import u5lib as L
sc = bpy.context.scene
print('FRAMES', sc.frame_start, sc.frame_end, sc.render.fps)
for n in ('Print example cutter', 'Print example speedboat'):
    o = bpy.data.objects[n]
    print('OBJ', n, 'parent', o.parent.name if o.parent else None, 'children', [c.name for c in o.children])
    for fc in L.fcurves(o):
        ks = [k.co[0] for k in fc.keyframe_points]
        vals = [round(fc.evaluate(f), 4) for f in range(645, 700)]
        if len(set(vals)) > 1:
            print(' ', fc.data_path, fc.array_index, 'keys', min(ks), max(ks), len(ks))
            print('   645..699', vals)
    for c in o.children_recursive:
        if L.fcurves(c): print('  CHILD ANIM', c.name)
