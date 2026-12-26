"""Adapter 1 in an object/Cycles scene, workshop env (brass spindle Z). Renders one small frame."""
import sys, bpy
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path('/home/hatch/workspace/projects/section-zero-blender/kit')))
import origin_grid as og
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 3; sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.render.resolution_percentage = 100; sc.frame_end = 100
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (.02, .03, .04)
cd = bpy.data.cameras.new('c'); cd.lens = 35; cd.sensor_width = 36
cam = bpy.data.objects.new('Camera', cd); sc.collection.objects.link(cam); sc.camera = cam
eye = Vector((1.1, -3.9, 2.85)) * 1.6; cam.location = eye
cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (-eye).to_track_quat('-Z', 'Y')
AX = (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
sp = og.Spec(Vector((0, 0, 0)), AX, 1.29, 10, 40, 95, env='workshop', name='cycles')
rep = []
og.bake_objects(sc, [sp], shaft_floor=.6, report=rep)
sc.frame_set(59)
out = sys.argv[sys.argv.index('--') + 1]
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('CYCLES CHECK', rep, len([o for o in sc.objects if o.name.startswith('Origin grid')]))
