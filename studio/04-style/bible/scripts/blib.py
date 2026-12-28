"""Quadrillion visual development (04-style/bible): the painted-storybook look library.

One shading model, four render rules (the render-rule test chooses one):

  'emit'    Cycles, emission only, flat pre-lit colour (the style frames v1-v3 rule): albedo x a fixed factor, haze.
  'real'    Cycles with real lights: Principled BSDF on the same painted albedo and brushed normals, a key area
            light (the afterglow) and the dusk sky dome as fill, 2 diffuse bounces.
  'eevee'   EEVEE: Diffuse BSDF -> Shader to RGB -> the painted ramp (real light, real shadows, AO), then the
            painted colour model below as emission.
  'paint'   Cycles, the painted colour model evaluated in the shader: the key is an analytic light direction
            (per act), its terminator broken by brushed normals, a painted ramp (shadow colour -> lit colour),
            ray-traced contact occlusion (Cycles AO node, 1.5 m), the sky fill from above, haze; emission output,
            so no light-sampling noise. Cast shadows are added by the real key lamp seen through a Toon BSDF
            ('paint+shadow', a variant) or not at all.
  'toon'    Cycles hybrid: Toon BSDF lit by the real key lamp (real cast shadows) + the painted shadow side as
            emission (the 'paint+shadow' variant).

Everything is deterministic: patterns come from procedural textures in object or world space (they stay on the
surface in motion); any placement offset comes from a fixed hash, never an unseeded random number.
"""
import math
import os
import sys
import time
import numpy as np
import bpy

STUDIO = '/home/claude/q4/wt/studio'
BIBLE = STUDIO+'/04-style/bible'
sys.path.insert(0, STUDIO+'/04-style/scripts')
import sflib  # noqa: E402  (read-only use: NB, lin, new_material, fonts, text_obj)
from sflib import NB, lin, new_material, PAL  # noqa: E402

W, H = 1920, 1080
FLAT_TEX = False      # render-rule test only: constant albedo, no bump (the floor a baked-texture stage approaches)

# ------------------------------------------------------------------ the bible's palette (hex). One meaning per colour
# for characters (shot plan 2.2, unchanged); the stage tones are new (style bible section 4).
BP = dict(
    # characters (unchanged meanings)
    cream='#F3E6C8', cream_light='#FCF3E0', honey='#E8A94A', honey_deep='#8A5A14', warm_white='#FFF4E0',
    ink='#3A2E26', electric='#CFE0F2', arc='#B9772A',
    # act 1-2 dusk light
    key_dusk='#FFDCBC',        # the afterglow key (warm peach), multiplies albedo on lit faces
    fill_dusk='#8E86B0',       # sky fill on up-facing surfaces (cool lavender)
    shadow_dusk='#6B5A78',     # shadow colour (warm mauve, never black), multiplies albedo in shadow
    occl_dusk='#4A3C52',       # contact-occlusion tint
    rim_dusk='#FFC79A',        # silhouette rim from the afterglow
    haze_dusk='#A99CB4',       # atmosphere
    sky_zen='#5F5B86', sky_mid='#8E86AE', sky_low='#C2A9B6', glow_low='#F0BE98', glow_hot='#F7D3AE', sky_east='#6E6789',
    # districts
    brick='#A86C5A', brick_b='#9C6252', mortar='#A88676', slate='#5C5A66', slate_b='#6A6674',
    plaster_cream='#D6C6A8', plaster_ochre='#C4A682', plaster_sage='#A9B298', plaster_rose='#C8A39A',
    tile='#9E6A5A', tile_b='#8C5E50', stone='#C8BCA8', stone_b='#B5A893', stone_joint='#A39684',
    cobble='#7C7280', cobble_b='#6E6574', pave='#9A9196', kerb='#A79D98', asphalt='#5E5862',
    sash='#E6DCC8', frame_green='#4F6A5A', frame_dark='#3E3A40', door_red='#8E3F36',
    glass_dark='#3B3A4C', glass_sky='#8E87AA', curtain='#C9A27A', room_warm='#F4CE98', room_deep='#BE8358',
    foliage='#5E7A56', foliage_lit='#8EA36A', foliage_dark='#3E5446', trunk='#5A4A44',
    metal='#3F3D46', lamp_glow='#FFE2B0',
    # cloud (one design)
    cl_top='#F6E6DA', cl_lit='#F2D3BE', cl_mid='#C9A9B8', cl_shadow='#8E7C9E', cl_under='#4E4058', cl_under_b='#5E4C62',
    cl_seam='#A9773A', cl_rim='#FFE4C2', cl_haze='#B8A8C0',
    # skin, hair, cloth
    skin_a='#E8B996', skin_b='#C98E68', skin_c='#9A6446', skin_d='#F0C8A8',
    hair_dark='#3A2C2A', hair_brown='#6A4630', hair_auburn='#8A4A30', hair_grey='#B8B0AC', hair_black='#262226',
)


def L(h):
    return lin(h)


def _rgb_lin(self, c):
    n = self.node('ShaderNodeRGB')
    n.outputs[0].default_value = tuple(c[:3])+(1.0,)
    return n.outputs[0]


