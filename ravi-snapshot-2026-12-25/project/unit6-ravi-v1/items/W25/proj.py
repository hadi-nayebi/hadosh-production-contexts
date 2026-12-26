import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene; sc.frame_set(1247); cam=sc.camera
def p(n):
    o=bpy.data.objects[n]; v=w2c(sc,cam,o.matrix_world.translation); return (round(v.x*1280),round((1-v.y)*720))
for n in ['Head | yacht','Head | runabout','Head | houseboat','Pin | yacht','Pin | runabout','Pin | houseboat','Voyage','Voyage pointer','Use 3','liner | rim','Follow houseboat']:
    o=bpy.data.objects[n]; print(n,p(n),'hide',o.hide_render,'scale',tuple(round(x,3) for x in o.matrix_world.to_scale()),'par',o.parent.name if o.parent else None)
o=bpy.data.objects['Voyage pointer']; print('ptr verts', [tuple(round(c,3) for c in (o.matrix_world@v.co)) for v in o.data.vertices][:4] if o.type=='MESH' else '')
for n in ['Voyage','Voyage pointer','Use 3']:
  o=bpy.data.objects[n]
  for fc in o.animation_data.action.fcurves:
    print(n,fc.data_path,fc.array_index,[(int(k.co[0]),round(k.co[1],3)) for k in fc.keyframe_points])
# key activity on arrows 1235-1265
for b in ['yacht','runabout','houseboat']:
  for part in ['Shaft','Head','Pin','Nucleus']:
    o=bpy.data.objects[part+' | '+b]
    for fc in o.animation_data.action.fcurves:
      vals=[fc.evaluate(f) for f in range(1235,1266)]
      if max(vals)-min(vals)>1e-5: print('MOVES',o.name,fc.data_path,fc.array_index,round(min(vals),4),round(max(vals),4))
