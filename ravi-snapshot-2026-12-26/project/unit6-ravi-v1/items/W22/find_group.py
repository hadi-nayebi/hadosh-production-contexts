import bpy
def fcs(o):
    ad=o.animation_data; return list(ad.action.fcurves) if ad and ad.action else []
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    ch=[]
    for fc in fcs(o):
        prev=None; fr=[]
        for f in range(1,2200):
            v=fc.evaluate(f)
            if prev is not None and abs(v-prev)>1e-7: fr.append(f)
            prev=v
        if fr: ch.append((fc.data_path,fc.array_index,fr))
    if not ch: continue
    allf=sorted(set(f for _,_,fr in ch for f in fr))
    if any(1095<=f<=1135 for f in allf):
        # summarize ranges
        rs=[];s=allf[0];p=s
        for f in allf[1:]:
            if f!=p+1: rs.append((s,p)); s=f
            p=f
        rs.append((s,p))
        print('OBJ',repr(o.name),o.type,'parent=',o.parent.name if o.parent else None,'ranges',rs)
