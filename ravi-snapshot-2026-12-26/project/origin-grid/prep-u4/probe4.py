import bpy, json
r={}
def walk(o,d=0,acc=None):
    for c in o.children:
        me=c.data if c.type=='MESH' else None
        b=None
        if me:
            vs=[v.co for v in me.vertices]; b=[(round(min(v[i] for v in vs),3),round(max(v[i] for v in vs),3)) for i in range(3)]
        acc.append((d,c.name,c.type,[round(x,3) for x in c.location],[round(x,3) for x in c.rotation_euler],b,(me.name if me else None),len(me.vertices) if me else 0,[m.name for m in me.materials] if me else [], me.users if me else 0))
        walk(c,d+1,acc)
for n in ["B037 | History","B037 | Size"]:
    acc=[]; walk(bpy.data.objects[n],0,acc); r[n]=acc
for n in ["History axis","Major axis","Major axis.001","Size axis"]:
    o=bpy.data.objects.get(n)
    if o: r[n]={"parent":o.parent.name if o.parent else None,"type":o.type}
m=bpy.data.materials
for o in bpy.data.objects:
    pass
json.dump(r,open("/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep-u4/probe4.json","w"),indent=0)
