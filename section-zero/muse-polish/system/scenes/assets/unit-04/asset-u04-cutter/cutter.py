import bpy, math, os, sys
from mathutils import Vector, Euler

OUT = os.environ.get("CUTTER_OUT", "/tmp/cutter_out")
FRAMES = [int(x) for x in os.environ.get("CUTTER_FRAMES", "0,9,18").split(",")]
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 20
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

def mat(name, rgb, rough=0.28, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs: b.inputs["Specular IOR Level"].default_value = 0.6
    return m

WHITE = mat("ceramic-white", (0.96, 0.95, 0.92), 0.22)
BLUE  = mat("ceramic-blue",  (0.04, 0.22, 0.55), 0.25)
DBLUE = mat("deep-blue",     (0.03, 0.14, 0.34), 0.3)
GREY  = mat("cabin-grey",    (0.47, 0.49, 0.51), 0.35)
LGREY = mat("roof-grey",     (0.68, 0.70, 0.70), 0.35)
CREAM = mat("deck-cream",    (0.90, 0.85, 0.74), 0.45)
DARK  = mat("window-dark",   (0.05, 0.10, 0.16), 0.12)
STEEL = mat("mast-steel",    (0.35, 0.37, 0.39), 0.4, 0.4)

# ---- hull loft: stations (x, halfwidth, deck_z, keel_z), bow +X
ST = [(-1.70,0.30,0.34,-0.10),(-1.62,0.43,0.34,-0.26),(-1.30,0.50,0.335,-0.34),
      (-0.80,0.535,0.33,-0.37),(-0.20,0.545,0.33,-0.37),(0.40,0.53,0.34,-0.35),
      (0.90,0.48,0.365,-0.30),(1.30,0.38,0.40,-0.20),(1.58,0.22,0.45,-0.02),
      (1.74,0.015,0.50,0.34)]
def section(hw, deck, keel):
    # ring from port deck edge, down around keel, to starboard deck edge
    pts = []
    prof = [(-1.0,deck),(-1.0,deck-0.16),(-0.97,deck-0.34),(-0.86,keel+0.14),
            (-0.58,keel+0.035),(0.0,keel),(0.58,keel+0.035),(0.86,keel+0.14),
            (0.97,deck-0.34),(1.0,deck-0.16),(1.0,deck)]
    return [(f*hw, z) for f, z in prof]

verts, faces = [], []
rings = []
for x, hw, deck, keel in ST:
    ring = []
    for y, z in section(hw, deck, keel):
        ring.append(len(verts)); verts.append((x, y, z))
    rings.append(ring)
n = len(rings[0])
for a, b in zip(rings, rings[1:]):
    for i in range(n-1):
        faces.append((a[i], b[i], b[i+1], a[i+1]))
faces.append(tuple(reversed(rings[0])))          # stern cap
# deck cap: strip between first/last point of each ring
for a, b in zip(rings, rings[1:]):
    faces.append((a[0], a[-1], b[-1], b[0]))
me = bpy.data.meshes.new("hull"); me.from_pydata(verts, [], faces); me.update()
hull = bpy.data.objects.new("hull", me); sc.collection.objects.link(hull)
hull.data.materials.append(WHITE)
for p in me.polygons: p.use_smooth = True

def band(z0, z1, material, grow=0.010, xlo=-1.68, xhi=1.66):
    """stripe band hugging both hull sides between heights z0..z1"""
    vs, fs = [], []
    sts = [s for s in ST if xlo <= s[0] <= xhi]
    for side in (-1, 1):
        base = len(vs); rows = []
        for x, hw, deck, keel in sts:
            # hull halfwidth at a height: near deck = hw, lower = slightly less
            def w(z): return hw*(1.0-0.10*max(0.0,(deck-0.16-z))/0.5)+grow
            rows.append((len(vs), len(vs)+1))
            vs.append((x, side*w(z1), z1)); vs.append((x, side*w(z0), z0))
        for (a1,a2),(b1,b2) in zip(rows, rows[1:]):
            fs.append((a1,b1,b2,a2) if side<0 else (a1,a2,b2,b1))
    m = bpy.data.meshes.new("band"); m.from_pydata(vs, [], fs); m.update()
    o = bpy.data.objects.new("band", m); sc.collection.objects.link(o)
    o.data.materials.append(material)
    for p in m.polygons: p.use_smooth = True
    return o
band(-0.02, 0.08, BLUE)          # blue stripe (panel P11)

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

def cyl(name, loc, r, h, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=24)
    o = bpy.context.active_object; o.name = name
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    return o

# deck inset
box("deck", (-0.05, 0, 0.345), (3.05, 0.86, 0.05), CREAM, 0.02)
# gunwale rim: blue tube along deck edge
curve = bpy.data.curves.new("rim", 'CURVE'); curve.dimensions = '3D'
curve.bevel_depth = 0.026; curve.bevel_resolution = 3
sp = curve.splines.new('POLY')
edge = [(x, -hw, deck+0.01) for x, hw, deck, keel in ST] + \
       [(x, hw, deck+0.01) for x, hw, deck, keel in reversed(ST)]
sp.points.add(len(edge)-1)
for p, co in zip(sp.points, edge): p.co = (*co, 1)
sp.use_cyclic_u = True
rim = bpy.data.objects.new("rim", curve); sc.collection.objects.link(rim)
rim.data.materials.append(DBLUE)

# cabin (grey, panel P11/P12), roof, windows
box("cabin", (-0.08, 0, 0.66), (1.05, 0.64, 0.62), GREY, 0.09)
box("roof",  (-0.08, 0, 1.005), (1.18, 0.74, 0.09), LGREY, 0.04)
for i, wx in enumerate((-0.38, -0.08, 0.22)):      # side windows, camera side
    box(f"win{i}", (wx, -0.325, 0.74), (0.20, 0.03, 0.20), DARK, 0.03)
for i, wy in enumerate((-0.16, 0.16)):             # front windows
    box(f"fwin{i}", (0.455, wy, 0.74), (0.03, 0.20, 0.20), DARK, 0.03)
box("door", (-0.62, -0.20, 0.62), (0.03, 0.24, 0.5), DARK, 0.02)
# mast + crossbar + radar bar, funnel, bow hatch, stern box
cyl("mast", (0.18, 0, 1.32), 0.024, 0.58, STEEL)
cyl("crossbar", (0.18, 0, 1.48), 0.014, 0.42, STEEL, (math.radians(90), 0, 0))
box("radar", (0.18, 0, 1.60), (0.34, 0.07, 0.045), LGREY, 0.02)
cyl("funnel", (-0.82, 0, 0.62), 0.11, 0.52, GREY)
cyl("funneltop", (-0.82, 0, 0.90), 0.115, 0.07, DBLUE)
box("hatch", (1.02, 0, 0.44), (0.42, 0.40, 0.13), LGREY, 0.04)
box("sternbox", (-1.32, 0, 0.47), (0.44, 0.52, 0.22), WHITE, 0.05)
cyl("bowpost", (1.55, 0, 0.55), 0.02, 0.22, STEEL)

# ---- lights: warm key upper-left-front, cool fill, rim (houseboat look)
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

cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 52
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam)
sc.camera = cam

