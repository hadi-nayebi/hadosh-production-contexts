"""Quadrillion key frames (05-keyframes): shared library for the grey-box layout world.

Everything is a mesh with one face-corner colour attribute ('Col'), drawn by Workbench in FLAT light with the
attribute as its colour, so value grouping is set here on purpose (pre-lit by the dusk light from the west, then
hazed per frame by distance from the camera). Deterministic: every variation comes from a hash of integers.
"""
import math
import numpy as np
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

ROOT = '/home/claude/q4/wt/studio/05-keyframes'
FONTS = dict(
    lora='/home/claude/q4/wt/assets/fonts/Lora-SemiBold.ttf',
    sans='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    sansb='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    mono='/home/claude/q4/wt/assets/fonts/IBMPlexMono-Medium.ttf',
    serif='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',
    times='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
    hand='/mnt/skills/examples/canvas-design/canvas-fonts/NothingYouCouldDo-Regular.ttf',
)
RES = (1920, 1080)


# ------------------------------------------------------------------ colour
def lin(h):
    """sRGB hex -> linear rgba (Workbench shows the attribute through the Standard view transform)"""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (c[0], c[1], c[2], 1.0)


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(4))


def scale(c, s):
    return (c[0] * s, c[1] * s, c[2] * s, c[3])


def h01(*k):
    """deterministic hash of integers -> [0,1)"""
    x = 0x9E3779B9
    for v in k:
        x ^= (int(v) & 0xFFFFFFFF) + 0x9E3779B9 + ((x << 6) & 0xFFFFFFFF) + (x >> 2)
        x &= 0xFFFFFFFF
    x ^= x >> 16
    x = (x * 0x7FEB352D) & 0xFFFFFFFF
    x ^= x >> 15
    x = (x * 0x846CA68B) & 0xFFFFFFFF
    x ^= x >> 16
    return x / 4294967296.0


# dusk light: the afterglow is west and low; the sky lights from above
SUN = np.array([-0.88, 0.12, 0.46])
SUN = SUN / np.linalg.norm(SUN)


def shade(col, n, amb=0.60, sky=0.16, k=0.48):
    d = max(0.0, float(np.dot(n, SUN)))
    s = amb + sky * n[2] + k * d
    return scale(col, s)


