"""The painted finish, in the materials (review-lookdev-v1 section 4: 'put the strokes in the materials').

Three pieces, saved in blend/paint_lib.blend so every shot links the same ones:

1. STROKE ATLAS (numpy, no random generator: every variation is the fixed hash h()). A tileable 1024 x 1024 image of
   about 430 overlapping brush dabs laid on a staggered brick grid, all running along the image's u axis (the stroke
   direction). Each dab: length 128 px (+-22 %), width 36 px (+-18 %), tilt +-7 deg, one blunt loaded end and one
   tapered dry end, a ragged outline (1D hash noise along the rim), 5-8 bristle streaks along its length. Channels:
   R = the dab's value offset (0.5 neutral), G = its hue offset (0.5 neutral), B = bristle streaks and the thin paint
   ridge where one dab overlaps another (0.5 neutral). Every pixel is covered by some dab (as in a painting), so the
   dab boundaries show as small value and hue steps, never as gaps.
   Why these numbers: the concept paintings' strokes are 15-35 px long and 3.5 : 1 long to wide at 1080p; hue steps
   between neighbouring strokes are about 3-5 deg, value steps 4-7 %.

2. EnvPaint (shader node group, output Color into an Emission shader: the film's pre-lit rule, no lights sampled).
   * stroke space: T = normalize(N x Up) (the surface tangent that runs across Up; Up = world z for walls, roofs and
     foliage, so strokes lie along ashlar rows and roof courses; Up = the view ray for the cloud, so strokes run
     along each lobe's silhouette; Up = world y for water, so strokes lie across the river), B = N x T;
     u = P.T, v = P.B, P in world or object space (object space for things that move, so strokes stick).
   * screen-constant size: the stroke's world length = Stroke Px x view distance x 36 / (Lens x 1920). The atlas is
     sampled at the two powers of two around that size and cross-faded (smoothstep), so strokes stay 20-30 px on
     screen at 2 m or 2 km and never pop as the camera moves (the octave changes are fades).
   * painted light: L = (N.Key) x Light Mul + Light Add, broken by the strokes (L += Break x (stroke - 0.5)), so the
     terminator is a line of dabs, not a smooth gradient. Shadow side: base x Shadow Tint (lilac), lifted a little
     toward the terminator (reflected light); lit side: base x Lit Tint (peach), rising slowly to the top; a warm
     rose band at the terminator (the painters' 'hot edge'). Light Mul 0 + Light Add t drives it from a baked term.
   * jitter inside strokes: value x (1 +- Value Jitter), hue +- Hue Jitter deg, bristles +- 4 %.
   * canvas tooth: a 3 px grain fixed to the screen (window coordinates), multiplied only into mid and light values
     (luminance 0.15-0.5 ramp), so the darks never go grey (review 4.3).

3. EnvPaintSky (shader group for the world): the same atlas laid in sky space (azimuth, elevation) along the wind,
   value +-5 %, hue +-3 deg, so the sky carries strokes like the paintings' skies.

The compositor finish (Kuwahara anisotropic at size 4-6, only to blend strokes, plus nothing else) lives in env_common.

Run: MESA_SHADER_CACHE_DISABLE=true python3.13 env_paint.py   (writes bake/stroke_atlas.png, blend/paint_lib.blend)
"""
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.dirname(HERE)
BAKE = os.path.join(ENV, 'bake')
BLEND = os.path.join(ENV, 'blend')
os.makedirs(BAKE, exist_ok=True)
os.makedirs(BLEND, exist_ok=True)
ATLAS = os.path.join(BAKE, 'stroke_atlas.png')
LIB = os.path.join(BLEND, 'paint_lib.blend')
SZ = 1024
STROKE_LEN_UNITS = 128.0 / SZ     # one stroke's length as a fraction of the tile
# pass 3 (review-lookdev-v2 5.1): strokes read as 20-30 px stains; the paintings' strokes are 40-80 px. Every
# material's Stroke Px is multiplied by this inside EnvStrokes, so one number doubles the whole film's brush
# (walls 26 -> 52 px, cloud 40 -> 80 px); the dab count per area falls to a quarter with it.
FINISH_STROKE_SCALE = 2.0
# pass 3: value jitter is scaled by luminance (darks x DARK_K, lights x LIGHT_K) so the darks stay calm (+-4 %) and
# the colour life sits in the lights (+-8 %, hue mostly there too, pushed warm), as in KF01 and KF36
JIT_DARK_K, JIT_LIGHT_K = 0.62, 1.35
HUE_DARK_K, HUE_LIGHT_K = 0.40, 1.25


def h(*k):
    v = 0.0
    for i, x in enumerate(k):
        v += x * (12.9898, 78.233, 37.719, 19.173, 53.47)[i % 5]
    v = math.sin(v) * 43758.5453
    return v - math.floor(v)


def hv(a, b, c=0.0):
    v = np.sin(a * 12.9898 + b * 78.233 + c * 37.719) * 43758.5453
    return v - np.floor(v)


def noise1(x, k):
    """smooth 1D value noise (cubic), x in cells"""
    i = np.floor(x)
    f = x - i
    f = f * f * (3 - 2 * f)
    return hv(i, k) * (1 - f) + hv(i + 1, k) * f


