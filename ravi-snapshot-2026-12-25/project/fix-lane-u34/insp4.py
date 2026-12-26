import bpy,re,json
from mathutils import Vector
s=bpy.context.scene;O=bpy.data.objects
def keys(idb,filt=None):
    ad=idb.animation_data
    out={}
    if ad and ad.action:
        for c in ad.action.fcurves:
            if filt and not re.search(filt,c.data_path): continue
            out[f"{c.data_path}[{c.array_index}]"]=[(round(p.co[0],1),round(p.co[1],4)) for p in c.keyframe_points][:40]
    return out
print("FRAMES",s.frame_start,s.frame_end,len(O))
for pat in [r'^B037 \| (Suspended|History)',r'^B036',r'Principal measure',r'^Grid',r'Indicator',r'Bracket',r'B043',r'Function \| Patrol',r'\| cutter$',r'\| houseboat$',r'\| speedboat$',r'\| yacht$',r'\| hovercraft$',r'\| galleon$',r'FOURTH|SPEED|\?']:
    for o in O:
        if re.search(pat,o.name):
            s.frame_set(1100)
            print("OBJ",o.name,o.type,"par=",o.parent.name if o.parent else None,"w1100=",[round(v,3) for v in o.matrix_world.translation],"hide_r",o.hide_render)
            k=keys(o)
            for kk,v in k.items(): print("   ",kk,len(v),v[:12])
