import bpy
s=bpy.context.scene;O=bpy.data.objects
for name in ('Grid • size and history','B037 | Suspended XY','B037 | The speed reference'):
    o=O[name]; print('OBJ',name,'loc',list(o.location),'par',o.parent.name if o.parent else None)
    ad=o.animation_data
    if ad and ad.action:
        for c in ad.action.fcurves:
            if c.data_path=='location':
                print('  loc',c.array_index,[(p.co[0],round(p.co[1],4)) for p in c.keyframe_points][:8],'...',[(p.co[0],round(p.co[1],4)) for p in c.keyframe_points][-3:])
    for f in (1,60,93,128,138,190,500,1850):
        s.frame_set(f); print('  f',f,[round(v,4) for v in o.matrix_world.translation],[round(v,3) for v in o.matrix_world.to_scale()])
