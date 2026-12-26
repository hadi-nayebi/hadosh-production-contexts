import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene
for n in ['Dictionary | recto','Cover | Dictionary','Dictionary | lift or move this root']:
    o=bpy.data.objects[n]; print(n,o.type,o.parent.name if o.parent else None,[tuple(round(x,2) for x in o.matrix_world@Vector(c)) for c in (o.bound_box[0],o.bound_box[6])] if o.type=='MESH' else '')
    if o.animation_data and o.animation_data.action: print('  anim',[ (c.data_path,c.array_index,len(c.keyframe_points)) for c in o.animation_data.action.fcurves][:6])
o=bpy.data.objects['Dictionary | recto']
bb=[o.matrix_world@Vector(c) for c in o.bound_box]
for f in (219,1717):
    sc.frame_set(f)
    print(f,[ (round(w2c(sc,sc.camera,p).x*1280),round((1-w2c(sc,sc.camera,p).y)*720)) for p in bb])
