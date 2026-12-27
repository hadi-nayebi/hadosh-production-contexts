import bpy, math
def curves(o):
    ad=o.animation_data
    return ad.action.fcurves if ad and ad.action else []
names=['Camera • continuou','Arc | canoe 16','Head | canoe','Shaft | canoe','Nucleus | canoe','Pin | canoe','Arc | carrack 32','Distant | hearth']
objs=[o for o in bpy.data.objects if any(o.name.startswith(n) for n in names)]
print([o.name for o in objs])
# all objects: for each frame count how many objects have any curve changing
allc=[(o.name,fc) for o in bpy.data.objects for fc in curves(o)]
import collections
prev=None
for f in range(1380,2060):
    row=[]
    for o in objs:
        s=0
        for fc in curves(o):
            s+=abs(fc.evaluate(f+1)-fc.evaluate(f))
        row.append(s)
    if f%2==0:
        print(f, ' '.join('%7.4f'%x for x in row))
