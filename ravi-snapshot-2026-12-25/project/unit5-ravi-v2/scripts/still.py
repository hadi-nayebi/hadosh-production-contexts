import bpy
ids=[]
for coll in (bpy.data.objects,bpy.data.materials,bpy.data.worlds,bpy.data.node_groups):
    for idb in coll:
        ad=getattr(idb,'animation_data',None)
        if ad and ad.action: ids.append((idb.name,ad.action))
        nt=getattr(idb,'node_tree',None)
        if nt and nt.animation_data and nt.animation_data.action: ids.append((idb.name+'/nt',nt.animation_data.action))
for f in range(2790,2846):
    movers=[]
    for n,act in ids:
        for fc in act.fcurves:
            if abs(fc.evaluate(f+1)-fc.evaluate(f))>1e-7: movers.append(n.split('|')[0][:14]); break
    import collections
    print(f, len(movers), dict(collections.Counter(movers)))
# keyframe interpolation sample
o=bpy.data.objects['Head | canoe'] if 'Head | canoe' in bpy.data.objects else [x for x in bpy.data.objects if x.name.startswith('Head | canoe')][0]
fc=o.animation_data.action.fcurves[0]
print('interp',o.name,fc.data_path,set(k.interpolation for k in fc.keyframe_points), [round(k.co[0],2) for k in fc.keyframe_points[100:110]])
a=[x for x in bpy.data.objects if x.name.startswith('Arc | canoe 16')][0].animation_data.action.fcurves[0]
print('arc', a.data_path, set(k.interpolation for k in a.keyframe_points), len(a.keyframe_points), [round(k.co[0],2) for k in a.keyframe_points[:12]])
