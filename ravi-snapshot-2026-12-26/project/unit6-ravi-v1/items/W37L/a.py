import bpy
s=bpy.context.scene;o=bpy.data.objects['Long label'];vals=[]
for f in range(1905,1945,1): s.frame_set(f); vals.append((f,round(o.color[3],3)))
print('ALPHA',vals)
