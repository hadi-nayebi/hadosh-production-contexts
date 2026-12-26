"""Express the U6 #14 grid frame in Unit 5 world coordinates at U5's last frame (camera-relative, rigid).
blender -b <U5 scene> -P u6frame_in_u5.py -- <bake-u6v5-log.json> <out.json>
Result: origin/axes/L for the U5 landed-map grid so its last frame is screen-identical to U6 f1."""
import sys, json, os
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
from mathutils import Vector, Matrix
import grid_prep as gp
og = gp.og
a = sys.argv[sys.argv.index('--') + 1:]
L6 = json.load(open(a[0]))['frame14']
sc = bpy.context.scene; END = int(os.environ.get('U5_END', sc.frame_end)); sc.frame_set(END)
M5 = sc.camera.matrix_world.copy(); M6 = Matrix(L6['cam_f1'])
T = M5 @ M6.inverted(); R = T.to_3x3().normalized()
o = T @ Vector(L6['origin']); axes = [list((R @ Vector(L6[k])).normalized()) for k in ('ax', 'ay', 'az')]
cf = og._cam_frame(sc.camera, sc)
scale6 = M6.to_scale(); scale5 = M5.to_scale()
out = dict(u5_frame=END, origin=list(o), ax=axes[0], ay=axes[1], az=axes[2], L=L6['L'],
           screen_origin=og._project(o, cf), screen_x=og._project(o + Vector(axes[0]) * L6['L'], cf),
           screen_y=og._project(o + Vector(axes[1]) * L6['L'], cf),
           lens_u5=sc.camera.data.lens, lens_u6=L6['lens'], sensor_u5=sc.camera.data.sensor_width, sensor_u6=L6['sensor'],
           cam_scale_u5=list(scale5), cam_scale_u6=list(scale6))
json.dump(out, open(a[1], 'w'), indent=1, default=str); print('U6FRAME IN U5', json.dumps(out, default=str))
