import bpy
m=bpy.data.materials['B033 | Photograph']
print('MATKEYS',dict((k,m[k]) for k in m.keys() if k.startswith('capture')))
for ob in bpy.data.objects:
    if any(s.material==m for s in getattr(ob,'material_slots',[])):
        ranges=[]
        o=ob
        while o:
            ad=o.animation_data
            if ad and ad.action:
                for fc in ad.action.fcurves:
                    ks=[k.co[0] for k in fc.keyframe_points]
                    if ks: ranges.append((o.name,fc.data_path,fc.array_index,min(ks),max(ks)))
            o=o.parent
        print('USER',ob.name,ob.hide_render,ranges[:12])
if m.node_tree.animation_data and m.node_tree.animation_data.action:
    for fc in m.node_tree.animation_data.action.fcurves:
        print('MATFC',fc.data_path,[tuple(k.co) for k in fc.keyframe_points][:8])
