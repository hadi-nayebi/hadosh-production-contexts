import bpy, json
sc=bpy.context.scene
out=[]
for o in bpy.data.objects:
    n=o.name
    if n.startswith('Tag |') or n.startswith('Axis word') or (o.parent and (o.parent.name.startswith('Tag |') or o.parent.name.startswith('Axis word'))):
        d=dict(name=n,type=o.type,parent=o.parent.name if o.parent else None,loc=list(o.location),scale=list(o.scale),rot=list(o.rotation_euler),
               mats=[s.material.name for s in o.material_slots if s.material],
               body=getattr(o.data,'body',None) if o.type=='FONT' else None,
               font=(o.data.font.name if o.type=='FONT' and o.data.font else None),
               size=(o.data.size if o.type=='FONT' else None),
               dims=list(o.dimensions),
               anim=[(fc.data_path,fc.array_index,len(fc.keyframe_points),fc.keyframe_points[0].co[0],fc.keyframe_points[-1].co[0]) for fc in (o.animation_data.action.fcurves if o.animation_data and o.animation_data.action else [])],
               children=[c.name for c in o.children])
        out.append(d)
json.dump(out,open('/tmp/u5probe.json','w'),indent=1)
print(len(out), sc.frame_start, sc.frame_end, sc.camera.name, sc.render.resolution_x)
