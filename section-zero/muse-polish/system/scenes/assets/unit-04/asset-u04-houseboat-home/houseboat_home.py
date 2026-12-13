import bpy, math, os
from mathutils import Vector, Quaternion

OUT = os.environ.get("HB_OUT", "/tmp/hb_out")
FRAMES = [int(x) for x in os.environ.get("HB_FRAMES", "0,9,18").split(",")]
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 24
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.07
sc.cycles.use_denoising = True
sc.cycles.device = 'CPU'
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = 420, 280
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.85, 0.80, 0.72, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.55

def mat(name, rgb, rough=0.28, metal=0.0, emit=None, emit_s=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    if "Specular IOR Level" in b.inputs: b.inputs["Specular IOR Level"].default_value = 0.6
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_s
    if alpha < 1.0:
        m.surface_render_method = 'DITHERED'
    return m

TEAL  = mat("ceramic-teal", (0.05, 0.42, 0.40), 0.22)
DTEAL = mat("deep-teal",    (0.03, 0.28, 0.29), 0.28)
CREAM = mat("cabin-cream",  (0.93, 0.87, 0.72), 0.38)
DECK  = mat("deck-cream",   (0.90, 0.84, 0.70), 0.45)
BRASS = mat("brass",        (0.55, 0.38, 0.14), 0.35, 0.6)
LIT   = mat("lit-porthole", (1.0, 0.72, 0.30), 0.25, emit=(1.0, 0.62, 0.22), emit_s=2.6)
GREY  = mat("chimney-grey", (0.42, 0.43, 0.44), 0.45)
TERRA = mat("terracotta",   (0.62, 0.30, 0.16), 0.55)
LEAF  = mat("leaf-green",   (0.16, 0.45, 0.20), 0.5)
LEAF2 = mat("leaf-light",   (0.30, 0.60, 0.26), 0.5)
WOOD  = mat("post-wood",    (0.45, 0.30, 0.17), 0.6)
CLOTH1= mat("cloth-white",  (0.96, 0.95, 0.92), 0.8)
CLOTH2= mat("cloth-blue",   (0.62, 0.76, 0.88), 0.8)
CLOTH3= mat("cloth-cream",  (0.94, 0.88, 0.74), 0.8)
SMOKE = mat("smoke",        (0.92, 0.92, 0.94), 1.0, alpha=0.38)
SMOKE2= mat("smoke-faint",  (0.94, 0.94, 0.96), 1.0, alpha=0.22)

# ---- barge hull loft (panel P13: blunt teal hull, deck cream), bow/stern rounded
ST = [(-1.62,0.34,0.30,-0.06),(-1.52,0.47,0.30,-0.22),(-1.20,0.54,0.30,-0.31),
      (-0.70,0.57,0.30,-0.34),(-0.10,0.58,0.30,-0.34),(0.50,0.57,0.30,-0.33),
      (1.00,0.54,0.305,-0.30),(1.38,0.46,0.32,-0.20),(1.60,0.30,0.34,-0.04),
      (1.68,0.06,0.36,0.18)]
def section(hw, deck, keel):
    prof = [(-1.0,deck),(-1.0,deck-0.14),(-0.97,deck-0.30),(-0.86,keel+0.12),
            (-0.58,keel+0.03),(0.0,keel),(0.58,keel+0.03),(0.86,keel+0.12),
            (0.97,deck-0.30),(1.0,deck-0.14),(1.0,deck)]
    return [(f*hw, z) for f, z in prof]

verts, faces, rings = [], [], []
for x, hw, deck, keel in ST:
    ring = []
    for y, z in section(hw, deck, keel):
        ring.append(len(verts)); verts.append((x, y, z))
    rings.append(ring)
n = len(rings[0])
for a, b in zip(rings, rings[1:]):
    for i in range(n-1):
        faces.append((a[i], b[i], b[i+1], a[i+1]))
faces.append(tuple(reversed(rings[0])))
for a, b in zip(rings, rings[1:]):
    faces.append((a[0], a[-1], b[-1], b[0]))
me = bpy.data.meshes.new("hull"); me.from_pydata(verts, [], faces); me.update()
hull = bpy.data.objects.new("hull", me); sc.collection.objects.link(hull)
hull.data.materials.append(TEAL)
for p in me.polygons: p.use_smooth = True

def box(name, loc, dims, material, bevel=0.05):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.active_object; o.name = name; o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("bev", 'BEVEL'); mod.width = bevel; mod.segments = 3
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=mod.name)
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    return o

