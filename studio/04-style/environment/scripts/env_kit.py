"""Near quay / street kit (review-lookdev-v1 section 3, 'the KF36 spirit'): modelled modules, not boolean holes.

Builders (all placements by stated rules; variation only through the fixed hash h()):
  facade(...)      one building front: ashlar wall built AROUND real openings (piers, spandrels, ground-floor
                   rustication), per opening a window module (architrave surround, sill, lintel cap with keystone,
                   reveal, casement frame with mullion and transom, glass, and a lit-room card 0.35 m behind the
                   glass), string courses at every floor, a stepped cornice, optional shutters, balconies
                   (slab + wrought-iron railing card + flower box), flower boxes under chosen windows, shadow decals
                   under every projecting member (sill, course, cornice, balcony) because the look is pre-lit and
                   casts no shadows by itself, and a mansard roof (70 deg slate lower slope, 20 deg upper) with
                   gabled dormers and chimneys.
  quay(...)        quay wall in coursed stone with a coping, the promenade in flagstones, a kerb.
  lamps(...)       cast-iron posts with a lantern; the lantern glows (emission 7, bloomed in the comp).
  trees(...)       4 designs: a trunk with 3-5 limbs and a crown of 44-72 leaf clumps (flattened spheres on the
                   limb ends and a shell round them), lit warm on top and lilac underneath by EnvPaint, with a
                   stroked alpha rim like the cloud's so the crown edge reads as leaves, not a ball.
Lit rooms: a generated atlas of 4 interiors (lamp and curtains, shelf and lamp, plant and curtain, pendant and
  picture), warm #F6C98A walls falling to amber at the edges, so each lit window shows a room, not a yellow plate.
Lit rule: a flat is 2 bays on one floor; it is lit when h(building, floor, flat) < p (p per building); lit flats
  come in clusters because neighbours share a flat, never as confetti.
"""
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_common as E  # noqa: E402
import env_paint as EP  # noqa: E402
import bpy  # noqa: E402

h = EP.h
LENS = 28.0


# ------------------------------------------------------------------ mesh builder
class MB:
    def __init__(self):
        self.V = {}
        self.F = {}

    def _v(self, mat):
        if mat not in self.V:
            self.V[mat] = []
            self.F[mat] = []
        return self.V[mat], self.F[mat]

    def quad(self, mat, a, b, c, d):
        V, F = self._v(mat)
        n = len(V)
        V += [a, b, c, d]
        F.append([n, n + 1, n + 2, n + 3])

    def tri(self, mat, a, b, c):
        V, F = self._v(mat)
        n = len(V)
        V += [a, b, c]
        F.append([n, n + 1, n + 2])

    def box(self, mat, x0, x1, y0, y1, z0, z1, faces='all'):
        """axis box; faces: 'all' or a string of letters from 'nsewtb' (north +y, south -y, east +x, west -x, top, bottom)"""
        f = 'nsewtb' if faces == 'all' else faces
        p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        if 's' in f:
            self.quad(mat, p[0], p[1], p[5], p[4])
        if 'n' in f:
            self.quad(mat, p[2], p[3], p[7], p[6])
        if 'e' in f:
            self.quad(mat, p[1], p[2], p[6], p[5])
        if 'w' in f:
            self.quad(mat, p[3], p[0], p[4], p[7])
        if 't' in f:
            self.quad(mat, p[4], p[5], p[6], p[7])
        if 'b' in f:
            self.quad(mat, p[3], p[2], p[1], p[0])

    def build(self, name, mats, coll=None, smooth=False, attrs=None):
        obs = []
        for key, V in self.V.items():
            if not V:
                continue
            ob = E.D.mesh('%s_%s' % (name, key), np.array(V, np.float32), self.F[key], mat=mats[key], smooth=smooth,
                          c=coll)
            obs.append(ob)
        return obs


# ------------------------------------------------------------------ textures
def interior_atlas():
    """4 lit rooms side by side (each 256 x 384 px): back wall warm, brighter round the lamp, curtains at the sides,
    one piece of furniture; values chosen so a lit window reads as a room at 30-60 px wide"""
    im = bpy.data.images.get('interiors')
    if im:
        return im
    W, H = 256, 384
    out = np.zeros((H, 4 * W, 3), np.float32)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = x / W, 1.0 - y / H           # v up

    def col(hx):
        # hex colours are sRGB; the float image is linear (v1 used them raw: every room read pale cream)
        c = np.array([int(hx[1 + 2 * i:3 + 2 * i], 16) / 255.0 for i in range(3)])
        return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    wall, edge, amber = col('#FFC676'), col('#C2683A'), col('#E8904A')
    for k in range(4):
        lamp = [(0.30, 0.42), (0.72, 0.55), (0.62, 0.40), (0.50, 0.82)][k]
        d = np.sqrt(((u - lamp[0]) * 1.2) ** 2 + (v - lamp[1]) ** 2)
        glow = np.exp(-d * d / 0.10)
        vign = np.clip(1.0 - 1.3 * np.maximum(np.abs(u - 0.5) - 0.18, 0) - 0.9 * np.maximum(0.25 - v, 0), 0, 1)
        img = edge[None, None, :] * (1 - vign[..., None]) + wall[None, None, :] * vign[..., None]
        img = img * (0.82 + 0.35 * glow[..., None])
        img = np.clip(img, 0, 1.3)
        # floor band (darker, warm)
        fl = v < 0.18
        img[fl] = img[fl] * 0.62 + amber * 0.1
        # furniture per room (silhouettes one value step darker)
        dark = col('#8A5540')
        if k == 0:     # armchair low left, lamp shade
            m = ((u - 0.34) ** 2 / 0.03 + (v - 0.22) ** 2 / 0.012) < 1
            img[m] = dark * 0.9
            m = (np.abs(u - lamp[0]) < 0.07) & (np.abs(v - lamp[1] - 0.02) < 0.05)
            img[m] = col('#FFE9B8') * 1.2
        elif k == 1:   # bookshelf left
            m = (u > 0.12) & (u < 0.42) & (v > 0.18) & (v < 0.78)
            img[m] = dark
            for r in range(5):
                mm = m & (np.abs(v - (0.24 + 0.11 * r)) < 0.012)
                img[mm] = col('#5E3A32')
            m = (np.abs(u - lamp[0]) < 0.06) & (np.abs(v - lamp[1]) < 0.045)
            img[m] = col('#FFE9B8') * 1.2
        elif k == 2:   # plant on the sill, picture
            m = ((u - 0.40) ** 2 / 0.02 + (v - 0.30) ** 2 / 0.03) < 1
            img[m] = col('#5C6A48') * 0.9
            m = (np.abs(u - 0.70) < 0.10) & (np.abs(v - 0.62) < 0.08)
            img[m] = col('#C98C74')
        else:          # pendant and table
            m = (np.abs(u - 0.5) < 0.2) & (np.abs(v - 0.26) < 0.03)
            img[m] = dark
            m = (np.abs(u - 0.5) < 0.08) & (np.abs(v - 0.80) < 0.03)
            img[m] = col('#FFE9B8') * 1.2
        # curtains: cream side panels with vertical folds (sine of u: a regular weave is the fabric's own rule)
        cw = 0.17
        side = (u < cw) | (u > 1 - cw)
        fold = 0.85 + 0.15 * np.sin(u * 2 * math.pi * 14.0)
        cur = col('#F3DEC0')[None, None, :] * fold[..., None] * (0.75 + 0.35 * glow[..., None])
        img[side] = cur[side]
        out[:, k * W:(k + 1) * W] = img
    im = bpy.data.images.new('interiors', 4 * W, H, alpha=False, float_buffer=True)
    im.colorspace_settings.name = 'Linear Rec.709'
    px = np.concatenate([out[::-1], np.ones((H, 4 * W, 1), np.float32)], -1)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def ashlar(c1, c2, mortar, block_w, course_h, axis='x', mortar_size=0.02, var=0.06):
    """base colour builder: coursed ashlar in object space on the facade plane (u = x or y, v = z); block tints
    alternate by the brick node's own rule, plus a slow mottle (Noise 4 m) for weathering"""
    def f(nt):
        N = nt.nodes
        tc = N.new('ShaderNodeTexCoord')
        sp = N.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
        cb = N.new('ShaderNodeCombineXYZ')
        nt.links.new(sp.outputs[0 if axis == 'x' else 1], cb.inputs[0]); nt.links.new(sp.outputs[2], cb.inputs[1])
        br = N.new('ShaderNodeTexBrick')
        br.inputs['Color1'].default_value = E.lin(c1); br.inputs['Color2'].default_value = E.lin(c2)
        br.inputs['Mortar'].default_value = E.lin(mortar)
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = mortar_size
        br.inputs['Brick Width'].default_value = block_w
        br.inputs['Row Height'].default_value = course_h
        br.inputs['Bias'].default_value = 0.0
        br.offset = 0.5; br.squash = 1.0
        nt.links.new(cb.outputs[0], br.inputs['Vector'])
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.25; nz.inputs['Detail'].default_value = 3.0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 1.0 - var; mr.inputs[4].default_value = 1.0 + var
        nt.links.new(nz.outputs['Fac'], mr.inputs[0])
        sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'
        nt.links.new(br.outputs['Color'], sc.inputs[0]); nt.links.new(mr.outputs[0], sc.inputs['Scale'])
        return sc.outputs['Vector']
    return f


