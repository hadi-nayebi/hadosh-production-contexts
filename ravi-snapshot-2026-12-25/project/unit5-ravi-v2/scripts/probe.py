import bpy, json, collections
sc=bpy.context.scene
print('scene',sc.name,sc.frame_start,sc.frame_end,sc.render.fps)
cnt=collections.Counter()
acts={}
for o in bpy.data.objects:
    ad=o.animation_data
    pre=o.name.split(' ')[0]
    cnt[pre]+=1
print(cnt.most_common(60))
# keys ranges per object name prefix
rng=collections.defaultdict(lambda:[1e9,-1e9,0])
for o in bpy.data.objects:
    ad=o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points:
                f=k.co[0]
                key=o.name[:18]
                r=rng[key]; r[0]=min(r[0],f); r[1]=max(r[1],f); r[2]+=1
for k,v in sorted(rng.items(), key=lambda x:x[1][0]):
    print('%-20s %7.1f %7.1f %d'%(k,v[0],v[1],v[2]))
print('images',[ (i.name,i.filepath,tuple(i.size)) for i in bpy.data.images])
print('cam',sc.camera.name)
