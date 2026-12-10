"""Muse asset tool: render the curl-arrow growth atlas for Section Zero B003.

Run (own script only, autoexec disabled):
  blender -b --factory-startup --disable-autoexec -P make_curl_arrow.py -- OUT_DIR

Builds a glossy teal extruded ribbon along the 2D centreline below (frame pixels,
1280x720 film space), with an arrowhead at the growing end, and renders POSES
transparent frames (growth 0..1) with a shadow catcher. pack step: pack_atlas.py.
The scene JSON only picks a pose over time; to change the arrow's look,
edit this file and re-render. The JSON stays untouched.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/curl'
os.makedirs(OUT, exist_ok=True)

# ---- design parameters (edit these, then re-render) ----
PATH = [  # cubic bezier segments, film pixels (same centreline the cut uses)
    ((512, 505), (524, 503), (541, 503), (553, 512)),
    ((553, 512), (563, 521), (566, 537), (563, 551)),
    ((563, 551), (560, 565), (551, 576), (540, 577)),
    ((540, 577), (529, 578), (519, 568), (518, 555)),
    ((518, 555), (517, 541), (524, 523), (537, 509)),
    ((537, 509), (548, 497), (565, 470), (575, 445)),
]
WIDTH, THICK = 14.0, 7.0        # ribbon width / height (px)
HEAD_W, HEAD_L = 31.0, 24.0     # arrowhead width / length (px)
RISE = 3.0                      # later part rides higher, so the crossing reads over-under
COLOR = (0.075, 0.36, 0.25, 1)  # linear RGB (teal-green)
ROUGH = 0.38
POSES = int(os.environ.get("POSES", "32"))
REGION = (470, 415, 150, 195)   # x, y, w, h in film px (asset box in JSON)
PX = 2                          # render scale
TILT = 24.0                     # camera tilt (deg) so the front sides show
SUN_ROT = (math.radians(42), 0, math.radians(-38))

def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u*u*u*a + 3*u*u*t*b + 3*u*t*t*c + t*t*t*d for a, b, c, d in zip(p0, p1, p2, p3))

pts = []
for seg in PATH:
    for i in range(80):
        pts.append(bez(*seg, i / 80))
pts.append(PATH[-1][3])
cum = [0.0]
for a, b in zip(pts, pts[1:]):
    cum.append(cum[-1] + math.dist(a, b))
L = cum[-1]
cy = 1 / math.cos(math.radians(TILT))   # pre-stretch y so the tilted ortho view lands on film px

def W(x, y, z):  # film px -> world
    return Vector((x, -y * cy, z))

def at(s):
    s = max(0, min(L, s))
    for i in range(1, len(cum)):
        if cum[i] >= s:
            f = (s - cum[i-1]) / max(1e-9, cum[i] - cum[i-1])
            a, b = pts[i-1], pts[i]
            p = (a[0] + (b[0]-a[0])*f, a[1] + (b[1]-a[1])*f)
            d = (b[0]-a[0], b[1]-a[1]); n = math.hypot(*d) or 1
            return p, (d[0]/n, d[1]/n)
    return pts[-1], (0, -1)

def build(progress):
    me = bpy.data.meshes.new('arrow'); bm = bmesh.new()
    s_end = progress * L
    head = min(HEAD_L, s_end * 0.6)
    shaft_end = max(0.0, s_end - head * 0.7)
    n = max(2, int(shaft_end / 1.0))
    rings = []
    for i in range(n + 1):
        s = shaft_end * i / n
        (x, y), (dx, dy) = at(s)
        nx, ny = -dy, dx
        z0 = RISE * s / L
        h = WIDTH / 2
        ring = [bm.verts.new(W(x + nx*h, y + ny*h, z0)), bm.verts.new(W(x - nx*h, y - ny*h, z0)),
                bm.verts.new(W(x - nx*h, y - ny*h, z0 + THICK)), bm.verts.new(W(x + nx*h, y + ny*h, z0 + THICK))]
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((r0[k], r0[(k+1) % 4], r1[(k+1) % 4], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    if head > 0.5:
        (x, y), (dx, dy) = at(s_end - head)
        nx, ny = -dy, dx
        k = head / HEAD_L
        hw = HEAD_W / 2 * max(k, 0.5)
        tipx, tipy = at(s_end)[0]
        z0 = RISE * min(1, s_end / L)
        base = [(x + nx*hw, y + ny*hw), (x - nx*hw, y - ny*hw), (tipx, tipy)]
        lo = [bm.verts.new(W(px, py, z0)) for px, py in base]
        hi = [bm.verts.new(W(px, py, z0 + THICK)) for px, py in base]
        bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
        for i in range(3):
            j = (i + 1) % 3
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    return me

# ---- scene ----
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
rx, ry, rw, rh = REGION
sc.render.resolution_x, sc.render.resolution_y = rw * PX, rh * PX
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'

mat = bpy.data.materials.new('teal'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = COLOR
bsdf.inputs['Roughness'].default_value = ROUGH
bsdf.inputs['Coat Weight'].default_value = 0.35

cx_, cy_ = rx + rw / 2, ry + rh / 2
cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = max(rw, rh)
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
t = math.radians(TILT); dist = 500
cam.location = W(cx_, cy_, 0) + Vector((0, -math.sin(t) * dist, math.cos(t) * dist))
cam.rotation_euler = (t, 0, 0)

sun_d = bpy.data.lights.new('sun', 'SUN'); sun_d.energy = 2.6; sun_d.angle = math.radians(6)
sun = bpy.data.objects.new('sun', sun_d); sun.rotation_euler = SUN_ROT; sc.collection.objects.link(sun)
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.9, 0.78, 0.62, 1)  # warm room bounce

pl = bpy.data.meshes.new('floor')
bm = bmesh.new()
for v in [(-1000, 1000), (3000, 1000), (3000, -3000), (-1000, -3000)]:
    bm.verts.new((v[0], v[1], 0))
bm.faces.new(bm.verts); bm.to_mesh(pl); bm.free()
plo = bpy.data.objects.new('catcher', pl); sc.collection.objects.link(plo); plo.is_shadow_catcher = True

obj = None
for i in range(POSES):
    p = i / (POSES - 1)
    if obj: bpy.data.objects.remove(obj)
    if p <= 0:
        me = bpy.data.meshes.new('empty')
    else:
        me = build(p)
    me.materials.append(mat)
    obj = bpy.data.objects.new('arrow', me); sc.collection.objects.link(obj)
    if p > 0:
        bv = obj.modifiers.new('bevel', 'BEVEL'); bv.width = 1.2; bv.segments = 3; bv.limit_method = 'ANGLE'
        for f in me.polygons: f.use_smooth = True
    sc.render.filepath = os.path.join(OUT, f'pose-{i:02d}.png')
    bpy.ops.render.render(write_still=True)
print('done', L)
