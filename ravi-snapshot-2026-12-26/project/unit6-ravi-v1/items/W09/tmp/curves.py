import bpy, json
# per frame F in [200,450]: objects whose any fcurve value differs between F and F+1
out={}
fcs=[]
for o in bpy.data.objects:
    ad=o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves: fcs.append((o.name,fc))
for m in bpy.data.materials:
    pass
for F in range(200,451):
    ch={}
    for n,fc in fcs:
        d=abs(fc.evaluate(F+1)-fc.evaluate(F))
        if d>1e-9: ch[n]=max(ch.get(n,0),d)
    out[F]=ch
json.dump(out,open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W09/tmp/curves.json','w'))
print('nfc',len(fcs), 'frame_end',bpy.context.scene.frame_end)
