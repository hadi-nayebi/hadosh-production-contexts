import bpy, json, sys, hashlib
from bpy_extras.object_utils import world_to_camera_view as w2c
s=bpy.context.scene; cam=s.camera; W,H=s.render.resolution_x,s.render.resolution_y; ob=bpy.data.objects
out=sys.argv[-1]; full='--full' in sys.argv
# signature of every fcurve key + static text sizes/bodies
h=hashlib.sha256(); txt={}
for o in sorted(ob,key=lambda o:o.name):
    ad=o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            h.update(('%s|%s|%d|'%(o.name,fc.data_path,fc.array_index)).encode())
            for k in fc.keyframe_points: h.update(('%.6f,%.9g;'%(k.co[0],k.co[1])).encode())
    if o.type=='FONT': txt[o.name]=[o.data.body,round(o.data.size,6),[round(c,4) for c in o.color]]
res={'sig':h.hexdigest(),'text':txt,'nobj':len(ob)}
if full:
    words=['Drum 1 engraved 00 size','Drum 2 engraved 00 age','Drum 3 engraved 00 speed','Drum 1 engraved 07 price','Drum 2 engraved 10 capacity','Drum 3 engraved 13 time aboard']
    cu=bpy.data.curves.new('_m','FONT'); cu.body='HBE'; cu.font=ob[words[0]].data.font; cu.size=1; cu.align_y='TOP_BASELINE'
    m=bpy.data.objects.new('_m',cu); s.collection.objects.link(m); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); me=m.evaluated_get(dg).to_mesh(); CAP=max(v.co.y for v in me.vertices); m.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(m)
    def px(p):
        c=w2c(s,cam,p); return (c.x*W,(1-c.y)*H)
    sc={}
    for f in range(96,1400):
        s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
        for n in words:
            o=ob[n]; ev=o.evaluated_get(dg); al=ev.color[3]
            if al<0.05 or ev.matrix_world.to_scale()[0]<1e-6: continue
            me=ev.to_mesh(); pts=[px(ev.matrix_world@v.co) for v in me.vertices]; ly=[v.co.y for v in me.vertices]; ev.to_mesh_clear()
            if not pts: continue
            xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; lh=max(ly)-min(ly)
            sc.setdefault(n,[]).append([f,round(al,3),round((max(ys)-min(ys))*o.data.size*CAP/lh,2),[round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1)]])
    res['scan']=sc
json.dump(res,open(out,'w'))
print('VERIFIED')