NB.rgb_lin = _rgb_lin


# ------------------------------------------------------------------ scene and render settings
def new_scene(name, engine='CYCLES', w=W, h=H):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0       # no .blend1 backups
    sc = bpy.context.scene
    sc.name = name
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.use_persistent_data = True
    r.dither_intensity = 1.0
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_depth = '8'
    r.film_transparent = False
    r.threads_mode = 'FIXED'
    r.threads = 4
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    sc.display_settings.display_device = 'sRGB'
    set_engine(sc, engine)
    return sc


def set_engine(sc, mode, spp=16, denoise=False):
    r = sc.render
    if mode == 'eevee':
        r.engine = 'BLENDER_EEVEE'
        e = sc.eevee
        e.taa_render_samples = spp
        try:
            e.use_shadows = True
            e.use_raytracing = False
            e.shadow_ray_count = 1
            e.shadow_step_count = 6
        except Exception:
            pass
        return
    r.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = spp
    cy.use_adaptive_sampling = False
    cy.use_denoising = denoise
    cy.denoiser = 'OPENIMAGEDENOISE'
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    real = mode in ('real', 'toon')
    cy.max_bounces = 4 if real else 2
    cy.diffuse_bounces = 2 if mode == 'real' else 0
    cy.glossy_bounces = 1 if mode == 'real' else 0
    cy.transmission_bounces = 0
    cy.volume_bounces = 0
    cy.transparent_max_bounces = 12
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.pixel_filter_type = 'BLACKMAN_HARRIS'
    cy.filter_width = 1.5
    cy.seed = 0
    cy.use_animated_seed = False
    try:
        cy.use_light_tree = True
    except Exception:
        pass


# ------------------------------------------------------------------ the look parameters (one dict per lighting key)
LOOK_DUSK = dict(
    key_dir=(-0.66, -0.66, 0.38),   # toward the afterglow: west, a little south, 20 deg up (painted cheat: high enough
                                    # to model the faces; the afterglow is a broad band, so the terminator is soft)
    key=BP['key_dusk'], key_k=1.10,
    shadow=BP['shadow_dusk'], shadow_k=1.0,
    fill=BP['fill_dusk'], fill_k=0.22,
    occl=BP['occl_dusk'], occl_k=0.32, occl_dist=1.4,
    rim=BP['rim_dusk'], rim_k=0.35,
    haze=BP['haze_dusk'], haze_D=900.0, haze_max=0.85,
    term=(0.40, 0.58),              # painted terminator band on the half-Lambert value
    brush_n=0.32,                   # brushed-normal strength
    brush_t=0.10,                   # brush jitter added to the terminator
)


# round 2 (review-bible-v1 4.1.6): a lighter value key. The shade colour is raised so shaded walls sit near L* 40-48
# and the frame mean near L* 45-50 (v1: 35, read gloomy); the sky fill is stronger, the occlusion lighter.
LOOK_DUSK2 = dict(LOOK_DUSK, shadow='#B8A8C4', fill_k=0.40, occl_k=0.24, key_k=1.12)


# ------------------------------------------------------------------ painted texture fields
def wall_uv(b, co):
    """(along-wall, up) for axis-aligned walls: x+y runs along every wall, z is up"""
    x, y, z = b.sep(co)
    return b.comb(b.add(x, y), z, b.sub(x, y))


def brush_field(b, co, scale=1.0, aniso=(1.0, 1.0, 3.2), seed=0.0, detail=3.0, fine=0.35):
    """the painted 'skin': short directional dabs (0.1-0.35 m at scale 1) as a 0..1 field. Two layers of
    distorted noise, stretched across the stroke direction, so values form short strokes, not round blobs."""
    v = b.vmath('MULTIPLY', co, b.vec((aniso[0]*scale, aniso[1]*scale, aniso[2]*scale)))
    v = b.vmath('ADD', v, b.vec((seed*17.3, seed*5.1, seed*2.7)))
    n = b.node('ShaderNodeTexNoise', noise_dimensions='3D')
    b._set(n.inputs['Vector'], v)
    b._set(n.inputs['Scale'], 3.2)
    b._set(n.inputs['Detail'], detail)
    b._set(n.inputs['Roughness'], 0.55)
    b._set(n.inputs['Distortion'], 0.9)
    f1 = n.outputs['Fac']
    n2 = b.node('ShaderNodeTexNoise', noise_dimensions='3D')
    b._set(n2.inputs['Vector'], v)
    b._set(n2.inputs['Scale'], 9.0)
    b._set(n2.inputs['Detail'], 2.0)
    b._set(n2.inputs['Roughness'], 0.5)
    b._set(n2.inputs['Distortion'], 0.4)
    f2 = n2.outputs['Fac']
    # posterise softly: painted dabs have flat-ish interiors and soft edges
    s1 = b.smooth(0.40, 0.60, f1)
    s2 = b.smooth(0.42, 0.58, f2)
    return b.add(b.mul(s1, 1.0-fine), b.mul(s2, fine))


