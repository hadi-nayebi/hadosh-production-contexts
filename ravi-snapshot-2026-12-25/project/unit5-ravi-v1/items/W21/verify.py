import bpy, sys, json
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts')
import u5lib as L
OBJS = ['Print example cutter', 'Print example speedboat']
out = sys.argv[sys.argv.index('--') + 1]
d = {'dump': L.dump(OBJS, 640, 705), 'sig': L.all_curves_signature(skip=OBJS),
     'keys': {n: {'%s[%d]' % (fc.data_path, fc.array_index): [(k.co[0], round(k.co[1], 6), k.interpolation) for k in fc.keyframe_points] for fc in L.fcurves(bpy.data.objects[n]) if fc.data_path == 'scale'} for n in OBJS}}
json.dump(d, open(out, 'w'))
