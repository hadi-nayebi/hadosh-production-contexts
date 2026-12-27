import bpy
for n in ['Head | canoe','Head | cutter']:
    o=bpy.data.objects[n]; fc=[c for c in o.animation_data.action.fcurves if c.data_path=='color' and c.array_index==3][0]
    sc=[c for c in o.animation_data.action.fcurves if c.data_path=='scale' and c.array_index==0][0]
    print(n,'alpha',[(f,round(fc.evaluate(f),3)) for f in range(1083,1212,4)])
    print(n,'scale peak', max(range(1080,1212),key=lambda f:sc.evaluate(f)))
for n in ['Arc 1 0','Arc 1 5','Arc 1 11','Use 1']:
    o=bpy.data.objects[n]
    for c in o.animation_data.action.fcurves:
        if c.data_path=='color' and c.array_index==3: print(n,'a',[(f,round(c.evaluate(f),3)) for f in range(1103,1127)])
