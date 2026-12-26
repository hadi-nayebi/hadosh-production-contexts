import bpy,json
s=bpy.context.scene;O=bpy.data.objects;cam=s.camera
out={'cam':cam.name}
for o in O:
    a=o;chain=[]
    while a:
        chain.append(a.name); a=a.parent
    if cam.name in chain[1:] or any(getattr(c,'target',None)==cam for c in o.constraints):
        ad=o.animation_data; ks={}
        if ad and ad.action:
            for c in ad.action.fcurves:
                fr=[p.co[0] for p in c.keyframe_points]; ks[f"{c.data_path}[{c.array_index}]"]=[len(fr),min(fr),max(fr)]
        out[o.name]={'type':o.type,'chain':chain,'keys':ks,'hide_render':o.hide_render}
for f in (1,100,300,600,1000,1500,1962):
    s.frame_set(f)
    out.setdefault('vis',{})[f]={n:[round(v,4) for v in O[n].matrix_world.to_scale()] for n in out if n not in('cam','vis')}
json.dump(out,open('probe4w.json','w'),indent=0);print('DONE')
