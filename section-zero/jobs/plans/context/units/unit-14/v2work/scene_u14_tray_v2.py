# U14 v2 tray arrows: straight lit 3D arrows (tube + cone, Principled + key/rim/fill, L-522) from ONE origin, rendered with an
# orthographic front camera at 256 px/unit on a 2048x2048 transparent canvas, origin at the canvas centre (1024,1024).
# Each arrow's ON-SCREEN vector (px, y up) comes from grounded tray corners; 'depth' only tilts the tube in world Y for lighting.
# Usage: blender -b --disable-autoexec --python this -- out.png spec.json   (spec: {"rad": px, "arrows": [{"v":[dx,dy],"depth":k,"col":[r,g,b]}]})
import bpy, sys, math, json
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; spec = json.load(open(a[1])); PX = 256.0; RES = 2048; rad = spec['rad']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 192; sc.cycles.device = 'CPU'; sc.cycles.use_auto_tile = True; sc.cycles.tile_size = 256
sc.cycles.use_denoising = False   # 09:52: 2048² + OIDN was SIGKILLed (rc 137, OOM at 1.9 GB free); 192 samples + 256 tiles instead
sc.render.resolution_x = sc.render.resolution_y = RES; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.color_mode = 'RGBA'
def mat(rgb, st):
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Emission Color'].default_value = (*rgb, 1)
    b.inputs['Emission Strength'].default_value = st; b.inputs['Roughness'].default_value = 0.25
    b.inputs['Coat Weight'].default_value = 0.6; b.inputs['Coat Roughness'].default_value = 0.08; return m
def arrow(v, rgb):
    v = Vector(v); L = v.length; d = v.normalized(); r = rad / PX; hl = min(r * 5, L * 0.3); q = d.to_track_quat('Z', 'Y')
    for prim, kw, loc in ((bpy.ops.mesh.primitive_cylinder_add, dict(radius=r, depth=L - hl), d * (L - hl) / 2),
                          (bpy.ops.mesh.primitive_cone_add, dict(radius1=r * 2.6, depth=hl), d * (L - hl / 2))):
        prim(location=loc, vertices=32, **kw); o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
        o.data.materials.append(mat(rgb, 0.25))
bpy.ops.mesh.primitive_uv_sphere_add(radius=rad * 1.6 / PX, location=(0, 0, 0)); bpy.context.object.data.materials.append(mat((1, 0.95, 0.8), 2))
for ar in spec['arrows']:
    dx, dy = ar['v']; arrow((dx / PX, ar.get('depth', 1.0) * dy / PX, dy / PX), ar['col'])
def sun(d, e, ang):
    ld = bpy.data.lights.new('s', 'SUN'); ld.energy = e; ld.angle = math.radians(ang); ob = bpy.data.objects.new('s', ld); sc.collection.objects.link(ob)
    ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = Vector(d).normalized().to_track_quat('-Z', 'Y')
sun((0.5, 0.6, -0.7), 4.0, 4); sun((-0.4, -1.0, -0.2), 3.0, 2); sun((-0.6, 0.4, 0.3), 0.8, 20)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = RES / PX
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = Vector((0, -10, 0)); co.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('RENDERED tray', out)
