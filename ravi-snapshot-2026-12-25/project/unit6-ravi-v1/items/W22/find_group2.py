import bpy
def fcs(o):
    ad=o.animation_data; return list(ad.action.fcurves) if ad and ad.action else []
for n in ['Use 1','Arc 1 0','kayak | line','kayak | gold','Head | canoe','Shaft | kayak','Head | carrack','Head | cutter','cutter | line']:
    o=bpy.data.objects[n]
    for fc in fcs(o):
        fr=[f for f in range(1080,1212) if abs(fc.evaluate(f)-fc.evaluate(f-1))>1e-7]
        if fr: print(n,fc.data_path,fc.array_index,'chg',fr[0],'-',fr[-1],'n',len(fr),'v',[round(fc.evaluate(f),4) for f in (fr[0]-1,(fr[0]+fr[-1])//2,fr[-1])])
