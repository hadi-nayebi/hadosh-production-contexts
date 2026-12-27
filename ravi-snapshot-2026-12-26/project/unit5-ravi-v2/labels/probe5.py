import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene
for f in (500,800):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for n in ['Axis word speed','Axis pill speed','Axis word size','Axis pill size','Axis word history','Axis pill history','Tag | speedboat \u2022 rim','Tag | speedboat \u2022 lettering']:
        o=bpy.data.objects[n]; eo=o.evaluated_get(dg)
        pts=[w2c(sc,sc.camera,eo.matrix_world@Vector(c)) for c in eo.bound_box]
        xs=[p.x*1280 for p in pts]; ys=[(1-p.y)*720 for p in pts]
        print(f,n,[round(min(xs)),round(min(ys)),round(max(xs)),round(max(ys))],'col',[round(v,3) for v in o.color],'scale',[round(v,6) for v in o.scale])