def grain_field(b, co, scale=40.0):
    """fine surface grain (canvas/plaster tooth), 0..1"""
    n = b.node('ShaderNodeTexNoise', noise_dimensions='3D')
    b._set(n.inputs['Vector'], co)
    b._set(n.inputs['Scale'], scale)
    b._set(n.inputs['Detail'], 1.0)
    b._set(n.inputs['Roughness'], 0.5)
    return n.outputs['Fac']


def vary(b, col, f, amt):
    """col x (1 + amt*(2f-1)): value variation by a 0..1 field"""
    k = b.add(1.0, b.mul(amt, b.sub(b.mul(f, 2.0), 1.0)))
    return b.cscale(col, k)


# ------------------------------------------------------------------ albedo builders: (b, co) -> (colour socket, bump height)
def alb_brick(b, co, p):
    uvw = wall_uv(b, co)
    br = b.node('ShaderNodeTexBrick')
    br.offset = 0.5
    b._set(br.inputs['Vector'], uvw)
    b._set(br.inputs['Color1'], p.get('c1', BP['brick']))
    b._set(br.inputs['Color2'], p.get('c2', BP['brick_b']))
    b._set(br.inputs['Mortar'], p.get('mortar', BP['mortar']))
    b._set(br.inputs['Scale'], 1.0)
    b._set(br.inputs['Mortar Size'], 0.010)
    b._set(br.inputs['Mortar Smooth'], 0.4)
    b._set(br.inputs['Bias'], 0.0)
    b._set(br.inputs['Brick Width'], 0.23)
    b._set(br.inputs['Row Height'], 0.077)
    # painted, not tiled: the coursing shows at about 40 %, carried by large painted dabs of the brick's own colour
    col = b.mix(0.28, b.rgb(p.get('c1', BP['brick'])), br.outputs['Color'])
    bf = brush_field(b, co, scale=p.get('bscale', 0.9), aniso=(1.0, 1.0, 2.6), seed=p.get('seed', 0.0))
    col = vary(b, col, bf, p.get('dab', 0.11))
    mot = b.noise(co, 0.22, detail=2.0)
    col = vary(b, col, mot, 0.08)
    height = b.add(b.mul(br.outputs['Fac'], -0.35), b.mul(bf, 0.65))
    return col, height, bf


def alb_plaster(b, co, p):
    base = b.rgb(p['c'])
    bf = brush_field(b, co, scale=p.get('bscale', 1.2), aniso=(1.0, 1.0, 3.0), seed=p.get('seed', 0.0))
    col = vary(b, base, bf, p.get('dab', 0.09))
    mot = b.noise(co, 0.28, detail=2.0, rough=0.5)
    col = vary(b, col, mot, 0.07)
    # weathering: soft vertical streaks (rain wash under sills and cornices)
    x, y, z = b.sep(co)
    st = b.noise(b.comb(b.mul(b.add(x, y), 2.2), b.mul(z, 0.12), 0.0), 1.0, detail=2.0)
    col = vary(b, col, b.smooth(0.35, 0.75, st), 0.06)
    gr = grain_field(b, co, 55.0)
    col = vary(b, col, gr, 0.028)
    height = b.add(b.mul(bf, 0.7), b.mul(gr, 0.3))
    return col, height, bf


def alb_stone(b, co, p):
    uvw = wall_uv(b, co)
    br = b.node('ShaderNodeTexBrick')
    br.offset = 0.5
    b._set(br.inputs['Vector'], uvw)
    b._set(br.inputs['Color1'], p.get('c1', BP['stone']))
    b._set(br.inputs['Color2'], p.get('c2', BP['stone_b']))
    b._set(br.inputs['Mortar'], p.get('joint', BP['stone_joint']))
    b._set(br.inputs['Scale'], 1.0)
    b._set(br.inputs['Mortar Size'], 0.012)
    b._set(br.inputs['Mortar Smooth'], 0.6)
    b._set(br.inputs['Brick Width'], p.get('bw', 0.9))
    b._set(br.inputs['Row Height'], p.get('rh', 0.42))
    col = b.mix(0.55, b.rgb(p.get('c1', BP['stone'])), br.outputs['Color'])     # coursing shows at 55 %, painted over
    bf = brush_field(b, co, scale=p.get('bscale', 1.0), aniso=(1.0, 1.0, 2.4), seed=p.get('seed', 0.0))
    col = vary(b, col, bf, p.get('dab', 0.08))
    mot = b.noise(co, 0.5, detail=3.0)
    col = vary(b, col, mot, 0.08)
    gr = grain_field(b, co, 60.0)
    col = vary(b, col, gr, 0.03)
    height = b.add(b.mul(br.outputs['Fac'], -0.5), b.mul(bf, 0.5))
    return col, height, bf