# ------------------------------------------------------------------ geometry accumulator
class Geo:
    def __init__(self):
        self.P = []
        self.cnt = []
        self.col = []
        self.alb = []      # round 3: the unlit albedo and a lit flag per face, for the painted-light materials (r3lib)
        self.lit = []

    def face(self, pts, col, lit=True):
        pts = [tuple(map(float, p)) for p in pts]
        self.alb.append(col)
        self.lit.append(1.0 if lit else 0.0)
        if lit:
            p0, p1, p2 = (np.array(pts[0]), np.array(pts[1]), np.array(pts[2]))
            n = np.cross(p1 - p0, p2 - p0)
            ln = np.linalg.norm(n)
            if ln > 0:
                col = shade(col, n / ln)
        self.P.extend(pts)
        self.cnt.append(len(pts))
        self.col.append(col)

    def extend(self, other):
        self.P.extend(other.P); self.cnt.extend(other.cnt); self.col.extend(other.col)
        self.alb.extend(other.alb); self.lit.extend(other.lit)

    # axis-aligned box; sides is a subset of 'nsewtb'
    def box(self, x0, x1, y0, y1, z0, z1, col, sides='nsewt', lit=True, cols=None):
        c = lambda s: (cols or {}).get(s, col)
        if 't' in sides:
            self.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], c('t'), lit)
        if 'b' in sides:
            self.face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], c('b'), lit)
        if 's' in sides:
            self.face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], c('s'), lit)
        if 'n' in sides:
            self.face([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], c('n'), lit)
        if 'e' in sides:
            self.face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], c('e'), lit)
        if 'w' in sides:
            self.face([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], c('w'), lit)

    # oriented box: centre, three orthonormal axes (right-handed), half sizes
    def obox(self, c, ax, ay, az, hx, hy, hz, col, lit=True):
        c = np.array(c, float); ax = np.array(ax, float); ay = np.array(ay, float); az = np.array(az, float)
        P = lambda sx, sy, sz: c + ax * hx * sx + ay * hy * sy + az * hz * sz
        F = [((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)),
             ((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)),
             ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),
             ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)),
             ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)),
             ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1))]
        for f in F:
            self.face([P(*s) for s in f], col, lit)

    # tapered prism between two points (n sides), with caps
    def rod(self, a, b, r0, r1, col, n=6, caps=True, lit=True):
        a = np.array(a, float); b = np.array(b, float)
        d = b - a; L = np.linalg.norm(d)
        if L < 1e-9:
            return
        w = d / L
        u = np.cross(w, [0, 0, 1]) if abs(w[2]) < 0.95 else np.cross(w, [1, 0, 0])
        u /= np.linalg.norm(u); v = np.cross(w, u)
        ring = lambda p, r: [p + r * (math.cos(2 * math.pi * i / n) * u + math.sin(2 * math.pi * i / n) * v) for i in range(n)]
        A = ring(a, r0); B = ring(b, r1)
        for i in range(n):
            j = (i + 1) % n
            self.face([A[i], A[j], B[j], B[i]], col, lit)
        if caps:
            self.face(list(reversed(A)), col, lit)
            self.face(B, col, lit)

    def sphere(self, c, r, col, nu=10, nv=6, sz=1.0, lit=True, flat_bottom=None):
        c = np.array(c, float)
        rings = []
        for j in range(nv + 1):
            th = math.pi * j / nv
            z = math.cos(th) * r * sz
            rr = math.sin(th) * r
            if flat_bottom is not None:
                z = max(z, flat_bottom)
            rings.append([c + np.array([rr * math.cos(2 * math.pi * i / nu), rr * math.sin(2 * math.pi * i / nu), z]) for i in range(nu)])
        for j in range(nv):
            for i in range(nu):
                k = (i + 1) % nu
                self.face([rings[j][i], rings[j + 1][i], rings[j + 1][k], rings[j][k]], col, lit)

    def ico(self, c, r, col, sub=2, sz=1.0, lit=True):
        """icosphere (no pole fans): for clouds"""
        t = (1 + 5 ** 0.5) / 2
        V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
             (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
        V = [np.array(v, float) / np.linalg.norm(v) for v in V]
        F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        tris = [(V[a], V[b], V[cc]) for a, b, cc in F]
        for _ in range(sub):
            nt = []
            for a, b, cc in tris:
                ab = (a + b); ab /= np.linalg.norm(ab); bc = (b + cc); bc /= np.linalg.norm(bc); ca = (cc + a); ca /= np.linalg.norm(ca)
                nt += [(a, ab, ca), (b, bc, ab), (cc, ca, bc), (ab, bc, ca)]
            tris = nt
        c = np.array(c, float)
        for a, b, cc in tris:
            P = [c + np.array([v[0] * r, v[1] * r, v[2] * r * sz]) for v in (a, b, cc)]
            self.face(P, col, lit)

    def quad(self, p0, p1, p2, p3, col, lit=False):
        self.face([p0, p1, p2, p3], col, lit)


# ------------------------------------------------------------------ meshes
HAZE = {}      # object name -> (base loop colours, loop centres) for per-frame haze
TINT = {}      # object name -> (multiplier, colour, amount) for the current frame only


def to_mesh(name, g, haze=True, coll=None):
    P = np.array(g.P, dtype=np.float32).reshape(-1, 3)
    cnt = np.array(g.cnt, dtype=np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P))
    me.vertices.foreach_set('co', P.ravel())
    me.loops.add(len(P))
    me.loops.foreach_set('vertex_index', np.arange(len(P), dtype=np.int32))
    me.polygons.add(len(cnt))
    starts = np.concatenate([[0], np.cumsum(cnt)[:-1]]).astype(np.int32)
    me.polygons.foreach_set('loop_start', starts)
    me.update(calc_edges=True)
    cols = np.repeat(np.array(g.col, dtype=np.float32), cnt, axis=0)
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    at.data.foreach_set('color', cols.ravel())
    me.color_attributes.active_color = at
    if len(getattr(g, 'alb', [])) == len(g.col):
        al = np.repeat(np.array(g.alb, dtype=np.float32), cnt, axis=0)
        at2 = me.color_attributes.new('Alb', 'FLOAT_COLOR', 'CORNER')
        at2.data.foreach_set('color', al.ravel())
        at3 = me.attributes.new('Lit', 'FLOAT', 'FACE')
        at3.data.foreach_set('value', np.array(g.lit, dtype=np.float32))
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if haze:
        # loop centre = its face centre
        fc = np.add.reduceat(P, starts) / cnt[:, None]
        HAZE[name] = (cols.copy(), np.repeat(fc, cnt, axis=0))
    return ob


def to_mesh_loops(name, quads, loopcols, haze=True, coll=None):
    """quads (N,4,3) with a colour per corner (N,4,4): smooth colour across faces (round 2, for the cloud)"""
    N = len(quads)
    P = np.asarray(quads, np.float32).reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel())
    me.loops.add(len(P)); me.loops.foreach_set('vertex_index', np.arange(len(P), dtype=np.int32))
    me.polygons.add(N); me.polygons.foreach_set('loop_start', (np.arange(N) * 4).astype(np.int32))
    me.update(calc_edges=True)
    cols = np.asarray(loopcols, np.float32).reshape(-1, 4).copy(); cols[:, 3] = 1.0
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    at.data.foreach_set('color', cols.ravel())
    me.color_attributes.active_color = at
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if haze:
        HAZE[name] = (cols.copy(), P.copy())
    return ob


def recolour(ob, cols):
    ob.data.color_attributes['Col'].data.foreach_set('color', np.asarray(cols, np.float32).ravel())


