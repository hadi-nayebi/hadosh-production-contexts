import bpy, json, os
P='/home/hatch/workspace/projects/section-zero-blender/'
out={}
for tag,f in (('u3',P+'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v7.blend'),('u4',P+'unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v6.blend'),('u4old',P+'unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-final.blend')):
    bpy.ops.wm.open_mainfile(filepath=f)
    d={'fonts':[(x.name,os.path.basename(x.filepath)) for x in bpy.data.fonts],'range':[bpy.context.scene.frame_start,bpy.context.scene.frame_end]}
    d['words']={o.name:(o.data.font.name if o.data.font else None,round(o.data.offset,5),round(o.data.bevel_depth,5),round(o.data.extrude,5)) for o in bpy.data.objects if o.type=='FONT' and o.name[:4] in ('B001','B002','B003')}
    w=bpy.data.objects.get('Word | speedboat')
    if w and w.animation_data and w.animation_data.action:
        d['sb']={f'{c.data_path}{c.array_index}':[(round(k.co[0],2),round(k.co[1],5)) for k in c.keyframe_points][:40] for c in w.animation_data.action.fcurves if c.data_path=='delta_location'}
    out[tag]=d
print('PROBE'+json.dumps(out))