def make_atlas(path=ATLAS):
    L0, W0 = 128.0, 36.0
    cols, rows = 12, 36                      # 1024/12 = 85 px column pitch (0.67 L: overlap), 1024/36 = 28 px rows
    cw, rh = SZ / cols, SZ / rows
    R = np.full((SZ, SZ), 0.5, np.float32)
    G = np.full((SZ, SZ), 0.5, np.float32)
    B = np.full((SZ, SZ), 0.5, np.float32)
    top = np.full((SZ, SZ), -1.0, np.float32)
    dabs = []
    for r in range(rows):
        for c in range(cols):
            x = (c + 0.5 + (0.5 if r % 2 else 0.0)) * cw + (h(r, c, 1.1) - 0.5) * 0.5 * cw
            y = (r + 0.5) * rh + (h(r, c, 2.3) - 0.5) * 0.5 * rh
            order = h(r, c, 3.7)            # the painting order (which dab lies on top)
            dabs.append((order, x, y, r, c))
    dabs.sort()
    for n, (order, x, y, r, c) in enumerate(dabs):
        L = L0 * (0.78 + 0.44 * h(r, c, 4.1))
        W = W0 * (0.82 + 0.36 * h(r, c, 5.3))
        ang = math.radians((h(r, c, 6.7) - 0.5) * 14.0)
        val = (h(r, c, 7.9) - 0.5) * 2.0       # -1..1
        hue = (h(r, c, 8.3) - 0.5) * 2.0
        # pass 3: a painter lays most strokes near the local value and few far from it: |v|^1.7 peaks the
        # distribution at 0 (v2's uniform spread read as camouflage patches, review 5.1)
        val = math.copysign(abs(val) ** 1.7, val)
        hue = math.copysign(abs(hue) ** 1.4, hue)
        flip = 1.0 if h(r, c, 9.1) > 0.5 else -1.0   # which end is loaded (blunt)
        nb = 5 + int(h(r, c, 10.3) * 4)              # bristle count across the width
        ca, sa = math.cos(ang), math.sin(ang)
        m = int(L * 0.62 + W) + 2
        xi0, yi0 = int(x) - m, int(y) - m
        yy, xx = np.mgrid[yi0:yi0 + 2 * m, xi0:xi0 + 2 * m].astype(np.float32)
        dx, dy = xx - x, yy - y
        s = (dx * ca + dy * sa) / (L * 0.5)      # -1..1 along
        t = (-dx * sa + dy * ca) / (W * 0.5)     # -1..1 across
        # width profile: blunt at the loaded end, tapering to 35 % at the dry end
        sl = s * flip
        prof = np.where(sl < 0, np.sqrt(np.clip(1 - sl * sl, 0, 1)) ** 0.35,
                        (1 - 0.65 * np.clip(sl, 0, 1) ** 1.6))
        rag = 0.12 * (noise1((s + 1) * 9.0, n * 1.3) - 0.5) * 2
        rag_end = 0.10 * (noise1((t + 1) * 6.0, n * 2.1) - 0.5) * 2
        inside = (np.abs(t) < prof * (1.0 + rag)) & (np.abs(s) < 1.0 + rag_end)
        # distance inside the rim (for the ridge), in units of the half width
        rim = np.clip(prof * (1.0 + rag) - np.abs(t), 0, None)
        bristle = noise1((t + 1) * nb * 0.5 * 2.0, n * 3.7 + 0.5)
        dry = np.clip(sl * 0.5 + 0.5, 0, 1)        # 0 at the loaded end, 1 at the dry end
        br = 0.5 + 0.5 * (bristle - 0.5) * (0.6 + 1.2 * dry)
        ridge = np.where(rim < 0.12, 0.5 + 0.35 * (1 - rim / 0.12), 0.0)
        bval = np.maximum(br, ridge)
        yi = (yy.astype(np.int64)) % SZ
        xi = (xx.astype(np.int64)) % SZ
        sel = inside
        # pass 3: value also runs along the dab (the loaded end 12 % of the range lighter than the dry end), so a
        # dab reads as a stroke with a direction, not a flat patch
        R[yi[sel], xi[sel]] = np.clip(0.5 + 0.5 * (0.80 * val - 0.24 * sl[sel]), 0.0, 1.0)
        G[yi[sel], xi[sel]] = 0.5 + 0.5 * hue
        B[yi[sel], xi[sel]] = bval[sel]
        top[yi[sel], xi[sel]] = n
    cover = (top >= 0).mean()
    import bpy
    img = bpy.data.images.new('stroke_atlas', SZ, SZ, alpha=False)
    px = np.stack([R, G, B, np.ones_like(R)], -1)[::-1].astype(np.float32)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    print('atlas', path, 'dabs', len(dabs), 'coverage %.3f' % cover, flush=True)
    return path


