import bpy,hashlib
s=bpy.context.scene
d=bpy.data
keys=sum(len(fc.keyframe_points) for a in d.actions for fc in a.fcurves)
print('VER',s.frame_start,s.frame_end,'obj',len(d.objects),'act',len(d.actions),'keys',keys,'mat',len(d.materials),'img',len(d.images),'packedimg',sum(1 for i in d.images if i.packed_file),'fonts',len(d.fonts),'packedfonts',sum(1 for f in d.fonts if f.packed_file),'retime',s.get('retime','')[:60])
m=d.materials['B040 | Photograph'];print('VER cap',m.get('capture_frame'),m.node_tree.nodes['Exposure'].image.name)
