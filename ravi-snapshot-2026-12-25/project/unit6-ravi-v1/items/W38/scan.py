import bpy,sys
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts')
import u6lib as L
for o in bpy.data.objects:
    n=o.name.lower()
    if 'house' in n or 'long label' in n or 'boatness' in n:
        fcs=L.fcurves(o)
        paths=sorted(set(fc.data_path for fc in fcs))
        col=[round(o.color[i],3) for i in range(4)]
        info=[]
        for fc in fcs:
            ks=[k.co[0] for k in fc.keyframe_points if 2000<=k.co[0]<=2050]
            vals=[round(fc.evaluate(f),4) for f in (1950,2017,2023,2037,2072)]
            if fc.data_path=='color': info.append((fc.array_index,len(ks),vals))
        print(repr(o.name),o.type,paths,'parent',o.parent.name if o.parent else None,'bloom',o.get('bloom'),'flat',o.get('flat'),info)
