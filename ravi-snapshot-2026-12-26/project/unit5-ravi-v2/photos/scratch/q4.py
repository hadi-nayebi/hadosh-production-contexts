import bpy,hashlib
s=bpy.context.scene
print('SCENE',s.name,s.frame_start,s.frame_end)
for n in ['B040','Flash','B040 | Photograph']:
    ob=bpy.data.objects.get(n)
    if not ob: print('NOOBJ',n);continue
    ad=ob.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            print('KEYS',n,fc.data_path,fc.array_index,[(round(k.co[0],1),round(k.co[1],3)) for k in fc.keyframe_points][:12])
    print('PARENT',n,ob.parent.name if ob.parent else None)
m=bpy.data.materials.get('B040 | Photograph')
if m:
    print('MAT capture',m.get('capture_frame'),m.get('capture_sha256'))
    img=m.node_tree.nodes['Exposure'].image
    print('IMG',img.name,img.size[:],hashlib.sha256(img.packed_file.data).hexdigest() if img.packed_file else None)
    img.filepath_raw='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/photos/scratch/u4v2-packed-B040.png'
    img.save()
