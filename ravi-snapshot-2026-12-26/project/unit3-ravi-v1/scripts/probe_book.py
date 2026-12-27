import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene
def px(p,f):
    sc.frame_set(f); v=w2c(sc,sc.camera,p); return round(v.x*1280),round((1-v.y)*720)
for f in (219,693,911,1717,2539):
    sc.frame_set(f); cam=sc.camera
    print('F',f,'cam loc',tuple(round(x,2) for x in cam.matrix_world.translation),'up',tuple(round(x,3) for x in (cam.matrix_world.to_3x3()@Vector((0,1,0)))))
    for p in [(-1.58,0.3,0.4),(-1.58,0.8,0.4),(-1.58,1.3,0.4),(-1.58,1.8,0.4),(-2.0,0.22,0.4),(-2.6,0.22,0.4),(-1.58,0.25,0.62)]:
        print('   ',p,px(Vector(p),f))
    for n in ['Caption | galleon','Caption | yacht','Caption | runabout','Caption | canoe','Caption | kayak','Word | coracle','Word | speedboat','Word | longship']:
        print('   ',n,px(bpy.data.objects[n].matrix_world.translation,f))
