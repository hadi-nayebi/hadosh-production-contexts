import bpy, sys, os
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import render_preset
sc = bpy.context.scene
render_preset.apply(sc, threads=2)
sc.render.resolution_percentage = 100
sc.frame_set(359)
out = '/home/hatch/workspace/your_files/unit6-c1/Unit-06-C1-still-f0359.png'
os.makedirs(os.path.dirname(out), exist_ok=True)
sc.render.filepath = out
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('STILL', out, sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples)
