import bpy, json, re
sc=bpy.context.scene; out={}
for name in ('B013 | Card canoe','B013 | Card yacht','B013 | Card galleon','ID | canoe plaque','ID | yacht plaque','Ordinal | yacht plaque','Porcelain pin.043','Porcelain pin.070','Porcelain pin'):
    o=bpy.data.objects.get(name)
    if not o: out[name]='MISSING'; continue
    kids=[c.name+':'+c.type for c in o.children_recursive]
    fc={}
    for x in [o]+list(o.children_recursive):
        ad=x.animation_data
        if ad and ad.action:
            for c in ad.action.fcurves:
                if c.data_path in ('scale','color','hide_render'):
                    fc[x.name+' '+c.data_path+'[%d]'%c.array_index]=[(round(k.co[0]),round(k.co[1],4)) for k in c.keyframe_points][:8]
    out[name]=dict(type=o.type,hide_render=o.hide_render,scale=[round(v,5) for v in o.scale],loc=[round(v,3) for v in o.location],kids=kids[:12],nkids=len(kids),keys=fc)
print('S3'+json.dumps(out))