def alb_rooftile(b, co, p):
    """clay tile / slate courses running along x+y, rows up the slope (z)"""
    uvw = wall_uv(b, co)
    br = b.node('ShaderNodeTexBrick')
    br.offset = 0.5
    b._set(br.inputs['Vector'], uvw)
    b._set(br.inputs['Color1'], p.get('c1', BP['tile']))
    b._set(br.inputs['Color2'], p.get('c2', BP['tile_b']))
    b._set(br.inputs['Mortar'], p.get('m', '#6E4038'))
    b._set(br.inputs['Mortar Size'], 0.02)
    b._set(br.inputs['Mortar Smooth'], 0.8)
    b._set(br.inputs['Brick Width'], p.get('bw', 0.32))
    b._set(br.inputs['Row Height'], p.get('rh', 0.16))
    col = br.outputs['Color']
    bf = brush_field(b, co, scale=0.9, aniso=(1.0, 1.0, 2.0), seed=p.get('seed', 3.0))
    col = vary(b, col, bf, 0.10)
    col = vary(b, col, b.noise(co, 0.25, detail=2.0), 0.12)
    return col, b.mul(br.outputs['Fac'], -0.5), bf


def alb_cobble(b, co, p):
    vo = b.node('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE')
    b._set(vo.inputs['Vector'], co)
    b._set(vo.inputs['Scale'], p.get('scale', 6.0))
    edge = b.smooth(0.0, 0.16, vo.outputs['Distance'])
    col = b.mix(b.add(0.35, b.mul(0.65, edge)), b.rgb(p.get('joint', '#5A5260')), b.rgb(p.get('c', BP['cobble'])))
    bf = brush_field(b, co, scale=0.8, aniso=(1.0, 1.0, 1.0), seed=p.get('seed', 5.0))
    col = vary(b, col, bf, 0.10)
    col = vary(b, col, b.noise(co, 0.4, detail=2.0), 0.10)
    return col, b.mul(edge, 0.8), bf


def alb_plain(b, co, p):
    base = b.rgb(p['c'])
    bf = brush_field(b, co, scale=p.get('bscale', 2.0), aniso=p.get('aniso', (1.0, 1.0, 2.5)), seed=p.get('seed', 0.0))
    col = vary(b, base, bf, p.get('dab', 0.08))
    gr = grain_field(b, co, p.get('grain_scale', 70.0))
    col = vary(b, col, gr, p.get('grain', 0.04))
    return col, b.mul(bf, 1.0), bf


def alb_cloth(b, co, p):
    """woven cloth: fine weave + 2-3 soft fold shapes (stretched low-frequency noise, never regular stripes) + dabs"""
    base = b.rgb(p['c'])
    x, y, z = b.sep(co)
    fn = b.noise(b.comb(b.mul(x, 1.0), b.mul(y, 1.0), b.mul(z, 0.35)), p.get('fold_scale', 4.0), detail=1.0, rough=0.4)
    fold = b.smooth(0.42, 0.62, fn)
    col = vary(b, base, fold, p.get('fold', 0.10))
    weave = b.node('ShaderNodeTexChecker')
    b._set(weave.inputs['Vector'], co)
    b._set(weave.inputs['Scale'], 260.0)
    b._set(weave.inputs['Color1'], (1, 1, 1, 1))
    b._set(weave.inputs['Color2'], (0, 0, 0, 1))
    col = vary(b, col, weave.outputs['Fac'], 0.03)
    bf = brush_field(b, co, scale=6.0, aniso=(1.0, 1.0, 2.0), seed=p.get('seed', 0.0))
    col = vary(b, col, bf, 0.06)
    return col, b.add(b.mul(fold, 0.6), b.mul(bf, 0.4)), bf


def alb_hair(b, co, p):
    """hair masses with strand grooves (bands along the flow direction)"""
    base = b.rgb(p['c'])
    wv = b.node('ShaderNodeTexWave', wave_type='BANDS', bands_direction=p.get('dir', 'X'))
    b._set(wv.inputs['Vector'], co)
    b._set(wv.inputs['Scale'], p.get('groove', 22.0)*0.5)
    b._set(wv.inputs['Distortion'], 7.0)
    b._set(wv.inputs['Detail'], 2.0)
    g = wv.outputs['Fac']
    col = vary(b, base, g, 0.07)
    bf = brush_field(b, co, scale=8.0, aniso=(1.0, 1.0, 3.0), seed=p.get('seed', 0.0))
    col = vary(b, col, bf, 0.08)
    return col, b.mul(g, 1.0), bf


def alb_skin(b, co, p):
    base = b.rgb(p['c'])
    bf = brush_field(b, co, scale=10.0, aniso=(1.0, 1.0, 1.4), seed=p.get('seed', 0.0))
    col = vary(b, base, bf, 0.04)
    return col, b.mul(bf, 0.3), bf


ALB = dict(brick=alb_brick, plaster=alb_plaster, stone=alb_stone, tile=alb_rooftile, cobble=alb_cobble, plain=alb_plain,
           cloth=alb_cloth, hair=alb_hair, skin=alb_skin)


