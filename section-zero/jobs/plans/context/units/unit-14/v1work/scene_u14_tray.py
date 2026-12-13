# U14 P4/P13: three straight lit 3D arrows (tube + cone) from ONE origin at the tray's front-left corner:
# yellow along the tray's front edge, green along its left edge (into depth), blue straight up.
# Orthographic front camera (screen x = world X, screen up = world Z, 256 px per unit, origin at render centre), so each
# arrow's on-screen vector is set exactly from the tray corners found by visual grounding; the depth component (world Y)
# only shapes lighting/foreshortening of the tubes. RGBA, pasted 1:1 at 2048x1152 by panels_u14.py.
# Usage: blender -b --python this -- out.png xdx xdy ydx ydy zlen radius   (screen px, y up)
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; xdx, xdy, ydx, ydy, zl, rad = map(float, a[1:7]); PX = 256.0
DF = float(a[7]) if len(a) > 7 else 2.0   # depth factor: small keeps the cone side-on (P4 v2: 2.0 turned the toward-camera cone into a disc)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
sc.render.resolution_x = sc.render.resolution_y = 1024; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.color_mode = 'RGBA'
def mat(rgb, st):
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Emission Color'].default_value = (*rgb, 1)
    b.inputs['Emission Strength'].default_value = st; b.inputs['Roughness'].default_value = 0.25; return m
def arrow(v, rgb):
    v = Vector(v); L = v.length; d = v.normalized(); r = rad / PX; hl = min(r * 5, L * 0.3); q = d.to_track_quat('Z', 'Y')
    for prim, kw, loc in ((bpy.ops.mesh.primitive_cylinder_add, dict(radius=r, depth=L - hl), d * (L - hl) / 2),
                          (bpy.ops.mesh.primitive_cone_add, dict(radius1=r * 2.6, depth=hl), d * (L - hl / 2))):
        prim(location=loc, vertices=32, **kw); o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
        o.data.materials.append(mat(rgb, 1.3))
bpy.ops.mesh.primitive_uv_sphere_add(radius=rad * 1.6 / PX, location=(0, 0, 0)); bpy.context.object.data.materials.append(mat((1, 0.95, 0.8), 2))
arrow((xdx / PX, 0, xdy / PX), (1.0, 0.78, 0.2))                      # front edge of the tray
arrow((ydx / PX, DF * ydy / PX, ydy / PX), (0.35, 0.95, 0.5))   # left edge: screen-up = away from camera, screen-down = toward it (sign kept, fresh-check P4 v2)
arrow((0, -0.15 * zl / PX, zl / PX), (0.4, 0.75, 1.0))                 # straight up: the third direction
bpy.ops.object.light_add(type='SUN', location=(2, -3, 5)); bpy.context.object.data.energy = 3
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 1024 / PX
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = Vector((0, -10, 0)); co.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('RENDERED tray', out)
