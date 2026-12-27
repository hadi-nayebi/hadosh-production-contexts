import bpy
s=bpy.context.scene
for j in range(3):
    for i in (-10,0,9):
        o=s.objects['Axis %d %d'%(j,i)]; act=o.animation_data.action if o.animation_data else None
        fc=[c for c in act.fcurves if c.data_path=='color' and c.array_index==3] if act else []
        if fc:
            k=[(int(p.co[0]),round(p.co[1],3)) for p in fc[0].keyframe_points if 540<=p.co[0]<=640]
            print('K',j,i,len(fc[0].keyframe_points),k[::3], 'interp',fc[0].keyframe_points[0].interpolation)
        else: print('K',j,i,'nofc', act and [ (c.data_path,c.array_index) for c in act.fcurves][:8])
