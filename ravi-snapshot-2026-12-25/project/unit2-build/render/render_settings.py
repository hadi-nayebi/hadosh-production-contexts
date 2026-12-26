import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import render_preset
sc = bpy.context.scene
render_preset.apply(sc, threads=2)
r = sc.render
r.filepath = '//render-gen/f_'
r.use_overwrite = False
r.use_placeholder = True
r.use_file_extension = True
print("RENDER SETUP", r.filepath, sc.frame_start, sc.frame_end, flush=True)