# houseboat progression measured from houseboatNN: axis angle -26.5 -> +4.1 deg,
# bbox height 213 -> 135 at near-constant length; replicate with elevation+roll
AXIS = [-26.5,-23.2,-19.9,-16.7,-13.6,-10.6,-7.8,-5.2,-2.8,-0.8,1.1,2.6,3.9,4.8,5.3,5.5,5.3,4.9,4.1]
for i in FRAMES:
    t = i / 18.0
    elev = math.radians(52 - 44 * (t ** 0.9))       # 47 -> 11 deg
    azim = math.radians(17 - 8 * t)                  # toward bow, easing to side
    dist = 6.45 - 0.15 * t
    target = Vector((0.0, 0.0, 0.50 - 0.08 * t))
    pos = target + Vector((dist*math.cos(elev)*math.sin(azim),
                           -dist*math.cos(elev)*math.cos(azim),
                           dist*math.sin(elev)))
    cam.location = pos
    q = (target - pos).to_track_quat('-Z', 'Y')
    roll = math.radians(AXIS[i] - 10 * (1 - t) ** 2)                    # sign checked on test frames
    from mathutils import Quaternion
    q = q @ Quaternion((0, 0, 1), roll)
    cam.rotation_euler = q.to_euler()
    sc.render.filepath = os.path.join(OUT, f"cutter{i:02d}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", i)
