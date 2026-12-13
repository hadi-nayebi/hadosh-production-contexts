# U14 P4/P13: three straight lit 3D arrows (tube + cone) from ONE origin: two lying in the tray plane, one rising straight up.
# Transparent RGBA render, composited onto the empty-tray workshop panel by panels_u14.py. Usage: blender -b --python this -- out.png
import bpy, sys, math
from mathutils import Vector
out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
sc.render.resolution_x = sc.render.resolution_y = 1024; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.color_mode = 'RGBA'
def mat(rgb, st):
    m = bpy.data.materials.new('m'); m.use_nodes = True; n = m.node_tree.nodes; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Emission Color'].default_value = (*rgb, 1)
    b.inputs['Emission Strength'].default_value = st; b.inputs['Roughness'].default_value = 0.25; return m
def arrow(d, rgb, L):
    d = Vector(d).normalized(); r = 0.045; hl = 0.22
    q = d.to_track_quat('Z', 'Y')
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L - hl, location=d * (L - hl) / 2, vertices=32)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.data.materials.append(mat(rgb, 1.3))
    bpy.ops.mesh.primitive_cone_add(radius1=r * 2.6, depth=hl, location=d * (L - hl / 2), vertices=32)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.data.materials.append(mat(rgb, 1.3))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(0, 0, 0)); bpy.context.object.data.materials.append(mat((1, 0.95, 0.8), 4))
arrow((1, 0, 0), (1.0, 0.78, 0.2), 1.6)    # along the tray
arrow((0, 1, 0), (0.35, 0.95, 0.5), 1.1)   # into the tray (depth)
arrow((0, 0, 1), (0.4, 0.75, 1.0), 1.25)   # straight up: the third direction
bpy.ops.object.light_add(type='SUN', location=(2, -3, 5)); bpy.context.object.data.energy = 3
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
cam.lens = 50; co.location = Vector((0.9, -4.6, 4.2)); co.rotation_euler = (math.radians(48), 0, 0)
sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('RENDERED tray')
