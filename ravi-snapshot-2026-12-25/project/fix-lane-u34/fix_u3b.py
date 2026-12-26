"""FA-J19 B023 history heads: standard ratio, rest on tray (in place on v7)."""
import bpy,json
from mathutils import Vector
s=bpy.context.scene;O=bpy.data.objects
log={}
for name in ('Arrowhead','Arrowhead.001'):
    o=O[name]; assert o.parent.name.startswith('B023 | Read history'),o.parent.name
    # mesh users: copy if shared
    users=[x.name for x in O if x.type=='MESH' and x.data==o.data]
    if len(users)>1: o.data=o.data.copy()
    vs=[v.co for v in o.data.vertices]
    ext=[max(v[i] for v in vs)-min(v[i] for v in vs) for i in range(3)]
    li=ext.index(max(ext)); rad=max(ext[i] for i in range(3) if i!=li)/2
    target=0.268*0.038/0.154/2*2/2  # base radius = length * (boat base/length) / ... see below
    target=0.268*(0.076/0.154)/2
    f=target/rad
    for v in o.data.vertices:
        for i in range(3):
            if i!=li: v.co[i]*=f
    o.data.update()
    log[name]={'users':users,'rad_before':round(rad,4),'rad_after':round(target,4),'length':round(max(ext),3)}
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True,copy=False)
print('RESULT'+json.dumps(log))
