import bpy, os, json
sc=bpy.context.scene; out={'file':bpy.data.filepath,'range':[sc.frame_start,sc.frame_end],'frame_current':sc.frame_current,'use_sequencer':sc.render.use_sequencer,'res':[sc.render.resolution_x,sc.render.resolution_y],'engine':sc.render.engine,'fonts':[(f.name,os.path.basename(f.filepath),f.packed_file.size if f.packed_file else None) for f in bpy.data.fonts],'packed':[],'desk':[]}
for col in ('images','sounds','fonts','libraries'):
    for d in getattr(bpy.data,col):
        pf=getattr(d,'packed_file',None)
        if pf: out['packed'].append([col,d.name,pf.size])
for o in bpy.data.objects:
    if o.type=='FONT' and o.name.startswith(('B001','B002','B003')):
        out['desk'].append([o.name,o.data.body,os.path.basename(o.data.font.filepath),round(o.data.offset,5),round(o.data.bevel_depth,5),round(o.data.extrude,5),round(o.location.z,5)])
out['B016']={o.name:{'%s[%d]'%(fc.data_path,fc.array_index):[(round(k.co[0],1),round(k.co[1],4)) for k in fc.keyframe_points] for fc in o.animation_data.action.fcurves} for o in bpy.data.objects if 'Right means larger' in o.name and o.animation_data and o.animation_data.action}
print('VER'+json.dumps(out))