def alb_cloth2(b, co, p):
    """round 2 cloth (review-bible-v1 4.4.3): a flat dyed colour, broad painted fold values (the folds themselves are
    in the geometry), a few soft dabs; no weave, fine grain under 2 %, low bump (no fuzz)"""
    base = b.rgb(p['c'])
    x, y, z = b.sep(co)
    fn = b.noise(b.comb(b.mul(x, 1.0), b.mul(y, 1.0), b.mul(z, 0.5)), p.get('fold_scale', 2.2), detail=0.0, rough=0.4)
    col = vary(b, base, b.smooth(0.40, 0.65, fn), p.get('fold', 0.05))
    bf = brush_field(b, co, scale=p.get('bscale', 3.0), aniso=(1.0, 1.0, 2.0), seed=p.get('seed', 0.0), detail=1.0, fine=0.0)
    col = vary(b, col, bf, p.get('dab', 0.035))
    return col, b.mul(bf, 0.3), bf


def alb_hair2(b, co, p):
    """round 2 hair (review-bible-v1 4.4.1): one smooth painted mass, a soft sheen band across the crown (lighter,
    warmer, broken by the lock shapes), no strand grooves at any distance"""
    base = b.rgb(p['c'])
    x, y, z = b.sep(co)
    zc = p.get('sheen_z', 1.5)
    w = p.get('sheen_w', 0.035)
    band = b.mul(b.smooth(zc-2*w, zc-w*0.3, z), b.sub(1.0, b.smooth(zc+w*0.3, zc+2*w, z)))
    lk = b.noise(b.comb(b.mul(x, 1.0), b.mul(y, 1.0), b.mul(z, 0.3)), p.get('lock_scale', 9.0), detail=0.0, rough=0.4)
    band = b.mul(band, b.smooth(0.30, 0.60, lk))
    col = b.mix(b.mul(band, p.get('sheen', 0.45)), base, b.rgb(p.get('sheen_c', '#C8A890')))
    bf = brush_field(b, co, scale=p.get('bscale', 6.0), aniso=(1.0, 1.0, 2.6), seed=p.get('seed', 0.0), detail=1.0, fine=0.0)
    col = vary(b, col, bf, 0.04)
    return col, b.mul(bf, 0.2), bf


ALB.update(cloth2=alb_cloth2, hair2=alb_hair2)


_TI = [None]


def _test_image():
    if _TI[0] is None:
        rng = np.random.default_rng(0)          # seeded: a fixed test pattern for the timing stand-in only
        a = rng.random((2048, 2048, 4)).astype(np.float32)
        img = bpy.data.images.new('timing_2k', 2048, 2048, alpha=True, float_buffer=False)
        img.pixels.foreach_set(a.ravel())
        img.pack()
        _TI[0] = img
    return _TI[0]


