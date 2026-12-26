import bpy,sys
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts')
import u6lib as L
for n in ['House', 'Long label', 'House mean • head', 'House mean point', 'House mean point • core']:
    o=bpy.data.objects[n]
    for fc in L.fcurves(o):
        ks=[k.co[0] for k in fc.keyframe_points if 2010<=k.co[0]<=2045]
        vs=set(round(fc.evaluate(f),5) for f in range(2010,2046))
        lastk=max(k.co[0] for k in fc.keyframe_points); firstk=min(k.co[0] for k in fc.keyframe_points)
        print(n, fc.data_path, fc.array_index, 'keys2010-45:',len(ks), 'distinct vals:',len(vs), 'keyspan',firstk,lastk)
