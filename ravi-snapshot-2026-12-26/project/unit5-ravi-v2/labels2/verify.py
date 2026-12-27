import bpy,json
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene
names=['Tag | speedboat \u2022 lettering','Tag | speedboat \u2022 porcelain','Tag | speedboat \u2022 rim','Tag | speedboat \u2022 leader',
'Tag | houseboat \u2022 lettering','Tag | houseboat \u2022 porcelain','Tag | houseboat \u2022 rim','Tag | houseboat \u2022 leader',
'Axis word speed','Axis pill speed','Axis word size','Axis pill size','Axis word history','Axis pill history']
out={}
for n in names:
    o=bpy.data.objects[n]
    out[n]=dict(body=getattr(o.data,'body',None),font=(o.data.font.name if o.type=='FONT' and o.data.font else None),
      keys={f"{fc.data_path}[{fc.array_index}]":[round(k.co.x) for k in fc.keyframe_points] for fc in o.animation_data.action.fcurves},
      alpha=[round(k.co.y,4) for fc in o.animation_data.action.fcurves if fc.data_path=='color' and fc.array_index==3 for k in fc.keyframe_points])
# visible bbox extremes per object over its range
for n in names:
    o=bpy.data.objects[n]; lo=[1e9,1e9]; hi=[-1e9,-1e9]
    for f in range(360,880,5):
        sc.frame_set(f)
        if o.color[3]<0.5 or o.scale.x==0: continue
        dg=bpy.context.evaluated_depsgraph_get(); eo=o.evaluated_get(dg)
        pts=[w2c(sc,sc.camera,eo.matrix_world@Vector(c)) for c in eo.bound_box]
        xs=[p.x*1280 for p in pts]; ys=[(1-p.y)*720 for p in pts]
        lo=[min(lo[0],min(xs)),min(lo[1],min(ys))]; hi=[max(hi[0],max(xs)),max(hi[1],max(ys))]
    out[n]['visible_bbox']=[round(lo[0]),round(lo[1]),round(hi[0]),round(hi[1])]
json.dump(out,open('labels2/verify.json','w'),indent=1)
for n in names: print(n,out[n]['body'],out[n]['font'],out[n]['visible_bbox'])
print('frames',sc.frame_start,sc.frame_end,'objects',len(bpy.data.objects))