# ------------------------------------------------------------------ node helpers
class NB:
    def __init__(self, nt):
        self.nt, self.N, self.L = nt, nt.nodes, nt.links.new

    def math(self, op, a=None, b=None, clamp=False, c=None):
        n = self.N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                self.L(v, n.inputs[i])
        return n.outputs[0]

    def vmath(self, op, a=None, b=None, scale=None):
        n = self.N.new('ShaderNodeVectorMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (tuple, list)):
                n.inputs[i].default_value = v
            else:
                self.L(v, n.inputs[i])
        if scale is not None:
            if isinstance(scale, (int, float)):
                n.inputs['Scale'].default_value = scale
            else:
                self.L(scale, n.inputs['Scale'])
        return n.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else n.outputs['Vector']

    def mix(self, fac, a, b, blend='MIX', clamp=False):
        n = self.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = blend; n.clamp_result = clamp
        for sock, v in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, (int, float)):
                sock.default_value = v
            elif isinstance(v, (tuple, list)):
                sock.default_value = v
            else:
                self.L(v, sock)
        return n.outputs[2]

    def vmix(self, fac, a, b):
        n = self.N.new('ShaderNodeMix'); n.data_type = 'VECTOR'; n.factor_mode = 'UNIFORM'
        for sock, v in ((n.inputs['Factor'], fac), (n.inputs[4], a), (n.inputs[5], b)):
            if isinstance(v, (int, float, tuple, list)):
                sock.default_value = v
            else:
                self.L(v, sock)
        return n.outputs[1]

    def maprange(self, x, a0, a1, b0=0.0, b1=1.0, smooth=True, clamp=True):
        n = self.N.new('ShaderNodeMapRange'); n.clamp = clamp
        if smooth:
            n.interpolation_type = 'SMOOTHSTEP'
        self.L(x, n.inputs[0])
        for i, v in zip((1, 2, 3, 4), (a0, a1, b0, b1)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                self.L(v, n.inputs[i])
        return n.outputs[0]

    def sep(self, v):
        n = self.N.new('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs

    def sepc(self, v):
        n = self.N.new('ShaderNodeSeparateColor'); self.L(v, n.inputs[0]); return n.outputs

    def comb(self, x, y, z=0.0):
        n = self.N.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                self.L(v, n.inputs[i])
        return n.outputs[0]

    def img(self, image, vec, interp='Linear'):
        n = self.N.new('ShaderNodeTexImage'); n.image = image; n.interpolation = interp; n.extension = 'REPEAT'
        self.L(vec, n.inputs['Vector'])
        return n.outputs['Color']


def atlas_image():
    import bpy
    im = bpy.data.images.get('stroke_atlas')
    if im is None or not im.has_data:
        if not os.path.exists(ATLAS):
            make_atlas()
        im = bpy.data.images.load(ATLAS, check_existing=True)
        im.name = 'stroke_atlas'
    im.colorspace_settings.name = 'Non-Color'
    return im


def _sock(ng, name, kind, default=None, mn=None, mx=None, io='INPUT'):
    s = ng.interface.new_socket(name, in_out=io, socket_type=kind)
    if default is not None:
        s.default_value = default
    if mn is not None:
        s.min_value = mn
    if mx is not None:
        s.max_value = mx
    return s


def env_strokes_group():
    """EnvStrokes(Up, Flow From View, Object Space, Curved, Use Stroke UV, Stroke Px, Lens) -> Value, Hue, Bristle:
    the stroke atlas sampled in the surface's stroke frame at a screen-constant size (two octaves cross-faded)."""
    import bpy
    ng = bpy.data.node_groups.get('EnvStrokes')
    if ng:
        return ng
    ng = bpy.data.node_groups.new('EnvStrokes', 'ShaderNodeTree')
    S = 'NodeSocketFloat'
    _sock(ng, 'Up', 'NodeSocketVector', default=(0.0, 0.0, 1.0))
    _sock(ng, 'Flow From View', S, 0.0, 0.0, 1.0)
    _sock(ng, 'Object Space', S, 0.0, 0.0, 1.0)
    _sock(ng, 'Curved', S, 0.0, 0.0, 1.0)
    _sock(ng, 'Use Stroke UV', S, 0.0, 0.0, 1.0)
    _sock(ng, 'Stroke Px', S, 26.0, 2.0, 400.0)
    _sock(ng, 'Lens', S, 28.0, 5.0, 300.0)
    _sock(ng, 'Value', S, io='OUTPUT')
    _sock(ng, 'Hue', S, io='OUTPUT')
    _sock(ng, 'Bristle', S, io='OUTPUT')
    b = NB(ng)
    gi = b.N.new('NodeGroupInput'); go = b.N.new('NodeGroupOutput')
    I = gi.outputs
    geo = b.N.new('ShaderNodeNewGeometry')
    tc = b.N.new('ShaderNodeTexCoord')
    cd = b.N.new('ShaderNodeCameraData')
    Nrm = geo.outputs['Normal']
    up = b.vmix(I['Flow From View'], I['Up'], geo.outputs['Incoming'])
    t_raw = b.vmath('CROSS_PRODUCT', Nrm, up)
    t_fb2 = b.vmath('SCALE', b.vmath('CROSS_PRODUCT', Nrm, (1.0, 0.0, 0.0)), scale=0.002)
    T = b.vmath('NORMALIZE', b.vmath('ADD', t_raw, t_fb2))
    Bt = b.vmath('CROSS_PRODUCT', Nrm, T)
    P = b.vmix(I['Object Space'], geo.outputs['Position'], tc.outputs['Object'])
    uv_tan = b.comb(b.vmath('DOT_PRODUCT', P, T), b.vmath('DOT_PRODUCT', P, Bt))
    # curved forms (foliage, trunks): the tangent frame collapses on a sphere (P.T is constant over it), so strokes
    # come from the dominant-axis plane instead (a hard switch: the seam reads as one more stroke boundary)
    nx, ny, nz = b.sep(Nrm)[0], b.sep(Nrm)[1], b.sep(Nrm)[2]
    ax, ay, az = b.math('ABSOLUTE', nx), b.math('ABSOLUTE', ny), b.math('ABSOLUTE', nz)
    isz = b.math('GREATER_THAN', az, b.math('MAXIMUM', ax, ay))
    isx = b.math('MULTIPLY', b.math('GREATER_THAN', ax, ay), b.math('SUBTRACT', 1.0, isz))
    isy = b.math('SUBTRACT', b.math('SUBTRACT', 1.0, isz), isx)
    px, py, pz = b.sep(P)[0], b.sep(P)[1], b.sep(P)[2]
    tu = b.math('ADD', b.math('ADD', b.math('MULTIPLY', isx, py), b.math('MULTIPLY', isy, px)), b.math('MULTIPLY', isz, px))
    tv = b.math('ADD', b.math('ADD', b.math('MULTIPLY', isx, pz), b.math('MULTIPLY', isy, pz)), b.math('MULTIPLY', isz, py))
    uvw = b.vmix(I['Curved'], uv_tan, b.comb(tu, tv))
    at = b.N.new('ShaderNodeAttribute'); at.attribute_name = 'stroke_uv'
    uvw = b.vmix(I['Use Stroke UV'], uvw, at.outputs['Vector'])
    u, v = b.sep(uvw)[0], b.sep(uvw)[1]
    wpx = b.math('MULTIPLY', cd.outputs['View Distance'], b.math('DIVIDE', 36.0 / 1920.0, I['Lens']))
    tile = b.math('DIVIDE', b.math('MULTIPLY', wpx, b.math('MULTIPLY', I['Stroke Px'], FINISH_STROKE_SCALE)), STROKE_LEN_UNITS)
    lev = b.math('LOGARITHM', b.math('MAXIMUM', tile, 1e-4), 2.0)
    l0 = b.math('FLOOR', lev)
    fr = b.math('SUBTRACT', lev, l0)
    s0 = b.math('POWER', 2.0, l0)
    s1 = b.math('MULTIPLY', s0, 2.0)
    wgt = b.maprange(fr, 0.2, 0.8)
    uv0 = b.comb(b.math('DIVIDE', u, s0), b.math('DIVIDE', v, s0))
    # the second octave is offset by a fixed (0.37, 0.61) so the two layers' dabs never coincide
    uv1 = b.comb(b.math('ADD', b.math('DIVIDE', u, s1), 0.37), b.math('ADD', b.math('DIVIDE', v, s1), 0.61))
    im = atlas_image()
    st = b.mix(wgt, b.img(im, uv0), b.img(im, uv1))
    sc = b.sepc(st)
    b.L(sc[0], go.inputs['Value']); b.L(sc[1], go.inputs['Hue']); b.L(sc[2], go.inputs['Bristle'])
    return ng


def env_jitter_group():
    """EnvJitter(Color, Value, Hue, Bristle, Value Jitter, Hue Jitter, Bristle Amount, Tooth) -> Color: value and hue
    jitter inside strokes, bristles, and the screen-fixed canvas tooth (mid and light values only)."""
    import bpy
    ng = bpy.data.node_groups.get('EnvJitter')
    if ng:
        return ng
    ng = bpy.data.node_groups.new('EnvJitter', 'ShaderNodeTree')
    S = 'NodeSocketFloat'
    _sock(ng, 'Color', 'NodeSocketColor', default=(0.5, 0.5, 0.5, 1.0))
    _sock(ng, 'Value', S, 0.5)
    _sock(ng, 'Hue', S, 0.5)
    _sock(ng, 'Bristle', S, 0.5)
    _sock(ng, 'Value Jitter', S, 0.06)
    _sock(ng, 'Hue Jitter', S, 4.0)
    _sock(ng, 'Bristle Amount', S, 0.04)
    _sock(ng, 'Tooth', S, 0.12)
    _sock(ng, 'Color', 'NodeSocketColor', io='OUTPUT')
    b = NB(ng)
    gi = b.N.new('NodeGroupInput'); go = b.N.new('NodeGroupOutput')
    I = gi.outputs
    tc = b.N.new('ShaderNodeTexCoord')
    lum0 = b.N.new('ShaderNodeRGBToBW'); b.L(I['Color'], lum0.inputs[0])
    lk = b.maprange(lum0.outputs[0], 0.04, 0.32)          # 0 in the darks, 1 in the lights
    vjk = b.math('MULTIPLY', I['Value Jitter'], b.math('ADD', JIT_DARK_K, b.math('MULTIPLY', lk, JIT_LIGHT_K - JIT_DARK_K)))
    hjk = b.math('MULTIPLY', I['Hue Jitter'], b.math('ADD', HUE_DARK_K, b.math('MULTIPLY', lk, HUE_LIGHT_K - HUE_DARK_K)))
    vj = b.math('ADD', 1.0, b.math('MULTIPLY', b.math('MULTIPLY', b.math('SUBTRACT', I['Value'], 0.5), 2.0), vjk))
    br = b.math('ADD', 1.0, b.math('MULTIPLY', b.math('MULTIPLY', b.math('SUBTRACT', I['Bristle'], 0.5), 2.0), I['Bristle Amount']))
    col = b.vmath('SCALE', I['Color'], scale=b.math('MULTIPLY', vj, br))
    hsv = b.N.new('ShaderNodeHueSaturation')
    # hue: +-hjk deg, and in the lights a warm push of up to 2 deg (toward orange) on the stroke's lighter half
    warm = b.math('MULTIPLY', b.math('MULTIPLY', lk, b.math('MAXIMUM', b.math('SUBTRACT', I['Value'], 0.5), 0.0)), -4.0 / 360.0)
    hue = b.math('ADD', b.math('ADD', 0.5, b.math('MULTIPLY', b.math('MULTIPLY', b.math('SUBTRACT', I['Hue'], 0.5), 2.0),
                                                  b.math('DIVIDE', hjk, 360.0))), warm)
    b.L(hue, hsv.inputs['Hue']); b.L(col, hsv.inputs['Color'])
    col = hsv.outputs['Color']
    wc = b.sep(tc.outputs['Window'])
    wv = b.comb(b.math('MULTIPLY', wc[0], 1920.0 / 3.0), b.math('MULTIPLY', wc[1], 1080.0 / 3.0), 0.0)
    nz = b.N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '2D'
    nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 1.0
    nz.inputs['Roughness'].default_value = 0.5
    b.L(wv, nz.inputs['Vector'])
    lum = b.N.new('ShaderNodeRGBToBW'); b.L(col, lum.inputs[0])
    tk = b.maprange(lum.outputs[0], 0.08, 0.40)
    tooth = b.math('ADD', 1.0, b.math('MULTIPLY', b.math('MULTIPLY', b.math('SUBTRACT', nz.outputs['Fac'], 0.5), 2.0),
                                      b.math('MULTIPLY', I['Tooth'], tk)))
    b.L(b.vmath('SCALE', col, scale=tooth), go.inputs['Color'])
    return ng


def env_paint_group():
    """EnvPaint(Base Color, ...) -> Color, Stroke, Light. See the module docstring for the rules."""
    import bpy
    ng = bpy.data.node_groups.get('EnvPaint')
    if ng:
        return ng
    ng = bpy.data.node_groups.new('EnvPaint', 'ShaderNodeTree')
    S = 'NodeSocketFloat'
    _sock(ng, 'Base Color', 'NodeSocketColor', default=(0.5, 0.45, 0.5, 1.0))
    _sock(ng, 'Shadow Tint', 'NodeSocketColor', default=(0.50, 0.46, 0.72, 1.0))
    _sock(ng, 'Lit Tint', 'NodeSocketColor', default=(1.12, 0.96, 0.82, 1.0))
    _sock(ng, 'Terminator Color', 'NodeSocketColor', default=(0.95, 0.55, 0.50, 1.0))
    _sock(ng, 'Key Direction', 'NodeSocketVector', default=(-0.71, -0.55, 0.43))
    _sock(ng, 'Light Mul', S, 0.5)
    _sock(ng, 'Light Add', S, 0.5)
    _sock(ng, 'Light Occlusion', S, 1.0, 0.0, 1.0)      # multiplies the lit side's reach (baked shadow, AO)
    _sock(ng, 'Terminator', S, 0.46, 0.0, 1.0)
    _sock(ng, 'Softness', S, 0.07, 0.001, 0.5)
    _sock(ng, 'Terminator Strength', S, 0.35, 0.0, 1.0)
    _sock(ng, 'Break', S, 0.16, 0.0, 1.0)
    _sock(ng, 'Up', 'NodeSocketVector', default=(0.0, 0.0, 1.0))
    _sock(ng, 'Flow From View', S, 0.0, 0.0, 1.0)
    _sock(ng, 'Object Space', S, 0.0, 0.0, 1.0)
    _sock(ng, 'Curved', S, 0.0, 0.0, 1.0)
    _sock(ng, 'Use Stroke UV', S, 0.0, 0.0, 1.0)
    _sock(ng, 'Stroke Px', S, 26.0, 2.0, 400.0)
    _sock(ng, 'Lens', S, 28.0, 5.0, 300.0)
    _sock(ng, 'Value Jitter', S, 0.06, 0.0, 0.5)
    _sock(ng, 'Hue Jitter', S, 4.0, 0.0, 30.0)
    _sock(ng, 'Bristle', S, 0.07, 0.0, 0.3)       # pass 3: 0.04 -> 0.07, strokes read as brushed (review 5.1 ridge)
    _sock(ng, 'Tooth', S, 0.12, 0.0, 0.5)
    _sock(ng, 'Color', 'NodeSocketColor', io='OUTPUT')
    _sock(ng, 'Stroke', S, io='OUTPUT')
    _sock(ng, 'Light', S, io='OUTPUT')
    b = NB(ng)
    gi = b.N.new('NodeGroupInput'); go = b.N.new('NodeGroupOutput')
    I = gi.outputs
    geo = b.N.new('ShaderNodeNewGeometry')
    Nrm = geo.outputs['Normal']
    sg = b.N.new('ShaderNodeGroup'); sg.node_tree = env_strokes_group()
    for k in ('Up', 'Flow From View', 'Object Space', 'Curved', 'Use Stroke UV', 'Stroke Px', 'Lens'):
        b.L(I[k], sg.inputs[k])
    R, G, Bc = sg.outputs['Value'], sg.outputs['Hue'], sg.outputs['Bristle']
    sR = b.math('SUBTRACT', R, 0.5)
    # ---- painted light
    ndl = b.vmath('DOT_PRODUCT', Nrm, b.vmath('NORMALIZE', I['Key Direction']))
    L0 = b.math('ADD', b.math('MULTIPLY', ndl, I['Light Mul']), I['Light Add'])
    L0o = b.math('MULTIPLY', L0, b.math('ADD', 0.35, b.math('MULTIPLY', I['Light Occlusion'], 0.65)))
    Lb = b.math('ADD', L0o, b.math('MULTIPLY', b.math('MULTIPLY', sR, 2.0), I['Break']))
    lo = b.math('SUBTRACT', I['Terminator'], I['Softness'])
    hi = b.math('ADD', I['Terminator'], I['Softness'])
    litf = b.maprange(Lb, lo, hi)
    shadow = b.mix(1.0, I['Base Color'], I['Shadow Tint'], 'MULTIPLY')
    # reflected light: the shadow side lifts 0.85 -> 1.05 toward the terminator
    sh_lift = b.maprange(Lb, 0.0, I['Terminator'], 0.85, 1.05, smooth=False)
    shadow2 = b.vmath('SCALE', shadow, scale=sh_lift)
    lit = b.mix(1.0, I['Base Color'], I['Lit Tint'], 'MULTIPLY')
    lit_rise = b.maprange(Lb, I['Terminator'], 1.0, 0.86, 1.10, smooth=False)
    lit2 = b.vmath('SCALE', lit, scale=lit_rise)
    col = b.mix(litf, shadow2, lit2)
    # the hot edge: a band of terminator colour, gaussian round the terminator
    dz = b.math('DIVIDE', b.math('SUBTRACT', Lb, I['Terminator']), b.math('MULTIPLY', I['Softness'], 1.6))
    band = b.math('EXPONENT', b.math('MULTIPLY', b.math('MULTIPLY', dz, dz), -1.0))
    bandk = b.math('MULTIPLY', band, I['Terminator Strength'])
    term = b.mix(1.0, col, I['Terminator Color'], 'MULTIPLY')
    col = b.mix(bandk, col, term)
    jg = b.N.new('ShaderNodeGroup'); jg.node_tree = env_jitter_group()
    b.L(col, jg.inputs['Color']); b.L(R, jg.inputs['Value']); b.L(G, jg.inputs['Hue']); b.L(Bc, jg.inputs['Bristle'])
    b.L(I['Value Jitter'], jg.inputs['Value Jitter']); b.L(I['Hue Jitter'], jg.inputs['Hue Jitter'])
    b.L(I['Bristle'], jg.inputs['Bristle Amount']); b.L(I['Tooth'], jg.inputs['Tooth'])
    b.L(jg.outputs['Color'], go.inputs['Color'])
    b.L(R, go.inputs['Stroke'])
    b.L(Lb, go.inputs['Light'])
    return ng


def env_paint_sky_group():
    """EnvPaintSky(Color, Strength) -> Color: the atlas in sky space (azimuth along the wind, elevation x 3.2 so the
    strokes lie long and low), value +-5 %, hue +-3 deg, and the same screen tooth as the materials."""
    import bpy
    ng = bpy.data.node_groups.get('EnvPaintSky')
    if ng:
        return ng
    ng = bpy.data.node_groups.new('EnvPaintSky', 'ShaderNodeTree')
    _sock(ng, 'Color', 'NodeSocketColor', default=(0.5, 0.45, 0.6, 1.0))
    # pass 3 (review 5.1): the sky is the boldest texture in every painting: +-10 % value, and strokes 120-200 px
    # along the wind at 28 mm (1.5 tiles per radian: a 1024 px tile spans ~1100 px, a 128/1024 dab ~140 px)
    _sock(ng, 'Value Jitter', 'NodeSocketFloat', 0.10)
    _sock(ng, 'Hue Jitter', 'NodeSocketFloat', 3.5)
    _sock(ng, 'Scale', 'NodeSocketFloat', 1.5)       # tiles per radian of azimuth
    _sock(ng, 'Wind Tilt', 'NodeSocketFloat', 0.10)  # strokes rise 0.1 rad per rad toward the east (KF36's sky)
    _sock(ng, 'Tooth', 'NodeSocketFloat', 0.10)
    _sock(ng, 'Color', 'NodeSocketColor', io='OUTPUT')
    b = NB(ng)
    gi = b.N.new('NodeGroupInput'); go = b.N.new('NodeGroupOutput')
    I = gi.outputs
    tc = b.N.new('ShaderNodeTexCoord')
    d = b.vmath('NORMALIZE', tc.outputs['Generated'])
    x, y, z = b.sep(d)[0], b.sep(d)[1], b.sep(d)[2]
    az = b.math('ARCTAN2', x, y)
    el = b.math('ARCSINE', z)
    el2 = b.math('ADD', el, b.math('MULTIPLY', az, I['Wind Tilt']))
    uv = b.comb(b.math('MULTIPLY', az, I['Scale']), b.math('MULTIPLY', el2, b.math('MULTIPLY', I['Scale'], 3.2)))
    im = atlas_image()
    c0 = b.img(im, uv)
    uv1 = b.comb(b.math('ADD', b.math('MULTIPLY', az, b.math('MULTIPLY', I['Scale'], 0.5)), 0.37),
                 b.math('ADD', b.math('MULTIPLY', el2, b.math('MULTIPLY', I['Scale'], 1.6)), 0.61))
    c1 = b.img(im, uv1)
    st = b.mix(0.35, c0, c1)
    R, G = b.sepc(st)[0], b.sepc(st)[1]
    vj = b.math('ADD', 1.0, b.math('MULTIPLY', b.math('MULTIPLY', b.math('SUBTRACT', R, 0.5), 2.0), I['Value Jitter']))
    col = b.vmath('SCALE', I['Color'], scale=vj)
    hsv = b.N.new('ShaderNodeHueSaturation')
    hue = b.math('ADD', 0.5, b.math('MULTIPLY', b.math('MULTIPLY', b.math('SUBTRACT', G, 0.5), 2.0),
                                    b.math('DIVIDE', I['Hue Jitter'], 360.0)))
    b.L(hue, hsv.inputs['Hue']); b.L(col, hsv.inputs['Color'])
    col = hsv.outputs['Color']
    wc = b.sep(tc.outputs['Window'])
    wv = b.comb(b.math('MULTIPLY', wc[0], 640.0), b.math('MULTIPLY', wc[1], 360.0), 0.0)
    nz = b.N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '2D'
    nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 1.0
    b.L(wv, nz.inputs['Vector'])
    tooth = b.math('ADD', 1.0, b.math('MULTIPLY', b.math('MULTIPLY', b.math('SUBTRACT', nz.outputs['Fac'], 0.5), 2.0), I['Tooth']))
    col = b.vmath('SCALE', col, scale=tooth)
    b.L(col, go.inputs['Color'])
    return ng


# ------------------------------------------------------------------ pass 3: characters in the same paint
CHAR_RIG_DEFAULTS = {
    # the set's own lighting rule (env_common.paint_mat / EnvPaint defaults), used when a scene sets no rig
    'p3_key_dir': (-0.71, -0.55, 0.43), 'p3_lit': (1.12, 0.96, 0.82), 'p3_shadow': (0.50, 0.46, 0.72),
    'p3_term': (0.95, 0.55, 0.50), 'p3_pt_pos': (0.0, 0.0, -100.0), 'p3_pt_col': (0.0, 0.0, 0.0), 'p3_pt_rad': 0.5,
    'p3_rim_dir': (0.6, 0.6, 0.5), 'p3_rim_col': (0.35, 0.25, 0.18), 'p3_lens': 35.0,
}


def set_char_rig(scene, **kw):
    """Scene-level lighting rig read by every CharPaint material (Attribute node, View Layer type, which falls back
    to scene properties): key direction and the set's lit/shadow tints (so characters obey the same painted light as
    the walls behind them), one motivated point source (laptop, lamp, window) and a rim. Units: colours linear,
    pt_rad the distance in metres at which the point source falls to half."""
    d = dict(CHAR_RIG_DEFAULTS)
    d.update({('p3_' + k if not k.startswith('p3_') else k): v for k, v in kw.items()})
    for k, v in d.items():
        scene[k] = tuple(float(x) for x in v) if isinstance(v, (tuple, list)) else float(v)
    scene['p3_rig'] = 1.0


def char_paint_group():
    """CharPaint(Base Color, Stroke Px, Softness, Terminator Strength, Value Jitter, Hue Jitter, AO Distance, AO Amount,
    Point Amount, Rim Amount) -> Color, for an Emission shader. The characters' materials run through EnvPaint itself
    (same atlas, same screen-size rule, same painted terminator, same lilac shadow and peach lit tints), with strokes
    laid along the baked 'stroke_uv' (garment and hair flow, metres) in object space so they stick to the deforming
    mesh; a local AO term stands in for cast shadow (the pre-lit rule casts none); one motivated point source and a
    rim are added as light x albedo. The rig values come from the scene (set_char_rig), so one call relights the whole
    cast to match a set."""
    import bpy
    ng = bpy.data.node_groups.get('CharPaint')
    if ng:
        return ng
    ng = bpy.data.node_groups.new('CharPaint', 'ShaderNodeTree')
    S = 'NodeSocketFloat'
    _sock(ng, 'Base Color', 'NodeSocketColor', default=(0.5, 0.45, 0.5, 1.0))
    _sock(ng, 'Stroke Px', S, 18.0, 2.0, 200.0)
    _sock(ng, 'Softness', S, 0.14, 0.001, 0.5)
    _sock(ng, 'Terminator Strength', S, 0.35, 0.0, 1.0)
    _sock(ng, 'Value Jitter', S, 0.05, 0.0, 0.5)
    _sock(ng, 'Hue Jitter', S, 3.0, 0.0, 30.0)
    _sock(ng, 'AO Distance', S, 0.06, 0.0, 1.0)
    _sock(ng, 'AO Amount', S, 1.0, 0.0, 1.0)
    _sock(ng, 'Point Amount', S, 1.0, 0.0, 4.0)
    _sock(ng, 'Rim Amount', S, 1.0, 0.0, 4.0)
    _sock(ng, 'Color', 'NodeSocketColor', io='OUTPUT')
    b = NB(ng)
    gi = b.N.new('NodeGroupInput'); go = b.N.new('NodeGroupOutput')
    I = gi.outputs

    def rig(name, kind):
        at = b.N.new('ShaderNodeAttribute'); at.attribute_type = 'VIEW_LAYER'; at.attribute_name = name
        return at.outputs['Fac' if kind == 'f' else 'Vector']
    flag = rig('p3_rig', 'f')

    def rv(name):
        dflt = CHAR_RIG_DEFAULTS[name]
        if isinstance(dflt, tuple):
            return b.vmix(flag, dflt, rig(name, 'v'))
        return b.math('ADD', dflt, b.math('MULTIPLY', flag, b.math('SUBTRACT', rig(name, 'f'), dflt)))
    geo = b.N.new('ShaderNodeNewGeometry')
    Nrm = geo.outputs['Normal']
    ao = b.N.new('ShaderNodeAmbientOcclusion'); ao.only_local = False; ao.samples = 8
    b.L(I['AO Distance'], ao.inputs['Distance'])
    aof = b.math('ADD', b.math('SUBTRACT', 1.0, I['AO Amount']), b.math('MULTIPLY', I['AO Amount'], ao.outputs['AO']))
    ep = b.N.new('ShaderNodeGroup'); ep.node_tree = env_paint_group()
    b.L(I['Base Color'], ep.inputs['Base Color'])
    b.L(rv('p3_shadow'), ep.inputs['Shadow Tint']); b.L(rv('p3_lit'), ep.inputs['Lit Tint'])
    b.L(rv('p3_term'), ep.inputs['Terminator Color']); b.L(rv('p3_key_dir'), ep.inputs['Key Direction'])
    b.L(aof, ep.inputs['Light Occlusion'])
    b.L(I['Softness'], ep.inputs['Softness']); b.L(I['Terminator Strength'], ep.inputs['Terminator Strength'])
    b.L(I['Stroke Px'], ep.inputs['Stroke Px']); b.L(rv('p3_lens'), ep.inputs['Lens'])
    b.L(I['Value Jitter'], ep.inputs['Value Jitter']); b.L(I['Hue Jitter'], ep.inputs['Hue Jitter'])
    ep.inputs['Object Space'].default_value = 1.0
    ep.inputs['Use Stroke UV'].default_value = 1.0
    ep.inputs['Break'].default_value = 0.12
    ep.inputs['Bristle'].default_value = 0.02     # people: calmer than walls (close-ups showed sandpaper skin)
    ep.inputs['Tooth'].default_value = 0.03
    # the painted key alone would leave the shadow side too open: darken it by the occlusion a second time (soft)
    col = b.vmath('SCALE', ep.outputs['Color'], scale=b.math('ADD', 0.55, b.math('MULTIPLY', aof, 0.45)))
    strk = b.math('ADD', 0.85, b.math('MULTIPLY', ep.outputs['Stroke'], 0.30))
    # motivated point source (laptop screen, lamp): wrapped N.L, falloff 1 / (1 + (d / r)^2), broken by the strokes
    d = b.vmath('SUBTRACT', rv('p3_pt_pos'), geo.outputs['Position'])
    dist = b.vmath('LENGTH', d)
    ndl = b.math('DIVIDE', b.math('ADD', b.vmath('DOT_PRODUCT', Nrm, b.vmath('NORMALIZE', d)), 0.25), 1.25, clamp=True)
    q = b.math('DIVIDE', dist, rv('p3_pt_rad'))
    fall = b.math('DIVIDE', 1.0, b.math('ADD', 1.0, b.math('MULTIPLY', q, q)))
    k = b.math('MULTIPLY', b.math('MULTIPLY', b.math('MULTIPLY', ndl, fall), strk), b.math('MULTIPLY', I['Point Amount'], aof))
    pt = b.vmath('MULTIPLY', b.vmath('SCALE', I['Base Color'], scale=k), rv('p3_pt_col'))
    # rim: grazing to the view and facing the rim direction
    fres = b.maprange(b.math('SUBTRACT', 1.0, b.math('ABSOLUTE', b.vmath('DOT_PRODUCT', Nrm, geo.outputs['Incoming']))), 0.50, 0.92)
    side = b.math('MAXIMUM', b.vmath('DOT_PRODUCT', Nrm, b.vmath('NORMALIZE', rv('p3_rim_dir'))), 0.0)
    rk = b.math('MULTIPLY', b.math('MULTIPLY', fres, side), b.math('MULTIPLY', I['Rim Amount'], strk))
    rim = b.vmath('SCALE', rv('p3_rim_col'), scale=rk)
    out = b.vmath('ADD', b.vmath('ADD', col, pt), rim)
    b.L(out, go.inputs['Color'])
    return ng


def paint_world(world=None, **kw):
    """insert EnvPaintSky between a world's colour and its Background node"""
    import bpy
    w = world or bpy.context.scene.world
    nt = w.node_tree
    bg = [n for n in nt.nodes if n.type == 'BACKGROUND'][0]
    src = bg.inputs['Color'].links[0].from_socket
    g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = env_paint_sky_group()
    for k, v in kw.items():
        g.inputs[k].default_value = v
    nt.links.new(src, g.inputs['Color'])
    nt.links.new(g.outputs['Color'], bg.inputs['Color'])
    return g


def link_lib():
    """for shots: link (not append) the groups from paint_lib.blend"""
    import bpy
    with bpy.data.libraries.load(LIB, link=True) as (src, dst):
        dst.node_groups = [n for n in src.node_groups if n in ('EnvPaint', 'EnvPaintSky', 'EnvStrokes', 'EnvJitter', 'CharPaint')]
    return {g.name: g for g in dst.node_groups}


def save_lib():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    make_atlas()
    im = atlas_image()
    im.pack()
    g1 = env_paint_group(); g1.use_fake_user = True
    g2 = env_paint_sky_group(); g2.use_fake_user = True
    env_strokes_group().use_fake_user = True
    env_jitter_group().use_fake_user = True
    char_paint_group().use_fake_user = True
    tmp = LIB[:-6] + '_tmp.blend'
    bpy.ops.wm.save_as_mainfile(filepath=tmp, compress=True)
    os.replace(tmp, LIB)     # atomic: the layout worker links this file while we write
    print('saved', LIB, '%.1f MB' % (os.path.getsize(LIB) / 1e6), flush=True)


if __name__ == '__main__':
    save_lib()
