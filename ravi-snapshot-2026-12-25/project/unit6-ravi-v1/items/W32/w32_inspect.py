import bpy,sys
for n in ['Step • original • shaft','Step • original • head']:
    o=bpy.data.objects[n]
    print(n, dict(o.items()) if hasattr(o,'items') else '', tuple(o.color))
    ad=o.animation_data
    for fc in (ad.action.fcurves if ad and ad.action else []):
        ks=[k.co[0] for k in fc.keyframe_points]
        print(' ',fc.data_path,fc.array_index,len(ks),min(ks),max(ks),[round(fc.evaluate(f),4) for f in (1504,1535,1539,1545,1551,1559,1565,1646)])
        inr=[k.co for k in fc.keyframe_points if 1535<=k.co[0]<=1565]
        print('   keys1535-65',len(inr), sorted(set(round(c[1],5) for c in inr)))
