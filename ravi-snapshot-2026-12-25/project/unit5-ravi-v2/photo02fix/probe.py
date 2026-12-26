import bpy,json
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene
res={}
for f in (545,560,640,690,700):
    sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    vis=[]
    for o in sc.objects:
        if o.type not in ('MESH','FONT','CURVE'): continue
        eo=o.evaluated_get(dg)
        if eo.hide_render: continue
        a=eo.color[3]
        if a<0.02: continue
        if eo.matrix_world.to_scale().length<1e-6: continue
        pts=[w2c(sc,sc.camera,eo.matrix_world@Vector(c)) for c in eo.bound_box]
        if all(p.z<0 for p in pts): continue
        xs=[p.x*1280 for p in pts]; ys=[(1-p.y)*720 for p in pts]
        if max(xs)<0 or min(xs)>1280 or max(ys)<0 or min(ys)>720: continue
        vis.append((o.name,round(a,2),[round(min(xs)),round(min(ys)),round(max(xs)),round(max(ys))],o.parent.name if o.parent else None))
    res[f]=vis
    print('F',f,len(vis))
json.dump(res,open('probe.json','w'),indent=0)