# ------------------------------------------------------------------ the painted material
def painted(name, kind, p, mode, look=LOOK_DUSK, emit_add=None, rough=0.85):
    """one material in one of the render rules. p: albedo params (+ 'space': 'OBJECT'|'WORLD', 'bump': strength).
    emit_add: optional (b -> colour socket) added on top (lit windows, honey seams)."""
    m, b = new_material(name)
    tc = b.node('ShaderNodeTexCoord')
    co = tc.outputs['Object'] if p.get('space', 'WORLD') == 'OBJECT' else b.geo().outputs['Position']
    if p.get('space') == 'OBJECT' and p.get('oscale'):
        co = b.vmath('SCALE', co, scale=p['oscale'])
    if FLAT_TEX == 'image':
        # timing stand-in for a baked stage: albedo and height as 2k image lookups (box projection), as the asset
        # stage will bake them from these procedural materials
        im = b.node('ShaderNodeTexImage', projection='BOX', interpolation='Linear')
        im.image = _test_image()
        b._set(im.inputs['Vector'], b.vmath('SCALE', co, scale=0.25))
        col = b.cmul(b.rgb(p.get('c', p.get('c1', '#A09080'))), b.cadd(b.cscale(im.outputs['Color'], 0.2), b.rgb_lin((0.9, 0.9, 0.9))))
        ih = b.node('ShaderNodeTexImage', projection='BOX', interpolation='Linear')
        ih.image = _test_image()
        b._set(ih.inputs['Vector'], b.vmath('SCALE', co, scale=1.3))
        height = ih.outputs['Alpha']
        bf = ih.outputs['Alpha']
    elif FLAT_TEX:
        base = p.get('c', p.get('c1', '#A09080'))
        col, height, bf = b.rgb(base), 0.0, 0.5
    else:
        col, height, bf = ALB[kind](b, co, p)
    bump = b.node('ShaderNodeBump')
    b._set(bump.inputs['Strength'], p.get('bump', look['brush_n']))
    b._set(bump.inputs['Distance'], p.get('bump_d', 0.02))
    b._set(bump.inputs['Height'], height)
    N = bump.outputs['Normal']
    geo = b.geo()

    if mode == 'emit':
        # the v3 rule: pre-lit flat colour (albedo x 0.78, a little sky from above), haze
        up = b.clamp01(b.add(0.5, b.mul(0.5, b.sep(geo.outputs['Normal'])[2])))
        c = b.cscale(col, b.add(0.70, b.mul(0.12, up)))
        c = haze(b, c, look)
        if emit_add:
            c = b.cadd(c, emit_add(b))
        b.out_emission(c)
        return m

    if mode == 'real':
        pr = b.node('ShaderNodeBsdfPrincipled')
        b._set(pr.inputs['Base Color'], col)
        b._set(pr.inputs['Roughness'], rough)
        b.nt.links.new(N, pr.inputs['Normal'])
        sh = pr.outputs[0]
        if emit_add:
            em = b.node('ShaderNodeEmission')
            b._set(em.inputs['Color'], emit_add(b))
            ad = b.node('ShaderNodeAddShader')
            b.nt.links.new(sh, ad.inputs[0]); b.nt.links.new(em.outputs[0], ad.inputs[1])
            sh = ad.outputs[0]
        o = b.node('ShaderNodeOutputMaterial', target='ALL')
        b.nt.links.new(sh, o.inputs['Surface'])
        return m

    # ---- painted colour model ('paint', 'toon', 'eevee')
    Lk = b.vmath('NORMALIZE', b.vec(look['key_dir']))
    if mode == 'eevee':
        # real light through Shader to RGB: sun strength pi -> white diffuse facing it = 1
        df = b.node('ShaderNodeBsdfDiffuse')
        b._set(df.inputs['Color'], (1, 1, 1, 1))
        b.nt.links.new(N, df.inputs['Normal'])
        s2r = b.node('ShaderNodeShaderToRGB')
        b.nt.links.new(df.outputs[0], s2r.inputs[0])
        lv = b.node('ShaderNodeRGBToBW')
        b.nt.links.new(s2r.outputs['Color'], lv.inputs[0])
        lam = b.clamp01(lv.outputs[0])
        half = b.add(0.0, lam)       # direct light 0..1 (shadowed = 0)
        t0, t1 = 0.06, 0.30
    else:
        lam = b.dot(N, Lk)
        half = b.add(0.5, b.mul(0.5, lam))
        t0, t1 = look['term']
    jit = b.mul(p.get('brush_t', look['brush_t']), b.sub(bf, 0.5))
    k = b.smooth(t0, t1, b.add(half, jit))
    if look.get('keyvis') and mode == 'paint':
        kv = b.attr('keyvis', look.get('keyvis_kind', 'GEOMETRY')).outputs['Fac']
        # painted cast shadow: soft, a little brush breakup at its edge
        kv = b.smooth(0.15, 0.85, b.add(kv, b.mul(0.25, b.sub(bf, 0.5))))
        k = b.mul(k, kv)
    up = b.clamp01(b.add(0.5, b.mul(0.5, b.sep(N)[2])))
    shade = b.cmul(col, b.rgb(look['shadow']))
    shade = b.cadd(shade, b.cscale(b.cmul(col, b.rgb(look['fill'])), b.mul(look['fill_k'], up)))
    kc = look['key']
    if p.get('key_desat'):
        kl = np.array(L(kc)[:3]); g = float(0.2126*kl[0]+0.7152*kl[1]+0.0722*kl[2])
        kl = kl*(1.0-p['key_desat']) + g*p['key_desat']
        lit = b.cscale(b.cmul(col, b.rgb_lin(tuple(kl))), look['key_k'])
    else:
        lit = b.cscale(b.cmul(col, b.rgb(kc)), look['key_k'])
    if mode == 'toon':
        c_sh = shade
    else:
        c_sh = b.mix(k, shade, lit)
    # contact occlusion (ray traced, 1.4 m): tinted toward the occlusion colour
    if look.get('ao_samples', 8) > 0:
        ao = b.node('ShaderNodeAmbientOcclusion')
        ao.samples = look.get('ao_samples', 8)
        b._set(ao.inputs['Distance'], look['occl_dist'])
        b.nt.links.new(N, ao.inputs['Normal'])
        aov = ao.outputs['AO']
    elif look.get('aovis'):
        aov = b.attr('aovis', 'GEOMETRY').outputs['Fac']
    else:
        aov = 1.0
    occ = b.mul(b.sub(1.0, aov), look['occl_k'])
    c_sh = b.mix(occ, c_sh, b.cmul(c_sh, b.rgb(look['occl'])))
    # rim: silhouettes facing away from the key catch the afterglow
    I = geo.outputs['Incoming']
    facing = b.math('ABSOLUTE', b.dot(geo.outputs['Normal'], I))
    back = b.clamp01(b.mul(b.dot(I, Lk), -1.0))
    rim = b.mul(b.smooth(0.55, 0.95, b.sub(1.0, facing)), back)
    c_sh = b.cadd(c_sh, b.cscale(b.rgb(look['rim']), b.mul(rim, look['rim_k']*p.get('rim', 1.0))))
    c_sh = haze(b, c_sh, look)
    if emit_add:
        c_sh = b.cadd(c_sh, emit_add(b))
    em = b.node('ShaderNodeEmission')
    b._set(em.inputs['Color'], c_sh)
    sh = em.outputs[0]
    if mode == 'toon':
        # real key lamp through a Toon BSDF: lit side and real cast shadows (strength set so white = key colour)
        tb = b.node('ShaderNodeBsdfToon', component='DIFFUSE')
        kd = np.array(L(look['key'])[:3])*look['key_k'] - np.array(L(look['shadow'])[:3])
        lit_t = b.cmul(col, b.rgb_lin(tuple(np.clip(kd, 0, None))))
        lit_t = b.mix(occ, lit_t, b.cmul(lit_t, b.rgb(look['occl'])))
        b._set(tb.inputs['Color'], lit_t)
        b._set(tb.inputs['Size'], 0.62)
        b._set(tb.inputs['Smooth'], 0.10)
        b.nt.links.new(N, tb.inputs['Normal'])
        ad = b.node('ShaderNodeAddShader')
        b.nt.links.new(sh, ad.inputs[0]); b.nt.links.new(tb.outputs[0], ad.inputs[1])
        sh = ad.outputs[0]
    o = b.node('ShaderNodeOutputMaterial', target='ALL')
    b.nt.links.new(sh, o.inputs['Surface'])
    return m


