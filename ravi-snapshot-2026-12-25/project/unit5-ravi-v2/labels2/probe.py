import bpy
sc=bpy.context.scene; sc.frame_set(800)
for n in ['Axis word speed','Axis pill speed','Axis pill size','Axis pill history','Tag | speedboat \u2022 rim','Tag | speedboat \u2022 porcelain']:
    o=bpy.data.objects[n]; print('P',n,[round(c,3) for c in o.color],'flat',o.get('flat'),'bloom',o.get('bloom'))
sc.frame_set(500)
for n in ['Axis pill speed','Tag | speedboat \u2022 rim','Tag | speedboat \u2022 porcelain','Tag | speedboat \u2022 lettering']:
    o=bpy.data.objects[n]; print('P500',n,[round(c,3) for c in o.color],'flat',o.get('flat'),'bloom',o.get('bloom'))
