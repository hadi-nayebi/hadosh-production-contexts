import bpy, json, math
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene; cam=sc.camera
W,H=1280,720
heads=[o for o in bpy.data.objects if o.name.startswith(('Head | ','Mean • head')) and o.type=='MESH']
res={}
for f in range(1,sc.frame_end+1,3):
    sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    for o in heads:
        oe=o.evaluated_get(dg)
        if o.hide_render or max(oe.matrix_world.to_scale())<1e-4: continue
        # alpha visibility via object color
        if len(o.color)==4 and o.color[3]<0.2: continue
        me=oe.to_mesh()
        pts=[]
        for v in me.vertices:
            p=w2c(sc,cam,oe.matrix_world@v.co)
            if p.z<=0: continue
            pts.append((p.x*W,(1-p.y)*H))
        oe.to_mesh_clear()
        if len(pts)<3: continue
        if not any(0<=x<=W and 0<=y<=H for x,y in pts): continue
        L=max(math.dist(a,b) for a in pts for b in pts)
        # width: extent perpendicular to the longest pair
        a,b=max(((a,b) for a in pts for b in pts),key=lambda ab:math.dist(*ab))
        ux,uy=(b[0]-a[0])/max(L,1e-9),(b[1]-a[1])/max(L,1e-9)
        pr=[(-uy*(x-a[0])+ux*(y-a[1])) for x,y in pts]
        Wd=max(pr)-min(pr)
        if L<14 or L<1.15*Wd:
            res.setdefault(o.name,[]).append((f,round(L,1),round(Wd,1)))
json.dump(res,open('/tmp/u5v2/endon.json','w'))
for k,v in res.items(): print('DOTLIKE',k,len(v),v[:3],v[-3:])
print('done')
