import bpy
for n in ['Shaft | runabout','Shaft | yacht','Shaft | houseboat','Pin | runabout']:
  fc=[f for f in bpy.data.objects[n].animation_data.action.fcurves if f.data_path=='color' and f.array_index==3][0]
  print(n,[(f,round(fc.evaluate(f),3)) for f in range(1180,1330,6)])
