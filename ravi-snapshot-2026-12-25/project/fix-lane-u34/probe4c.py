import bpy,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
s=bpy.context.scene;O=bpy.data.objects;W,H=1280,720
def rect(ob):
    if ob.type not in('MESH','CURVE','FONT') or ob.hide_render or ob.matrix_world.to_scale().length<1e-4: return None
    pts=[w2c(s,s.camera,ob.matrix_world@Vector(c)) for c in ob.bound_box]
    if any(p.z<=0 for p in pts): return None
    xs=[p.x*W for p in pts];ys=[(1-p.y)*H for p in pts]
    return [round(min(xs)),round(min(ys)),round(max(xs)),round(max(ys))]
out={}
for f in (1101,1250):
    s.frame_set(f)
    r={}
    for ob in O:
        try: vis=ob.visible_get()
        except: vis=True
        if ob.name.startswith('Clear plate'): continue
        rr=rect(ob)
        if rr and rr[2]>0 and rr[0]<W and rr[3]>0 and rr[1]<H and (rr[2]-rr[0])*(rr[3]-rr[1])<200000:
            # skip background/set
            r[ob.name]=rr
    out[f]=r
s.frame_set(1101)
p=O['Fleet | Cutter']
out['fleet']={'dims':list(p.dimensions),'wscale':list(p.matrix_world.to_scale()),'loc':list(p.matrix_world.translation)}
json.dump(out,open('probe4c.json','w'));print('DONE',len(out[1101]))
