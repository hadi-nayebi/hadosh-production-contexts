import bpy
sc=bpy.context.scene
print('SCENE',sc.name,sc.render.resolution_x,sc.render.resolution_y,'cam',sc.camera.name if sc.camera else None)
for o in bpy.data.objects:
    print('OBJ',o.name,o.type,tuple(round(v,3) for v in o.location),tuple(round(v,3) for v in o.rotation_euler),tuple(round(v,3) for v in o.dimensions),[c.name for c in o.users_collection])
for c in bpy.data.cameras: print('CAM',c.name,c.type,c.lens,c.sensor_width,c.ortho_scale,c.shift_x,c.shift_y)
for l in bpy.data.lights: print('LIGHT',l.name,l.type,l.energy)
for i in bpy.data.images: print('IMG',i.name,i.filepath,i.size[:],bool(i.packed_file))