# ------------------------------------------------------------------ materials
def materials(key=(250.0, 25.0), haze=0.10):
    if 'kit_wall' in bpy.data.materials:  # noqa
        return {m.name[4:]: m for m in bpy.data.materials if m.name.startswith('kit_')}
    # pass 3: value jitter roughly halved (0.11 -> 0.06 on stone): with the x2 strokes and the luminance-scaled
    # jitter the old values read as camouflage patches; the strokes now read by their bristles and ridges instead
    # key 250/25: the setting sun's side of the sky, so fronts facing the river (south) take a soft side light
    # (L about 0.65), not full light; haze 0.10: the near-shot air (a block 250 m back is half dissolved, KF36)
    P = lambda n, base, **kw: E.paint_mat('kit_' + n, base if isinstance(base, str) else None,
                                          base_socket=None if isinstance(base, str) else base, key=key, lens=LENS,
                                          haze_scale=haze, **kw)
    M = {}
    M['wall'] = P('wall', ashlar('#BEA0B4', '#B396AB', '#9C8298', 1.15, 0.42), Value_Jitter=0.06, Break=0.15, Lit_Tint=(1.06, 0.95, 0.88, 1.0))
    M['wall_rust'] = P('wall_rust', ashlar('#B2949F', '#A88A98', '#7E6676', 1.5, 0.55, mortar_size=0.035), Value_Jitter=0.06, Lit_Tint=(1.06, 0.95, 0.88, 1.0))
    M['brick'] = P('brick', ashlar('#9E5C55', '#925250', '#B58A82', 0.6, 0.18, mortar_size=0.04, var=0.08), Value_Jitter=0.08)
    M['brick2'] = P('brick2', ashlar('#A98A86', '#9C7E7E', '#C2AAA2', 0.6, 0.18, mortar_size=0.04), Value_Jitter=0.07)
    M['pale'] = P('pale', ashlar('#B4A2B6', '#AA98AE', '#9888A0', 1.4, 0.5), Value_Jitter=0.06)
    M['trim'] = P('trim', '#C2A6B4', Value_Jitter=0.07)
    M['frame'] = P('frame', '#CDBCC2', Value_Jitter=0.04)
    M['slate'] = P('slate', ashlar('#5C5679', '#544E70', '#4A4462', 0.40, 0.26, axis='x', mortar_size=0.05),
                   Shadow_Tint=(0.62, 0.58, 0.82, 1.0), Value_Jitter=0.08)
    M['slate_y'] = P('slate_y', ashlar('#5C5679', '#544E70', '#4A4462', 0.40, 0.26, axis='y', mortar_size=0.05),
                     Shadow_Tint=(0.62, 0.58, 0.82, 1.0), Value_Jitter=0.08)
    M['zinc'] = P('zinc', '#6A6686')
    M['chimney'] = P('chimney', '#A8887E')
    M['iron'] = P('iron', '#35303E', Value_Jitter=0.03)
    M['pave'] = P('pave', ashlar('#8E8098', '#85778F', '#6E6280', 0.9, 0.6, axis='x', mortar_size=0.03),
                  up=(0.0, 1.0, 0.0), Value_Jitter=0.07)
    M['quay'] = P('quay', ashlar('#7E7290', '#75698A', '#5E5474', 1.2, 0.45, axis='x', mortar_size=0.035, var=0.09),
                  Value_Jitter=0.06)
    M['coping'] = P('coping', '#9A8EA8')
    M['bark'] = P('bark', '#4C4050', Curved=1.0)
    M['leaf'] = leaf_mat((215.0, 38.0))
    M['shutter'] = P('shutter', '#7C8A98', Value_Jitter=0.06)
    M['box'] = P('box', '#8A5A4C')
    M['flower'] = P('flower', '#F2A0B8', Curved=1.0, Lit_Tint=(1.15, 1.0, 0.95, 1.0), Value_Jitter=0.10, Hue_Jitter=10.0)
    M['green'] = P('green', '#6C7A56', Curved=1.0)
    M['glass'] = glass_mat()
    M['room'] = room_mat()
    M['lantern'] = glow_mat('kit_lantern', '#FFD9A0', 7.0)
    M['shadow'] = shadow_mat()
    M['rail'] = rail_mat()
    M['door'] = P('door', '#5A4656')
    return M


