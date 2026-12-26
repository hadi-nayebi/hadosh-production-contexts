import bpy
names=['houseboat | line','cutter | line','Role houseboat','ID houseboat','Head | canoe','ID houseboat • leader']
for n in names:
    o=bpy.data.objects.get(n)
    if not o or not o.animation_data: print(n,'none');continue
    for fc in o.animation_data.action.fcurves:
        vals=[fc.evaluate(F) for F in range(360,446)]
        if max(vals)-min(vals)>1e-9:
            print(n,fc.data_path,fc.array_index,' '.join('%d:%.4f'%(F,fc.evaluate(F)) for F in range(360,446,3)))