def apply_haze(cam_pos, hcol, H, near=0.0, power=1.0, hmax=0.92):
    """blend every registered mesh toward the haze colour by distance from the camera"""
    cp = np.array(cam_pos, dtype=np.float32)
    hc = np.array(hcol, dtype=np.float32)
    for name, (base, pos) in HAZE.items():
        ob = bpy.data.objects.get(name)
        if ob is None or ob.hide_render:
            continue
        mw = np.array(ob.matrix_world, dtype=np.float32)
        wp = pos @ mw[:3, :3].T + mw[:3, 3]
        d = np.linalg.norm(wp - cp, axis=1)
        f = 1.0 - np.exp(-np.maximum(d - near, 0) / H)
        f = np.minimum(f ** power, hmax)[:, None]
        b = base
        if name in TINT:
            mul, tc, amt = TINT[name]
            b = base * mul * (1 - amt) + np.array(tc, np.float32)[None, :] * amt
        out = b * (1 - f) + hc[None, :] * f
        out[:, 3] = 1.0
        recolour(ob, out)


def text_mesh(name, body, font='lora', size=1.0, col='#FCF3E0', align='LEFT', valign='BASELINE', spacing=1.0,
              extrude=0.0, coll=None, lsp=1.0, haze=False):
    cu = bpy.data.curves.new(name + '_c', 'FONT')
    cu.body = body
    cu.font = load_font(font)
    cu.size = size
    cu.align_x = align
    cu.align_y = valign
    cu.space_character = spacing
    cu.space_line = lsp
    cu.extrude = extrude
    tmp = bpy.data.objects.new(name + '_tmp', cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.name = name
    c = np.array(lin(col) if isinstance(col, str) else col, np.float32)
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    at.data.foreach_set('color', np.tile(c, len(me.loops)))
    me.color_attributes.active_color = at
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    ob['em'] = size
    if haze:
        nl = len(me.loops)
        P = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P)
        vi = np.zeros(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
        HAZE[name] = (np.tile(c, (nl, 1)), P.reshape(-1, 3)[vi])
    return ob


_FONTS = {}


def load_font(key):
    if key not in _FONTS:
        _FONTS[key] = bpy.data.fonts.load(FONTS[key])
    return _FONTS[key]


def place(ob, pos, right, up):
    """put a planar object (text in its XY plane) at pos with its x along right and its y along up"""
    r = Vector(right).normalized(); u = Vector(up).normalized()
    n = r.cross(u).normalized(); u = n.cross(r).normalized()
    M = Matrix(((r.x, u.x, n.x, pos[0]), (r.y, u.y, n.y, pos[1]), (r.z, u.z, n.z, pos[2]), (0, 0, 0, 1)))
    ob.matrix_world = M
    return ob


def facing(pos, cam):
    """right and up vectors for a plane at pos turned to face the camera (yaw only; stays upright)"""
    d = Vector(cam) - Vector(pos); d.z = 0
    d.normalize()
    right = Vector((0, 0, 1)).cross(d)  # d is toward camera: right = up x d
    return right, (0, 0, 1)


# ------------------------------------------------------------------ camera
def set_camera(pos, target, lens, clip=(0.05, 30000.0), name='KFCam'):
    sc = bpy.context.scene
    cam = bpy.data.objects.get(name)
    if cam is None:
        cd = bpy.data.cameras.new(name)
        cam = bpy.data.objects.new(name, cd)
        sc.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.sensor_width = 36.0
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.clip_start, cam.data.clip_end = clip
    cam.location = pos
    d = Vector(target) - Vector(pos)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    bpy.context.view_layer.update()
    return cam


def cam_info(pos, target, lens):
    d = Vector(target) - Vector(pos)
    pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    # heading as a compass bearing: 0 = north, 90 = east, 270 = west
    brg = (math.degrees(math.atan2(d.x, d.y)) + 360) % 360
    return dict(pos=[round(v, 2) for v in pos], height=round(pos[2], 2), pitch=round(pitch, 1),
                bearing=round(brg, 1), lens=lens, hfov=round(math.degrees(2 * math.atan(18 / lens)), 1),
                vfov=round(math.degrees(2 * math.atan(18 * 9 / 16 / lens)), 1))


def proj(co):
    sc = bpy.context.scene
    v = world_to_camera_view(sc, sc.camera, Vector(co))
    return (v.x * RES[0], (1 - v.y) * RES[1], v.z)


def em_px(ob):
    """effective em on the 1080p frame: the projected length of one em along the object's local y, at its origin"""
    M = ob.matrix_world
    o = M.to_translation()
    up = (M.to_3x3() @ Vector((0, 1, 0))) * ob.get('em', 1.0)
    a = proj(o); b = proj(o + up)
    return math.hypot(a[0] - b[0], a[1] - b[1])


def bbox_px(ob):
    pts = [proj(ob.matrix_world @ Vector(c)) for c in ob.bound_box]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def title_safe(bb):
    x0, y0, x1, y1 = bb
    return x0 >= 0.05 * RES[0] and x1 <= 0.95 * RES[0] and y0 >= 0.05 * RES[1] and y1 <= 0.95 * RES[1]