def mat_water(name, mode, look=None, near='#4A4660', far='#D9B6A2', mid='#8E86AE'):
    """painted dusk water: the sky's colours by view angle (grazing = the afterglow), soft horizontal ripple dabs that
    break the reflection into strokes, darker toward the camera"""
    look = look or LOOK_DUSK
    m, b = new_material(name)
    geo = b.geo()
    co = geo.outputs['Position']
    I = geo.outputs['Incoming']
    graze = b.sub(1.0, b.clamp01(b.sep(I)[2]))
    x, y, z = b.sep(co)
    rip = b.noise(b.comb(b.mul(x, 0.25), b.mul(y, 2.2), 0.0), 1.0, detail=3.0, rough=0.6)
    rip2 = b.noise(b.comb(b.mul(x, 0.08), b.mul(y, 0.7), 3.0), 1.0, detail=2.0)
    g = b.add(graze, b.mul(0.18, b.sub(rip, 0.5)))
    rn = b.node('ShaderNodeValToRGB')
    cr = rn.color_ramp
    cr.elements[0].position = 0.80; cr.elements[0].color = L(near)
    cr.elements[1].position = 0.995; cr.elements[1].color = L(far)
    e = cr.elements.new(0.95); e.color = L(mid)
    b._set(rn.inputs['Fac'], g)
    col = rn.outputs['Color']
    col = vary(b, col, b.smooth(0.45, 0.6, rip2), 0.10)
    col = haze(b, col, look)
    if mode == 'real':
        pr = b.node('ShaderNodeBsdfPrincipled')
        b._set(pr.inputs['Base Color'], b.rgb('#3A3A4A'))
        b._set(pr.inputs['Roughness'], 0.12)
        o = b.node('ShaderNodeOutputMaterial', target='ALL')
        b.nt.links.new(pr.outputs[0], o.inputs['Surface'])
        return m
    b.out_emission(col)
    return m


def haze(b, c, look):
    d = b.camdist()
    f = b.mul(b.sub(1.0, b.math('EXPONENT', b.math('DIVIDE', b.mul(d, -1.0), look['haze_D']))), look['haze_max'])
    return b.mix(f, c, b.rgb(look['haze']))


def mat_emit(name, col, strength=1.0, alpha=None):
    m, b = new_material(name)
    b.out_emission(col if not isinstance(col, str) else col, alpha=alpha, strength=strength)
    return m


# ------------------------------------------------------------------ the sky
def sky_world(stops_west, stops_east, name='sky_dusk', light_k=0.0, west=(-1.0, -0.3), wisps=True):
    """background by elevation (deg) blended by azimuth between a west (afterglow) ramp and an east ramp.
    light_k > 0 lets the sky light the scene ('real' rule); for the emission rules it is camera-only."""
    w = bpy.data.worlds.new(name)
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    b = NB(nt)
    tc = b.node('ShaderNodeTexCoord')
    D = b.vmath('NORMALIZE', tc.outputs['Generated'])
    x, y, z = b.sep(D)
    el = b.mul(b.math('ARCSINE', b.math('MINIMUM', b.math('MAXIMUM', z, -1.0), 1.0)), 57.29578)
    wv = np.array(west, float); wv = wv/np.linalg.norm(wv)
    azd = b.add(b.mul(x, float(wv[0])), b.mul(y, float(wv[1])))       # cos of angle to west
    fw = b.smooth(-0.2, 0.95, azd)

    def ramp(stops):
        e0, e1 = stops[0][0], stops[-1][0]
        f = b.maprange(el, e0, e1, 0.0, 1.0)
        rn = b.node('ShaderNodeValToRGB')
        cr = rn.color_ramp
        cr.interpolation = 'EASE'
        while len(cr.elements) > 1:
            cr.elements.remove(cr.elements[-1])
        cr.elements[0].position = 0.0
        cr.elements[0].color = L(stops[0][1])+(1.0,) if len(L(stops[0][1])) == 3 else L(stops[0][1])
        for e, h in stops[1:]:
            el_ = cr.elements.new((e-e0)/(e1-e0))
            c = L(h)
            el_.color = tuple(c[:3])+(1.0,)
        b._set(rn.inputs['Fac'], f)
        return rn.outputs['Color']
    c = b.mix(fw, ramp(stops_east), ramp(stops_west))
    if wisps:
        # a few long painted stratus streaks between 3 and 28 deg (quiet: +-5 % value), fixed in direction space
        az = b.math('ARCTAN2', y, x)
        wv_ = b.noise(b.comb(b.mul(az, 2.2), b.mul(el, 0.55), 0.0), 1.0, detail=3.0, rough=0.55)
        band = b.mul(b.smooth(2.0, 8.0, el), b.sub(1.0, b.smooth(16.0, 30.0, el)))
        st = b.mul(b.smooth(0.52, 0.70, wv_), band)
        c = b.mix(b.mul(st, 0.5), c, b.cscale(c, 1.12))
    bg = b.node('ShaderNodeBackground')
    b._set(bg.inputs['Color'], c)
    b._set(bg.inputs['Strength'], 1.0)
    out = bg.outputs[0]
    if light_k != 1.0:
        lp = b.node('ShaderNodeLightPath')
        bg2 = b.node('ShaderNodeBackground')
        b._set(bg2.inputs['Color'], c)
        b._set(bg2.inputs['Strength'], light_k)
        mx = b.node('ShaderNodeMixShader')
        b.nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
        b.nt.links.new(bg2.outputs[0], mx.inputs[1])
        b.nt.links.new(bg.outputs[0], mx.inputs[2])
        out = mx.outputs[0]
    o = b.node('ShaderNodeOutputWorld')
    b.nt.links.new(out, o.inputs['Surface'])
    return w