def cyl(name, loc, r, h, material, rot=(0,0,0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=24)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, location=loc, rotation=rot, vertices=24)
    o = bpy.context.active_object; o.name = name
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    return o

def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=loc, segments=24, ring_count=16)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    return o

# deck inset + gunwale rim tube
box("deck", (0.0, 0, 0.315), (3.05, 0.94, 0.05), DECK, 0.02)
curve = bpy.data.curves.new("rim", 'CURVE'); curve.dimensions = '3D'
curve.bevel_depth = 0.028; curve.bevel_resolution = 3
sp = curve.splines.new('POLY')
edge = [(x, -hw, deck+0.01) for x, hw, deck, keel in ST] + \
       [(x, hw, deck+0.01) for x, hw, deck, keel in reversed(ST)]
sp.points.add(len(edge)-1)
for p, co in zip(sp.points, edge): p.co = (*co, 1)
sp.use_cyclic_u = True
rim = bpy.data.objects.new("rim", curve); sc.collection.objects.link(rim)
rim.data.materials.append(DTEAL)

def porthole(x, y, z, r=0.105):
    # brass rim torus + warm lit disc, facing outward (+/-Y)
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.022,
        major_segments=28, minor_segments=10, location=(x, y, z),
        rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.data.materials.append(BRASS)
    for p in o.data.polygons: p.use_smooth = True
    cyl("lit", (x, y, z), r*0.92, 0.03, LIT, (math.radians(90), 0, 0))

# 3 warm lit hull portholes each side (panel P13)
for side in (-1, 1):
    for px in (-0.72, 0.0, 0.72):
        porthole(px, side*0.565, 0.02, 0.105)

# cabin (cream, left of centre as panel), teal roof slab
box("cabin", (-0.52, 0, 0.66), (1.35, 0.78, 0.66), CREAM, 0.08)
box("roof",  (-0.52, 0, 1.03), (1.52, 0.92, 0.10), TEAL, 0.045)
for side in (-1, 1):
    for px in (-0.82, -0.30):
        porthole(px, side*0.395, 0.70, 0.10)
# cabin door on right face
box("door", (0.17, -0.12, 0.62), (0.03, 0.30, 0.56), DTEAL, 0.02)

# chimney on roof (left) + curling smoke puffs
cyl("chimney", (-1.02, 0.10, 1.22), 0.075, 0.30, GREY)
cyl("chimneytop", (-1.02, 0.10, 1.38), 0.09, 0.05, DTEAL)
sphere("smoke1", (-1.02, 0.10, 1.55), (0.10, 0.10, 0.13), SMOKE)
sphere("smoke2", (-0.94, 0.10, 1.76), (0.15, 0.14, 0.17), SMOKE)
sphere("smoke3", (-0.78, 0.10, 1.98), (0.21, 0.19, 0.20), SMOKE2)
sphere("smoke4", (-0.56, 0.10, 2.14), (0.27, 0.24, 0.22), SMOKE2)

# potted plant on roof (panel: beside chimney)
cyl("pot", (-0.55, -0.08, 1.16), 0.085, 0.17, TERRA, r2=0.115)
cyl("potrim", (-0.55, -0.08, 1.25), 0.12, 0.04, TERRA)
sphere("leaf1", (-0.55, -0.08, 1.42), (0.16, 0.15, 0.17), LEAF)
sphere("leaf2", (-0.66, -0.02, 1.34), (0.11, 0.10, 0.11), LEAF2)
sphere("leaf3", (-0.44, -0.14, 1.36), (0.11, 0.10, 0.12), LEAF2)
sphere("leaf4", (-0.55, -0.08, 1.56), (0.10, 0.09, 0.11), LEAF)

# washing line: two deck posts right of cabin, line + 3 cloths (panel P13)
for px in (0.42, 1.42):
    cyl("post", (px, 0.05, 0.78), 0.025, 0.92, WOOD)
    cyl("cross", (px, 0.05, 1.20), 0.016, 0.34, WOOD, (math.radians(90), 0, 0))