def leaf_mat(key):
    """EnvPaint on the clumps (Curved), plus the cloud's stroked alpha rim: the crown's edge breaks into leaf dabs"""
    # pass 3 (review 3.3): sage-olive, not broccoli green: mid #7E8A63, lit tops toward #B9A878, undersides #5E5F78
    m = E.paint_mat('kit_leaf', '#7E8A63', key=key, lens=LENS, Curved=1.0, Break=0.26, Stroke_Px=16.0, haze_scale=0.10,
                    Shadow_Tint=(0.70, 0.62, 1.02, 1.0), Lit_Tint=(1.45, 1.20, 1.06, 1.0),
                    Terminator_Color=(1.0, 0.78, 0.55, 1.0), Value_Jitter=0.10, Hue_Jitter=7.0)
    if os.environ.get('ENV_FLAT') == '1':
        return m
    nt = m.node_tree; N = nt.nodes
    b = EP.NB(nt)
    g = [n for n in N if n.type == 'GROUP' and n.node_tree.name == 'EnvPaint'][0]
    em = [n for n in N if n.type == 'EMISSION'][0]
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    geo = N.new('ShaderNodeNewGeometry')
    facing = b.math('ABSOLUTE', b.vmath('DOT_PRODUCT', geo.outputs['Normal'], geo.outputs['Incoming']))
    hi = b.math('ADD', 0.30, b.math('MULTIPLY', b.math('SUBTRACT', g.outputs['Stroke'], 0.5), 0.5))
    alpha = b.maprange(facing, 0.05, hi)
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    nt.links.new(alpha, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def glow_mat(name, col, k):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = E.lin(col); e.inputs['Strength'].default_value = k
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface'])
    return m


def glass_mat():
    """unlit glass: the dusk sky seen in it (lilac, lighter at the top of each pane by the window's own v), haze"""
    m = bpy.data.materials.new('kit_glass'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); b = EP.NB(nt)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'wuv'
    v = b.sep(at.outputs['Vector'])[1]
    c0, c1 = E.lin('#3E3858'), E.lin('#7C6E96')
    col = b.mix(b.maprange(v, 0.2, 1.0), c0, c1)
    hz = nt.nodes.new('ShaderNodeGroup'); hz.node_tree = E.A.haze_group(); hz.inputs['Scale'].default_value = 0.10
    nt.links.new(col, hz.inputs['Color'])
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(hz.outputs['Color'], e.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface'])
    return m


def room_mat():
    """the lit-room card: the interior atlas by the attribute 'ruv' (u 0..1 across the card + room index, v up)"""
    m = bpy.data.materials.new('kit_room'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); b = EP.NB(nt)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'ruv'
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = interior_atlas(); tex.interpolation = 'Linear'
    tex.extension = 'EXTEND'
    nt.links.new(at.outputs['Vector'], tex.inputs['Vector'])
    hz = nt.nodes.new('ShaderNodeGroup'); hz.node_tree = E.A.haze_group(); hz.inputs['Scale'].default_value = 0.25
    nt.links.new(tex.outputs['Color'], hz.inputs['Color'])
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.6
    nt.links.new(hz.outputs['Color'], e.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface'])
    return m


def shadow_mat():
    """shadow decal: a lilac shade fading out down the decal (attribute 'sd': 0 at the member, 1 at the far edge)"""
    m = bpy.data.materials.new('kit_shadow'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); b = EP.NB(nt)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'sd'
    a = b.math('MULTIPLY', b.math('POWER', b.math('SUBTRACT', 1.0, at.outputs['Fac'], clamp=True), 1.6), 0.55)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = E.lin('#4A4068')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(a, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    return m


def spill_mat():
    """pass 3: the lit room's warm spill on the stone (review 3.1): an additive emission over the wall behind
    (Transparent + Emission), #FFB070, peak 0.60, falloff smoothstep(1, 0.35, r)^1.5 on the decal's own (-1..1) coordinates,
    stronger below the opening (light falls down and out of a window)"""
    m = bpy.data.materials.get('kit_spill')
    if m:
        return m
    m = bpy.data.materials.new('kit_spill'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); b = EP.NB(nt)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'suv'
    u, v = b.sep(at.outputs['Vector'])[0], b.sep(at.outputs['Vector'])[1]
    r2 = b.math('ADD', b.math('MULTIPLY', u, u), b.math('MULTIPLY', b.math('MULTIPLY', v, v), 1.3))
    r = b.math('SQRT', r2)
    k = b.math('POWER', b.maprange(r, 1.0, 0.35), 1.5)
    k = b.math('MULTIPLY', k, b.maprange(v, -0.6, 1.0, 1.0, 0.55, smooth=False))
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = E.lin('#FFB070')
    nt.links.new(b.math('MULTIPLY', k, 0.60), e.inputs['Strength'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(ad.outputs[0], o.inputs['Surface'])
    return m


def rail_mat():
    """wrought-iron railing card: balusters every 0.12 m, a top and bottom rail, a scroll band (the card's own uv
    'wuv' in metres); alpha cut, iron colour"""
    m = bpy.data.materials.new('kit_rail'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); b = EP.NB(nt)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'wuv'
    u, v = b.sep(at.outputs['Vector'])[0], b.sep(at.outputs['Vector'])[1]
    bal = b.math('LESS_THAN', b.math('PINGPONG', u, 0.06), 0.012)
    top = b.math('GREATER_THAN', v, 0.90)
    bot = b.math('LESS_THAN', v, 0.08)
    # scroll band: rings centred every 0.24 m at v 0.5
    cx = b.math('SUBTRACT', b.math('PINGPONG', u, 0.12), 0.12)
    cy = b.math('SUBTRACT', v, 0.5)
    rr = b.math('SQRT', b.math('ADD', b.math('MULTIPLY', cx, cx), b.math('MULTIPLY', cy, cy)))
    ring = b.math('LESS_THAN', b.math('ABSOLUTE', b.math('SUBTRACT', rr, 0.085)), 0.012)
    a = b.math('MAXIMUM', b.math('MAXIMUM', bal, top), b.math('MAXIMUM', bot, ring))
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = E.lin('#2E2838')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(a, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    return m


# ------------------------------------------------------------------ attribute-carrying quads
class AQ:
    """quads that carry a per-vertex vector attribute (glass v, room uv, railing uv, shadow fade)"""
    def __init__(self, attr, kind='VEC'):
        self.attr, self.kind = attr, kind
        self.V, self.F, self.A = [], [], []

    def quad(self, pts, vals):
        n = len(self.V)
        self.V += list(pts)
        self.A += list(vals)
        self.F.append([n, n + 1, n + 2, n + 3])

    def build(self, name, mat, coll=None):
        if not self.V:
            return None
        A = np.array(self.A, np.float32)
        if self.kind == 'VEC':
            if A.ndim == 1:
                A = np.stack([A, A, A], -1)
            ob = E.D.mesh(name, np.array(self.V, np.float32), self.F, mat=mat, c=coll)
            at = ob.data.attributes.new(self.attr, 'FLOAT_VECTOR', 'POINT')
            at.data.foreach_set('vector', A.ravel())
        else:
            ob = E.D.mesh(name, np.array(self.V, np.float32), self.F, mat=mat, c=coll)
            at = ob.data.attributes.new(self.attr, 'FLOAT', 'POINT')
            at.data.foreach_set('value', A)
        return ob


# ------------------------------------------------------------------ the facade
class Kit:
    def __init__(self, M):
        self.M = M
        self.mb = MB()
        self.glass = AQ('wuv')
        self.room = AQ('ruv')
        self.rail = AQ('wuv')
        self.shadow = AQ('sd', 'F')
        self.spillq = AQ('suv')       # pass 3: warm spill decals round lit windows (review 3.1)
        self.spill = True
        self.lanterns = []

    def shadow_strip(self, x0, x1, y, z, depth):
        """a decal 1 cm in front of a south-facing wall (y = wall plane), from z down to z - depth"""
        yy = y - 0.01
        self.shadow.quad([(x0, yy, z - depth), (x1, yy, z - depth), (x1, yy, z), (x0, yy, z)], [1.0, 1.0, 0.0, 0.0])

    def window(self, x, y, z, w, hgt, lit, room_k, bid, floor, style='std', shutters=False, box=False):
        """one opening centred at x, sill level z, in a wall whose face is the plane y (facing -y)"""
        mb, M = self.mb, 'frame'
        r = 0.32      # reveal depth
        s = 0.16      # surround width
        # reveal (the opening's sides, top and sill floor), wall stone
        mb.quad('wall', (x - w / 2, y, z), (x - w / 2, y + r, z), (x - w / 2, y + r, z + hgt), (x - w / 2, y, z + hgt))
        mb.quad('wall', (x + w / 2, y + r, z), (x + w / 2, y, z), (x + w / 2, y, z + hgt), (x + w / 2, y + r, z + hgt))
        mb.quad('wall', (x - w / 2, y, z + hgt), (x - w / 2, y + r, z + hgt), (x + w / 2, y + r, z + hgt), (x + w / 2, y, z + hgt))
        # surround (architrave), 6 cm proud
        p = 0.06
        mb.box('trim', x - w / 2 - s, x - w / 2, y - p, y, z, z + hgt + s, 'swet')
        mb.box('trim', x + w / 2, x + w / 2 + s, y - p, y, z, z + hgt + s, 'swet')
        mb.box('trim', x - w / 2, x + w / 2, y - p, y, z + hgt, z + hgt + s, 'stb')
        # sill: 12 cm proud, wider by 0.12 each side, 0.10 thick
        mb.box('trim', x - w / 2 - s - 0.12, x + w / 2 + s + 0.12, y - 0.14, y, z - 0.10, z, 'swetb')
        self.shadow_strip(x - w / 2 - s - 0.12, x + w / 2 + s + 0.12, y, z - 0.10, 0.35)
        # pass 3: the lit room's warm light spills onto the stone round the opening (a decal 1.2 cm proud, 0.7 m
        # beyond the opening each side and 0.9 m below the sill, radial falloff in the material)
        if lit and self.spill:
            yy = y - 0.19
            ex, ez0, ez1 = 0.7, 0.9, 0.5
            self.spillq.quad([(x - w / 2 - ex, yy, z - ez0), (x + w / 2 + ex, yy, z - ez0), (x + w / 2 + ex, yy, z + hgt + ez1),
                              (x - w / 2 - ex, yy, z + hgt + ez1)],
                             [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)])
        # cap: a cornice over the window (std), a pediment (ped, pass 3) or a keystone (key)
        if style == 'ped':
            x0p, x1p = x - w / 2 - s - 0.12, x + w / 2 + s + 0.12
            zc = z + hgt + s
            mb.box('trim', x0p, x1p, y - 0.16, y, zc, zc + 0.12, 'swetb')
            apex = zc + 0.12 + 0.45
            mb.tri('trim', (x0p, y - 0.16, zc + 0.12), (x1p, y - 0.16, zc + 0.12), (x, y - 0.16, apex))
            mb.quad('trim', (x0p, y - 0.16, zc + 0.12), (x, y - 0.16, apex), (x, y, apex), (x0p, y, zc + 0.12))
            mb.quad('trim', (x, y - 0.16, apex), (x1p, y - 0.16, zc + 0.12), (x1p, y, zc + 0.12), (x, y, apex))
            self.shadow_strip(x0p, x1p, y, zc, 0.3)
        elif style == 'cap':
            mb.box('trim', x - w / 2 - s - 0.10, x + w / 2 + s + 0.10, y - 0.16, y, z + hgt + s, z + hgt + s + 0.14, 'swetb')
            self.shadow_strip(x - w / 2 - s - 0.1, x + w / 2 + s + 0.1, y, z + hgt + s, 0.28)
        else:
            mb.box('trim', x - 0.13, x + 0.13, y - 0.09, y, z + hgt - 0.04, z + hgt + s + 0.06, 'swetb')
        # casement frame in the opening, 0.24 m in: outer frame 7 cm, mullion, transom at 0.72 of the height
        fy = y + 0.24
        fw = 0.07
        mb.box(M, x - w / 2, x - w / 2 + fw, fy - 0.03, fy, z, z + hgt, 's')
        mb.box(M, x + w / 2 - fw, x + w / 2, fy - 0.03, fy, z, z + hgt, 's')
        mb.box(M, x - w / 2, x + w / 2, fy - 0.03, fy, z + hgt - fw, z + hgt, 's')
        mb.box(M, x - w / 2, x + w / 2, fy - 0.03, fy, z, z + fw, 's')
        mb.box(M, x - 0.03, x + 0.03, fy - 0.035, fy, z, z + hgt * 0.72, 's')
        mb.box(M, x - w / 2, x + w / 2, fy - 0.035, fy, z + hgt * 0.72 - 0.03, z + hgt * 0.72 + 0.03, 's')
        # glass or room
        gy = fy + 0.01
        if lit:
            ry = fy + 0.35
            u0 = room_k
            self.room.quad([(x - w / 2, ry, z), (x + w / 2, ry, z), (x + w / 2, ry, z + hgt), (x - w / 2, ry, z + hgt)],
                           [((u0 + 0.0) / 4, 0.0, 0), ((u0 + 1.0) / 4, 0.0, 0), ((u0 + 1.0) / 4, 1.0, 0), ((u0 + 0.0) / 4, 1.0, 0)])
            # the room's side walls (so the reveal does not show a gap at grazing angles)
            mb.quad('room_side', (x - w / 2, fy, z), (x - w / 2, ry, z), (x - w / 2, ry, z + hgt), (x - w / 2, fy, z + hgt))
            mb.quad('room_side', (x + w / 2, ry, z), (x + w / 2, fy, z), (x + w / 2, fy, z + hgt), (x + w / 2, ry, z + hgt))
        else:
            self.glass.quad([(x - w / 2, gy, z), (x + w / 2, gy, z), (x + w / 2, gy, z + hgt), (x - w / 2, gy, z + hgt)],
                            [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)])
        if shutters:
            sw = w * 0.52
            for sx0, sx1 in ((x - w / 2 - s - sw, x - w / 2 - s), (x + w / 2 + s, x + w / 2 + s + sw)):
                mb.box('shutter', sx0, sx1, y - 0.05, y, z, z + hgt, 'swet')
                # louvre lines: 6 shallow slats (a shadow stripe each)
                for k in range(1, 9):
                    zz = z + hgt * k / 9.0
                    self.shadow.quad([(sx0, y - 0.052, zz - 0.06), (sx1, y - 0.052, zz - 0.06), (sx1, y - 0.052, zz), (sx0, y - 0.052, zz)],
                                     [0.55, 0.55, 0.0, 0.0])
        if box:
            self.flower_box(x, y - 0.14, z, w + 0.2, bid, floor)

    def flower_box(self, x, y, z, w, bid, floor):
        mb = self.mb
        mb.box('box', x - w / 2, x + w / 2, y - 0.32, y, z, z + 0.26, 'swet')
        # flowers: a row of clumps (2 per 0.3 m), colours by the fixed hash (pink, rose, cream); greens between,
        # a few trailing down the front
        # v2: clumps 0.16-0.24 m (v1's 0.09-0.14 m were a pixel at 75 m and read as a brown smear)
        n = max(3, int(w / 0.20))
        for i in range(n):
            t = (i + 0.5) / n
            cx = x - w / 2 + t * w
            kind = 'flower' if h(bid, floor, i, 3.3) < 0.66 else 'green'
            rr = 0.16 + 0.08 * h(bid, floor, i, 1.1)
            self.clump(kind, cx, y - 0.18, z + 0.34 + 0.05 * h(i, bid), rr)
            self.clump('green' if kind == 'flower' else 'flower', cx + 0.08, y - 0.30, z + 0.16, rr * 0.8)
            if h(bid, floor, i, 7.7) < 0.45:
                self.clump('green', cx, y - 0.40, z - 0.12 - 0.2 * h(i, 5.2), 0.12)

    def clump(self, mat, x, y, z, r):
        """a small octahedral dab of foliage (8 faces: cheap, and at 2-8 px it reads as a dab of paint)"""
        mb = self.mb
        p = [(x + r, y, z), (x - r, y, z), (x, y + r, z), (x, y - r, z), (x, y, z + r * 0.9), (x, y, z - r * 0.7)]
        for a, b_, c in ((4, 0, 2), (4, 2, 1), (4, 1, 3), (4, 3, 0), (5, 2, 0), (5, 1, 2), (5, 3, 1), (5, 0, 3)):
            mb.tri(mat, p[a], p[b_], p[c])

    def balcony(self, x0, x1, y, z, bid, floor, flowers=True):
        mb = self.mb
        d = 0.75
        mb.box('trim', x0, x1, y - d, y, z - 0.16, z, 'swetb')
        self.shadow_strip(x0, x1, y, z - 0.16, 0.9)
        # brackets (consoles) under the slab, every 1.2 m
        n = max(2, int((x1 - x0) / 1.2) + 1)
        for i in range(n):
            xx = x0 + 0.1 + (x1 - x0 - 0.2) * i / (n - 1)
            mb.box('trim', xx - 0.07, xx + 0.07, y - d + 0.1, y, z - 0.42, z - 0.16, 'swetb')
        # railing card on the front and the two sides, 0.95 m tall
        hr = 0.95
        L = x1 - x0
        self.rail.quad([(x0, y - d, z), (x1, y - d, z), (x1, y - d, z + hr), (x0, y - d, z + hr)],
                       [(0, 0, 0), (L, 0, 0), (L, hr, 0), (0, hr, 0)])
        for xx in (x0, x1):
            self.rail.quad([(xx, y, z), (xx, y - d, z), (xx, y - d, z + hr), (xx, y, z + hr)],
                           [(0, 0, 0), (d, 0, 0), (d, hr, 0), (0, hr, 0)])
        mb.box('iron', x0, x1, y - d - 0.03, y - d + 0.03, z + hr - 0.04, z + hr + 0.02, 'swet')
        if flowers:
            # pots along the railing and trailing flowers through it (KF36's balconies)
            n = max(4, int(L / 0.22))
            for i in range(n):
                t = (i + 0.5) / n
                xx = x0 + t * L
                kind = 'flower' if h(bid, floor, i, 5.5) < 0.55 else 'green'
                self.clump(kind, xx, y - d + 0.18, z + hr + 0.08 + 0.06 * h(i, 2.2), 0.17 + 0.07 * h(i, bid))
                if h(bid, floor, i, 9.9) < 0.4:
                    self.clump('green', xx, y - d - 0.05, z + hr - 0.25 - 0.3 * h(i, 4.4), 0.08)
                if h(bid, floor, i, 6.1) < 0.25:
                    self.clump('flower', xx, y - d - 0.06, z + hr - 0.5 - 0.2 * h(i, 3.4), 0.07)

    def wall_with_openings(self, x0, x1, y, z0, z1, holes, mat='wall'):
        """a facade strip (x0..x1, z0..z1) at plane y with rectangular holes [(hx0, hx1, hz0, hz1)] on one floor:
        piers between holes, spandrels above and below (a real wall, not boolean holes)"""
        mb = self.mb
        hs = sorted(holes)
        xs = [x0]
        for (a, b_, c, d) in hs:
            xs += [a, b_]
        xs.append(x1)
        # piers
        for i in range(0, len(xs), 2):
            a, b_ = xs[i], xs[i + 1]
            if b_ > a + 1e-4:
                mb.quad(mat, (a, y, z0), (b_, y, z0), (b_, y, z1), (a, y, z1))
        for (a, b_, c, d) in hs:
            if c > z0:
                mb.quad(mat, (a, y, z0), (b_, y, z0), (b_, y, c), (a, y, c))
            if d < z1:
                mb.quad(mat, (a, y, d), (b_, y, d), (b_, y, z1), (a, y, z1))

    def facade(self, bid, x0, x1, y, z0, floors, pitch=3.2, gf_h=4.4, fl_h=3.3, lit_p=0.35, mat='wall',
               balconies=(), boxes=(), shutters=False, mansard=True, dormer_every=2, depth=14.0, cap_floors=(1,),
               ground='shops', cornice=True, attic_h=None):
        """a building front on the plane y (facing -y) from x0 to x1, ground at z0. Returns the eave height."""
        mb = self.mb
        L = x1 - x0
        nb = max(2, int(round((L - 1.0) / pitch)))
        pb = (L - 1.0) / nb
        bx = [x0 + 0.5 + pb * (i + 0.5) for i in range(nb)]
        z = z0
        # ground floor
        w_g, h_g = min(pb * 0.62, 2.0), gf_h * 0.66
        holes = []
        for i, x in enumerate(bx):
            holes.append((x - w_g / 2, x + w_g / 2, z + 0.5 if ground == 'shops' else z + 1.0, z + 0.5 + h_g))
        self.wall_with_openings(x0, x1, y, z, z + gf_h, holes, 'wall_rust' if mat == 'wall' else mat)
        for i, x in enumerate(bx):
            a, b_, c, d = holes[i]
            lit = h(bid, 0.0, i // 2, 1.7) < lit_p + 0.15
            self.window(x, y, c, b_ - a, d - c, lit, int(h(bid, 0, i, 2.2) * 4) % 4, bid, 0, style='cap')
        # string course over the ground floor
        mb.box('trim', x0, x1, y - 0.22, y, z + gf_h - 0.18, z + gf_h + 0.05, 'swetb')
        self.shadow_strip(x0, x1, y, z + gf_h - 0.18, 0.5)
        z += gf_h
        for f in range(1, floors):
            top = f == floors - 1 and attic_h is not None
            fh = attic_h if top else fl_h
            ww = min(pb * 0.46, 1.35)
            wh = fh * (0.50 if top else 0.62)
            sill = z + (0.55 if top else 0.75)
            holes = [(x - ww / 2, x + ww / 2, sill, sill + wh) for x in bx]
            self.wall_with_openings(x0, x1, y, z, z + fh, holes, mat)
            for i, x in enumerate(bx):
                lit = h(bid, f, i // 2, 1.7) < lit_p
                sh = shutters and (h(bid, i, 0.3) < 0.7)
                bxx = (f, i) in boxes
                self.window(x, y, sill, ww, wh, lit, int(h(bid, f, i, 2.2) * 4) % 4, bid, f,
                            style='cap' if f in cap_floors else 'key', shutters=sh, box=bxx)
            for (bf, i0, i1) in balconies:
                if bf == f:
                    self.balcony(bx[i0] - pb * 0.45, bx[i1] + pb * 0.45, y, sill, bid, f)
            if f < floors - 1:
                mb.box('trim', x0, x1, y - 0.10, y, z + fh - 0.06, z + fh + 0.08, 'swetb')
                self.shadow_strip(x0, x1, y, z + fh - 0.06, 0.22)
            z += fh
        # quoins at the two ends: alternating long and short blocks (a 0.6/0.35 m rhythm), 4 cm proud
        k = 0
        zz = z0 + gf_h
        while zz < z - 0.3:
            hq = 0.5
            wq = 0.75 if k % 2 == 0 else 0.45
            mb.box('trim', x0, x0 + wq, y - 0.04, y, zz, zz + hq - 0.04, 'swetb')
            mb.box('trim', x1 - wq, x1, y - 0.04, y, zz, zz + hq - 0.04, 'swetb')
            zz += hq
            k += 1
        # end walls (so the building has depth where a gap or the street shows it)
        mb.quad(mat, (x0, y + depth, z0), (x0, y, z0), (x0, y, z), (x0, y + depth, z))
        mb.quad(mat, (x1, y, z0), (x1, y + depth, z0), (x1, y + depth, z), (x1, y, z))
        if cornice:
            # stepped cornice: three members, 0.18 / 0.42 / 0.70 m proud, the top one with a shadow decal under it
            mb.box('trim', x0 - 0.1, x1 + 0.1, y - 0.18, y, z, z + 0.25, 'swetb')
            mb.box('trim', x0 - 0.2, x1 + 0.2, y - 0.42, y, z + 0.25, z + 0.42, 'swetb')
            mb.box('trim', x0 - 0.3, x1 + 0.3, y - 0.70, y, z + 0.42, z + 0.66, 'swetb')
            # modillions under the top member every 0.8 m
            xm = x0
            while xm < x1:
                mb.box('trim', xm, xm + 0.14, y - 0.66, y - 0.42, z + 0.30, z + 0.42, 'swetb')
                xm += 0.8
            self.shadow_strip(x0, x1, y, z, 0.9)
            z += 0.66
        if mansard:
            self.mansard(bid, x0 - 0.3, x1 + 0.3, y - 0.5, z, depth + 0.5, bx, pb, dormer_every, lit_p)
        return z

    def hero_facade(self, bid, x0, y, z0, nb=9, floors=5, pitch=4.2, fl_h=3.75, lit_p=0.45, mat='wall', depth=16.0,
                    dormer_every=2):
        """pass 3 hero front (review 3.1, KF36): 9 bays by 5 floors; ground floor 1.4x the upper floor height;
        windows 1.9x as tall as wide; three window types placed by rule, not hash: the piano nobile (floor 1) has
        cornice caps and balconies on bays 3 and 7, floor 2 has pediments, floors 3-4 keystones; the central bay is
        1.25x wider on every floor; 40-50 % of the rooms lit (the flat rule, clustered), each with its spill.
        Returns (x1, eave height)."""
        mb = self.mb
        gf_h = 1.4 * fl_h
        L = nb * pitch + 1.0
        x1 = x0 + L
        bx = [x0 + 0.5 + pitch * (i + 0.5) for i in range(nb)]
        mid = nb // 2
        z = z0
        w_g, h_g = min(pitch * 0.5, 2.1), gf_h * 0.70
        holes = [(x - w_g / 2 * (1.25 if i == mid else 1), x + w_g / 2 * (1.25 if i == mid else 1), z + 0.5, z + 0.5 + h_g)
                 for i, x in enumerate(bx)]
        self.wall_with_openings(x0, x1, y, z, z + gf_h, holes, 'wall_rust' if mat == 'wall' else mat)
        for i, x in enumerate(bx):
            a, b_, c, d = holes[i]
            lit = h(bid, 0.0, i // 2, 1.7) < lit_p + 0.10
            self.window(x, y, c, b_ - a, d - c, lit, int(h(bid, 0, i, 2.2) * 4) % 4, bid, 0, style='cap')
        mb.box('trim', x0, x1, y - 0.24, y, z + gf_h - 0.2, z + gf_h + 0.06, 'swetb')
        self.shadow_strip(x0, x1, y, z + gf_h - 0.2, 0.55)
        z += gf_h
        for f in range(1, floors):
            ww = min(pitch * 0.34, 1.40) * (0.92 if f >= 3 else 1.0)
            wh = 1.9 * ww * (1.06 if f == 1 else 1.0)
            sill = z + (fl_h - wh) * 0.45
            style = 'cap' if f == 1 else ('ped' if f == 2 else 'key')
            holes = []
            for i, x in enumerate(bx):
                wi = ww * (1.25 if i == mid else 1.0)
                holes.append((x - wi / 2, x + wi / 2, sill, sill + wh))
            self.wall_with_openings(x0, x1, y, z, z + fl_h, holes, mat)
            for i, x in enumerate(bx):
                lit = h(bid, f, i // 2, 1.7) < lit_p
                self.window(x, y, sill, holes[i][1] - holes[i][0], wh, lit, int(h(bid, f, i, 2.2) * 4) % 4, bid, f,
                            style=style, box=(f == 2 and i in (1, 5)))
            if f == 1:
                for i in (2, 6):
                    self.balcony(bx[i] - pitch * 0.42, bx[i] + pitch * 0.42, y, sill, bid, f)
            if f < floors - 1:
                mb.box('trim', x0, x1, y - 0.12, y, z + fl_h - 0.07, z + fl_h + 0.09, 'swetb')
                self.shadow_strip(x0, x1, y, z + fl_h - 0.07, 0.25)
            z += fl_h
        k = 0
        zz = z0 + gf_h
        while zz < z - 0.3:
            wq = 0.75 if k % 2 == 0 else 0.45
            mb.box('trim', x0, x0 + wq, y - 0.04, y, zz, zz + 0.46, 'swetb')
            mb.box('trim', x1 - wq, x1, y - 0.04, y, zz, zz + 0.46, 'swetb')
            zz += 0.5
            k += 1
        mb.quad(mat, (x0, y + depth, z0), (x0, y, z0), (x0, y, z), (x0, y + depth, z))
        mb.quad(mat, (x1, y, z0), (x1, y + depth, z0), (x1, y + depth, z), (x1, y, z))
        mb.box('trim', x0 - 0.1, x1 + 0.1, y - 0.18, y, z, z + 0.25, 'swetb')
        mb.box('trim', x0 - 0.2, x1 + 0.2, y - 0.42, y, z + 0.25, z + 0.42, 'swetb')
        mb.box('trim', x0 - 0.3, x1 + 0.3, y - 0.70, y, z + 0.42, z + 0.66, 'swetb')
        xm = x0
        while xm < x1:
            mb.box('trim', xm, xm + 0.14, y - 0.66, y - 0.42, z + 0.30, z + 0.42, 'swetb')
            xm += 0.8
        self.shadow_strip(x0, x1, y, z, 0.9)
        z += 0.66
        self.mansard(bid, x0 - 0.3, x1 + 0.3, y - 0.5, z, depth + 0.5, bx, pitch, dormer_every, lit_p)
        return x1, z

    def mansard(self, bid, x0, x1, y, z, depth, bx, pb, every, lit_p):
        """lower slope 70 deg (5.2 m tall, slate), upper slope 20 deg to a ridge, zinc roll at the break; dormers
        with gabled roofs on every second bay; chimneys on the party walls"""
        mb = self.mb
        hl = 5.2
        inset = hl / math.tan(math.radians(70))
        zb = z + hl
        mb.quad('slate', (x0, y, z), (x1, y, z), (x1, y + inset, zb), (x0, y + inset, zb))
        # hips at the two ends (the slope returns on the sides)
        mb.quad('slate_y', (x0, y + depth, z), (x0, y, z), (x0 + inset, y + inset, zb), (x0 + inset, y + depth - inset, zb))
        mb.quad('slate_y', (x1, y, z), (x1, y + depth, z), (x1 - inset, y + depth - inset, zb), (x1 - inset, y + inset, zb))
        # upper slope to the ridge line
        ym = y + depth / 2
        zr = zb + (ym - y - inset) * math.tan(math.radians(20))
        mb.quad('zinc', (x0 + inset, y + inset, zb), (x1 - inset, y + inset, zb), (x1 - inset, ym, zr), (x0 + inset, ym, zr))
        mb.box('zinc', x0 + inset, x1 - inset, y + inset - 0.08, y + inset + 0.08, zb, zb + 0.12, 'swet')
        # dormers
        for i, x in enumerate(bx):
            if i % every != (every // 2) % every:
                continue
            w, hh = 1.2, 1.7
            zd = z + 1.2
            yf = y + (zd - z) / math.tan(math.radians(70)) - 0.55
            mb.box('slate_y', x - w / 2 - 0.15, x + w / 2 + 0.15, yf, yf + 1.2, zd, zd + hh, 'we')
            ww, wh = w * 0.62, hh * 0.62
            self.wall_with_openings(x - w / 2 - 0.15, x + w / 2 + 0.15, yf, zd, zd + hh,
                                    [(x - ww / 2, x + ww / 2, zd + 0.3, zd + 0.3 + wh)], 'zinc')
            # gable roof
            rz = zd + hh
            ridge = rz + 0.75
            mb.quad('slate_y', (x - w / 2 - 0.3, yf - 0.1, rz - 0.05), (x, yf - 0.1, ridge), (x, yf + 1.6, ridge), (x - w / 2 - 0.3, yf + 1.6, rz - 0.05))
            mb.quad('slate_y', (x, yf - 0.1, ridge), (x + w / 2 + 0.3, yf - 0.1, rz - 0.05), (x + w / 2 + 0.3, yf + 1.6, rz - 0.05), (x, yf + 1.6, ridge))
            mb.tri('trim', (x - w / 2 - 0.15, yf, rz), (x + w / 2 + 0.15, yf, rz), (x, yf, ridge - 0.05))
            lit = h(bid, 9.0, i, 1.7) < lit_p + 0.1
            self.window(x, yf - 0.001, zd + 0.3, ww, wh, lit, int(h(bid, 9, i, 2.2) * 4) % 4, bid, 9, style='key')
        # chimneys on the two party walls and one in the middle: stack 1.1 x 0.7 m, 2.2 m over the ridge, pots
        for cx in (x0 + 1.2, (x0 + x1) / 2 + 0.6, x1 - 1.2):
            mb.box('chimney', cx - 0.55, cx + 0.55, ym - 0.35, ym + 0.35, zr - 1.0, zr + 2.0, 'swet')
            mb.box('trim', cx - 0.62, cx + 0.62, ym - 0.42, ym + 0.42, zr + 2.0, zr + 2.15, 'swetb')
            for k in (-0.25, 0.25):
                mb.box('chimney', cx + k - 0.09, cx + k + 0.09, ym - 0.09, ym + 0.09, zr + 2.15, zr + 2.5, 'swet')

    def quay(self, x0, x1, y_face=0.0, z_top=2.0, y_back=16.0, z_water=0.0):
        mb = self.mb
        mb.quad('quay', (x0, y_face, z_water - 1.0), (x1, y_face, z_water - 1.0), (x1, y_face, z_top - 0.3), (x0, y_face, z_top - 0.3))
        mb.box('coping', x0, x1, y_face - 0.08, y_face + 0.6, z_top - 0.3, z_top, 'swetb')
        mb.quad('pave', (x0, y_face + 0.6, z_top), (x1, y_face + 0.6, z_top), (x1, y_back, z_top), (x0, y_back, z_top))
        # the kerb line 3.2 m in (the road edge behind the promenade)
        mb.box('coping', x0, x1, y_back - 0.2, y_back, z_top, z_top + 0.12, 'st')

    def lamp(self, x, y, z):
        """cast-iron post 4.2 m: base plinth, fluted shaft (octagonal), collar, a four-sided lantern with a cap"""
        mb = self.mb
        mb.box('iron', x - 0.16, x + 0.16, y - 0.16, y + 0.16, z, z + 0.5, 'swent')
        r = 0.055
        for k in range(8):
            a0, a1 = k * math.pi / 4, (k + 1) * math.pi / 4
            p0 = (x + r * math.cos(a0), y + r * math.sin(a0))
            p1 = (x + r * math.cos(a1), y + r * math.sin(a1))
            mb.quad('iron', (p0[0], p0[1], z + 0.5), (p1[0], p1[1], z + 0.5), (p1[0], p1[1], z + 3.9), (p0[0], p0[1], z + 3.9))
        mb.box('iron', x - 0.11, x + 0.11, y - 0.11, y + 0.11, z + 3.85, z + 3.95, 'swentb')
        mb.box('lantern', x - 0.17, x + 0.17, y - 0.17, y + 0.17, z + 3.95, z + 4.45, 'swentb')
        mb.box('iron', x - 0.24, x + 0.24, y - 0.24, y + 0.24, z + 4.45, z + 4.55, 'swentb')
        mb.tri('iron', (x - 0.2, y - 0.2, z + 4.55), (x + 0.2, y - 0.2, z + 4.55), (x, y, z + 4.8))
        mb.tri('iron', (x + 0.2, y + 0.2, z + 4.55), (x - 0.2, y + 0.2, z + 4.55), (x, y, z + 4.8))
        self.lanterns.append((x, y, z + 4.2))

    def tree(self, x, y, z, design, scale=1.0):
        """4 designs (limb count, crown width, height): limbs are tapered square cylinders; clumps sit on a shell
        round the limb ends; each clump is a flattened icosphere (subdiv 1) 0.9-1.5 m"""
        D4 = [(3, 3.2, 8.5), (4, 3.8, 9.5), (5, 4.2, 10.5), (4, 3.0, 8.0), (3, 2.3, 12.0)]
        # pass 3: design 4 is a second species (tall, narrow): the caller makes every third tree one (review 3.3)
        nl, cr, ht = D4[design]
        cr *= scale; ht *= scale
        mb = self.mb

        def limb(a, b_, r0, r1):
            ax = np.array(b_) - np.array(a)
            L = np.linalg.norm(ax)
            ax /= L
            t1 = np.cross(ax, [0, 0, 1.0]) if abs(ax[2]) < 0.95 else np.cross(ax, [1.0, 0, 0])
            t1 /= np.linalg.norm(t1)
            t2 = np.cross(ax, t1)
            ring = lambda c, r: [tuple(np.array(c) + r * (math.cos(k * math.pi / 2) * t1 + math.sin(k * math.pi / 2) * t2)) for k in range(4)]
            A, B = ring(a, r0), ring(b_, r1)
            for k in range(4):
                mb.quad('bark', A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k])
        fork = (x, y, z + ht * 0.42)
        limb((x, y, z), fork, 0.22 * scale, 0.17 * scale)
        ends = []
        for i in range(nl):
            a = i * 2 * math.pi / nl + design * 0.7
            e = (x + cr * 0.55 * math.cos(a), y + cr * 0.45 * math.sin(a), z + ht * (0.66 + 0.10 * h(design, i, 1.1)))
            limb(fork, e, 0.13 * scale, 0.06 * scale)
            ends.append(e)
        centre = np.array([x, y, z + ht * 0.72])
        n = int((44 + 7 * nl) * 0.67)        # pass 3: a third fewer clumps
        GA = math.pi * (3 - math.sqrt(5))
        pts = []
        for i in range(n):
            t = (i + 0.5) / n
            zz = 1 - 1.55 * t              # shell from the top down to -0.55 (the crown's underside is flatter)
            rr = math.sqrt(max(0.0, 1 - zz * zz))
            a = i * GA + design
            lobe = 0.78 + 0.44 * h(design, i, 8.1)        # crown lobes: the shell radius varies +-22 %
            p = centre + lobe * np.array([cr * rr * math.cos(a), cr * 0.85 * rr * math.sin(a), cr * 0.70 * zz])
            pts.append((p, (0.65 + 0.70 * h(design, i, 3.7)) * 1.15))     # pass 3: +-35 %, 15 % bigger (fewer)
        for e in ends:
            pts.append((np.array(e), 1.2))
        return pts

    def build(self, name, coll=None):
        M = self.M
        mats = dict(M)
        mats['room_side'] = M['room']
        obs = self.mb.build(name, mats, coll=coll)
        for aq, nm, mat in ((self.glass, 'glass', M['glass']), (self.room, 'room', M['room']),
                            (self.rail, 'rail', M['rail']), (self.shadow, 'shadow', M['shadow']),
                            (self.spillq, 'spill', M.get('spill') or spill_mat())):
            ob = aq.build('%s_%s' % (name, nm), mat, coll=coll)
            if ob:
                obs.append(ob)
        return obs


def crown_object(name, pts, mat, coll=None):
    """all clumps of all trees as one mesh of flattened icospheres (subdiv 1, 20 faces each)"""
    import bmesh
    bm = bmesh.new()
    for (p, r) in pts:
        m = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        for v in m['verts']:
            v.co.x = v.co.x * 1.0 + p[0]
            v.co.y = v.co.y * 1.0 + p[1]
            v.co.z = v.co.z * 0.78 + p[2]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob
