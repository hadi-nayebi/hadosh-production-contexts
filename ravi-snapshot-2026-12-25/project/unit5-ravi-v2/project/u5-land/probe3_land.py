import bpy
from bpy_extras.object_utils import world_to_camera_view
def show(tag):
    s=bpy.context.scene; cam=s.camera; s.frame_set(475); bpy.context.view_layer.update()
    print('SCENE',tag,s.frame_start,s.frame_end)
    for name in ('Tag | speedboat • lettering','Tag | speedboat • porcelain','Tag | speedboat • rim','Tag | houseboat • lettering','Tag | houseboat • porcelain','Tag | houseboat • rim'):
        o=bpy.data.objects.get(name)
        if not o: print(tag,name,'MISSING'); continue
        p=world_to_camera_view(s,cam,o.matrix_world.translation)
        print(tag,repr(name),'px',round(p.x*1280),round((1-p.y)*720),'depth',round(p.z,4),
              'loc',[round(v,4) for v in o.matrix_world.translation],'scale',[round(v,6) for v in o.scale],
              'dims',[round(v,4) for v in o.dimensions],'color',[round(v,3) for v in o.color])
show('v7w1')
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/Direction-05-Ravi-v6.blend')
show('v6')