SKY_DUSK_W = [(-5, '#8C7C92'), (0, BP['glow_hot']), (3, BP['glow_low']), (9, BP['sky_low']), (22, BP['sky_mid']), (60, BP['sky_zen'])]
SKY_DUSK_E = [(-5, '#6A6080'), (0, '#BCA8B8'), (7, '#A898B4'), (20, '#8C84AC'), (45, '#6E6894'), (75, BP['sky_zen'])]


def key_lamp(look, strength=3.2, angle_deg=12.0, name='key'):
    """the afterglow key as a sun lamp ('real', 'toon', 'eevee')"""
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = strength
    ld.angle = math.radians(angle_deg)
    c = L(look['key'])
    ld.color = c[:3]
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    d = np.array(look['key_dir'], float); d /= np.linalg.norm(d)
    from mathutils import Vector
    ob.rotation_euler = Vector((-d[0], -d[1], -d[2])).to_track_quat('-Z', 'Y').to_euler()
    return ob


# ------------------------------------------------------------------ mesh helpers
def mesh_from(name, verts, faces, mat=None, smooth=True, coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate(clean_customdata=False)
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if mat is not None:
        me.materials.append(mat)
    return ob


def hsh(*k):
    """deterministic 0..1 hash (no unseeded randomness anywhere)"""
    x = 0
    for v in k:
        x = (x*1000003) ^ int(round(v*1000)) & 0xFFFFFFFF
    x = (x ^ (x >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((x ^ (x >> 16)) & 0xFFFF)/65535.0


def camera(loc, look_at, focal=28.0, name='cam', sensor=36.0, shift=(0.0, 0.0)):
    from mathutils import Vector
    cd = bpy.data.cameras.new(name)
    cd.lens = focal
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = sensor
    cd.clip_start = 0.05
    cd.clip_end = 1.0e5
    cd.shift_x, cd.shift_y = shift
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(look_at) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = ob
    return ob


LAST_CPU = [None]


def render(path, label='', twice=True):
    """render, timed cold and (with persistent data) warm; returns (cold, warm) seconds"""
    import resource
    sc = bpy.context.scene
    sc.render.filepath = path
    t0 = time.time()
    c0 = resource.getrusage(resource.RUSAGE_SELF)
    bpy.ops.render.render(write_still=True)
    cold = time.time()-t0
    c1 = resource.getrusage(resource.RUSAGE_SELF)
    cpu = (c1.ru_utime-c0.ru_utime)+(c1.ru_stime-c0.ru_stime)
    print(f'CPU {label} {cpu:.2f} cpu-s = {cpu/4:.2f} s on 4 quiet cores; load {os.getloadavg()[0]:.2f}', flush=True)
    LAST_CPU[0] = cpu/4
    warm = None
    if twice:
        t0 = time.time()
        c0 = resource.getrusage(resource.RUSAGE_SELF)
        bpy.ops.render.render(write_still=True)
        warm = time.time()-t0
        c1 = resource.getrusage(resource.RUSAGE_SELF)
        cpu = (c1.ru_utime-c0.ru_utime)+(c1.ru_stime-c0.ru_stime)
        print(f'CPUWARM {label} {cpu:.2f} cpu-s = {cpu/4:.2f} s on 4 quiet cores; load {os.getloadavg()[0]:.2f}', flush=True)
        LAST_CPU[0] = cpu/4
    print(f'RENDER {label} {path} cold {cold:.2f} warm {warm if warm is None else round(warm, 2)}', flush=True)
    return cold, warm


def save_blend(path):
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    if os.path.exists(path+'1'):
        os.remove(path+'1')
