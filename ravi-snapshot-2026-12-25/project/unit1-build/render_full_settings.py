import bpy
r=bpy.context.scene.render
r.filepath='//render-gen/f_'
r.use_overwrite=False
r.use_placeholder=True
r.use_file_extension=True
print("RENDER SETUP", r.filepath, flush=True)
