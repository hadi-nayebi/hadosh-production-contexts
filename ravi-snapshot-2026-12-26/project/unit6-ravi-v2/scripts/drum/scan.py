import bpy, json, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
s=bpy.context.scene; cam=s.camera; W,H=s.render.resolution_x,s.render.resolution_y
ob=bpy.data.objects
words=[o for o in ob if o.name.startswith('Drum ') and ' engraved ' in o.name]
wells=[ob['Drum %d well'%i] for i in (1,2,3)]
# cap metric
cu=bpy.data.curves.new('_m','FONT'); cu.body='HBE'; cu.font=words[0].data.font; cu.size=1; cu.align_y='TOP_BASELINE'
m=bpy.data.objects.new('_m',cu); s.collection.objects.link(m); bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); me=m.evaluated_get(dg).to_mesh(); CAP=max(v.co.y for v in me.vertices); m.evaluated_get(dg).to_mesh_clear()
bpy.data.objects.remove(m)
def px(p):
    c=w2c(s,cam,p); return (c.x*W,(1-c.y)*H)
res={}
for f in range(0, s.frame_end+1, 4):
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    row={}
    for o in words+wells:
        ev=o.evaluated_get(dg); al=ev.color[3]; sc=ev.matrix_world.to_scale()[0]
        if al<0.05 or sc<1e-6: continue
        me=ev.to_mesh(); pts=[px(ev.matrix_world@v.co) for v in me.vertices]
        ly=[v.co.y for v in me.vertices]; ev.to_mesh_clear()
        if not pts: continue
        xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
        d=dict(a=round(al,3),bb=[round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1)])
        if o.type=='FONT':
            lh=max(ly)-min(ly); d['cap']=round((max(ys)-min(ys))*o.data.size*CAP/lh,2) if lh else 0
        row[o.name]=d
    if row: res[f]=row
json.dump(res,open(sys.argv[-1],'w'))
print('SCAN',len(res))