line = bpy.data.curves.new("line", 'CURVE'); line.dimensions = '3D'
line.bevel_depth = 0.008; line.bevel_resolution = 2
sp2 = line.splines.new('POLY'); sp2.points.add(2)
for p, co in zip(sp2.points, [(0.42, 0.05, 1.23), (0.92, 0.05, 1.17), (1.42, 0.05, 1.23)]):
    p.co = (*co, 1)
lo = bpy.data.objects.new("line", line); sc.collection.objects.link(lo)
lo.data.materials.append(GREY)

def cloth(name, cx, w, h, material, phase):
    # wavy hanging cloth: grid plane, top edge on the line, gentle billow
    segx, segz = 8, 6
    vs, fs = [], []
    for j in range(segz+1):
        v = j/segz
        for i in range(segx+1):
            u = i/segx
            x = cx + (u-0.5)*w
            z = 1.21 - v*h - 0.03*math.sin(u*math.pi)  # slight sag
            y = 0.05 + 0.055*math.sin(u*math.pi*2+phase)*v - 0.03*v
            vs.append((x, y, z))
    for j in range(segz):
        for i in range(segx):
            a = j*(segx+1)+i; b = a+1; c = a+segx+1; d = c+1
            fs.append((a, c, d, b))
    m = bpy.data.meshes.new(name); m.from_pydata(vs, [], fs); m.update()
    o = bpy.data.objects.new(name, m); sc.collection.objects.link(o)
    o.data.materials.append(material)
    sol = o.modifiers.new("sol", 'SOLIDIFY'); sol.thickness = 0.012
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=sol.name)
    for p in m.polygons: p.use_smooth = True
    # two pegs
    for dx in (-w/2+0.03, w/2-0.03):
        box("peg", (cx+dx, 0.05, 1.24), (0.025, 0.025, 0.07), WOOD, 0.005)
cloth("cloth1", 0.62, 0.26, 0.34, CLOTH1, 0.0)
cloth("cloth2", 0.93, 0.24, 0.30, CLOTH2, 1.7)
cloth("cloth3", 1.22, 0.26, 0.36, CLOTH3, 3.4)

# ---- lights (same houseboat/cutter look) + warm point for lit portholes
def light(name, typ, loc, energy, color, size=4):
    d = bpy.data.lights.new(name, typ); d.energy = energy; d.color = color
    if typ == 'AREA': d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc
    sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0,0,0.3)) - Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
light("key", 'AREA', (-4.5, -5.5, 6.5), 900, (1.0, 0.92, 0.80), 5)
light("fill", 'AREA', (5.5, -4.0, 2.0), 260, (0.85, 0.90, 1.0), 6)
light("rim", 'AREA', (1.0, 5.5, 4.5), 500, (1.0, 0.95, 0.85), 4)
light("warm", 'POINT', (0.0, -1.6, 0.6), 6, (1.0, 0.65, 0.30))

cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 52
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam)
sc.camera = cam

AXIS = [-26.5,-23.2,-19.9,-16.7,-13.6,-10.6,-7.8,-5.2,-2.8,-0.8,1.1,2.6,3.9,4.8,5.3,5.5,5.3,4.9,4.1]
for i in FRAMES:
    t = i / 18.0
    elev = math.radians(52 - 44 * (t ** 0.9))
    azim = math.radians(17 - 8 * t)
    dist = 6.9 - 0.15 * t   # slightly further: smoke/washing headroom
    target = Vector((0.0, 0.0, 0.62 - 0.08 * t))
    pos = target + Vector((dist*math.cos(elev)*math.sin(azim),
                           -dist*math.cos(elev)*math.cos(azim),
                           dist*math.sin(elev)))
    cam.location = pos
    q = (target - pos).to_track_quat('-Z', 'Y')
    roll = math.radians(AXIS[i] - 10 * (1 - t) ** 2)
    q = q @ Quaternion((0, 0, 1), roll)
    cam.rotation_euler = q.to_euler()
    sc.render.filepath = os.path.join(OUT, f"houseboat_home{i:02d}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", i)
