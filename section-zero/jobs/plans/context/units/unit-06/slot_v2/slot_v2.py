# Unit 6 B059.1/B060 slot machine v2 (Hadi 14:56: real classic reel slot machine, front faces camera,
# grey body, three reels with different white raised words, lever pull spins and lands three new words).
# Blender 4.2 Cycles. usage:
#   blender -b --disable-autoexec --python slot_v2.py -- OUTDIR MODE [W H SAMPLES]
#   MODE: still1|still2|still3|close3|anim|blend
# iter8 (Ravi 18:10 decisions): B060 push-in close-up frame_4 for 390px legibility; deep chrome bezel, recessed reels,
# HDRI + strip-light chrome highlights, 1:1.7 cabinet, yaw 0 so the front stays square to the lens (payline level) while the
# off-axis view shows the side face, round chrome hub, contact shadow, glass with depth, lever pulls forward/down.
import bpy, math, sys, random, json, os
from mathutils import Vector, Matrix, Euler

# SPEED (SLOT-SCENE-CACHE-1950, measured 2026-12-14): building the scene costs ~4 s; the slow part was Cycles
#   "Initializing" (~46 s at 480x270x8) = motion blur re-evaluating the whole depsgraph at 7 motion steps per object.
#   Stills where nothing moves inside the shutter (rest f1, landed f72, close-ups) now render with motion blur OFF
#   automatically (pixel-identical: mean diff 0.0007/255); moving frames (spin, anim) keep it. SLOT_MBLUR=0/1 forces.
#   Bevel/boolean modifiers are baked once before rendering (SLOT_BAKE=0 disables). See README_CACHE.md.
argv = sys.argv[sys.argv.index('--') + 1:]
OUT, MODE = argv[0], argv[1]
RW = int(argv[2]) if len(argv) > 2 else 1920
RH = int(argv[3]) if len(argv) > 3 else 1080
SPP = int(argv[4]) if len(argv) > 4 else 96
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else OUT
PAL = json.load(open(os.path.join(os.path.dirname(HERE), 'palette_v5.json')))
FONT = '/usr/share/fonts/truetype/noto/NotoSans-ExtraCondensedBold.ttf'   # iter7: condensed so 'time aboard' fits one line at the common size

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
font = bpy.data.fonts.load(FONT)

# ---------------- materials ----------------
def principled(name, col, rough=0.4, metal=0.0, coat=0.0, emit=0.0, ecol=None, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.08
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = (*(ecol or col), 1)
        b.inputs['Emission Strength'].default_value = emit
    return m

def brushed(name, col, rough=0.3, metal=1.0, scale=(1, 60, 60)):
    """metal with anisotropic-looking brushed streaks (noise stretched along X drives roughness)"""
    m = principled(name, col, rough, metal); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 8; nz.inputs['Detail'].default_value = 6
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.6; mr.inputs['To Max'].default_value = rough * 1.4
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m

def glass_mat():
    m = bpy.data.materials.new('glass'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.92, 0.95, 0.97, 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.05
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = 0.012
    nt.links.new(lw.outputs['Fresnel'], ad.inputs[0]); nt.links.new(ad.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


def fluted(name, col, ecol, strength, rough=0.08, bands=55.0):
    """iter6: fluted (ribbed) backlit glass like vintage award/belly glass, not a flat colour card."""
    m = principled(name, col, rough=rough, coat=1.0, emit=strength, ecol=ecol)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = bands
    wv.inputs['Distortion'].default_value = 0.0
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = strength * 0.35; mr.inputs['To Max'].default_value = strength
    gz = nt.nodes.new('ShaderNodeMapRange'); gz.inputs['From Min'].default_value = -0.5; gz.inputs['From Max'].default_value = 0.5
    gz.inputs['To Min'].default_value = 1.0; gz.inputs['To Max'].default_value = 0.45
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(tc.outputs['Generated'], wv.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector']); nt.links.new(sep.outputs['Z'], gz.inputs['Value'])
    nt.links.new(mr.outputs['Result'], mul.inputs[0]); nt.links.new(gz.outputs['Result'], mul.inputs[1])
    nt.links.new(mul.outputs[0], b.inputs['Emission Strength'])
    return m

def smoked(name, tint=(0.011, 0.011, 0.011), ecol=(0.60, 0.59, 0.57), edge=0.9, band=0.06):  # SLOT-PALETTE-U06: neutral smoked glass, no blue screen
    """iter7 (Ravi decision, no-extra-labels rule): dark recessed smoked glass. Mirror-glossy dark base reflects the studio;
    a faint edge light runs round the inside of the frame and a soft vertical falloff gives depth. No text, no artwork."""
    m = principled(name, tint, rough=0.05, coat=0.35, spec=0.35)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value = (*ecol, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    def edge_dist(out):   # min(v, 1-v)
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        nt.links.new(out, inv.inputs[1])
        mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'
        nt.links.new(out, mn.inputs[0]); nt.links.new(inv.outputs[0], mn.inputs[1]); return mn.outputs[0]
    ex = edge_dist(sp.outputs['X']); ez = edge_dist(sp.outputs['Z'])
    sx = nt.nodes.new('ShaderNodeMath'); sx.operation = 'MULTIPLY'; sx.inputs[1].default_value = 3.0   # panels are ~3x wider than tall
    nt.links.new(ex, sx.inputs[0])
    mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'
    nt.links.new(sx.outputs[0], mn.inputs[0]); nt.links.new(ez, mn.inputs[1])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = band
    mr.inputs['To Min'].default_value = edge; mr.inputs['To Max'].default_value = 0.0
    nt.links.new(mn.outputs[0], mr.inputs['Value'])
    gz = nt.nodes.new('ShaderNodeMapRange'); gz.inputs['To Min'].default_value = 0.0; gz.inputs['To Max'].default_value = 0.05
    nt.links.new(sp.outputs['Z'], gz.inputs['Value'])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'
    nt.links.new(mr.outputs['Result'], ad.inputs[0]); nt.links.new(gz.outputs['Result'], ad.inputs[1])
    nt.links.new(ad.outputs[0], b.inputs['Emission Strength'])
    return m

CHROME = principled('chrome', (0.68, 0.68, 0.68), rough=0.09, metal=1.0)  # SLOT-PALETTE-U06-R PALETTE-FIX-chrome-dark-bands-side-lift: neutral chrome, dark bands come from studio ramp below
SATIN = brushed('satin', (0.48, 0.48, 0.48), rough=0.26)  # SLOT-PALETTE-U06  # SLOT-PALETTE-U06: neutral satin
BODY = principled('body', (0.21, 0.21, 0.21), rough=0.34, metal=0.88, coat=0.5, emit=0.020, ecol=(0.50, 0.50, 0.50))  # SLOT-PALETTE-U06-R: top to mid light-grey; faint neutral lift so right side reads dark grey, not black  # SLOT-PALETTE-U06: neutral low-sat grey   # brushed/polished grey metal (iter5: reviewer said painted grey read as plastic)
BODY_LT = principled('body_lt', (0.13, 0.13, 0.13), rough=0.38, metal=0.88, coat=0.4, emit=0.014, ecol=(0.50, 0.50, 0.50))  # SLOT-PALETTE-U06
GRAPH = principled('graphite', (0.038, 0.038, 0.038), rough=0.45, metal=0.3)  # SLOT-PALETTE-U06
CAV = principled('cavity', (0.012, 0.012, 0.014), rough=0.7)
REEL = principled('reel', (0.026, 0.026, 0.026), rough=0.55, metal=0.0, coat=0.15)  # SLOT-PALETTE-U06-R: deliberately dark drums, not washed mid-grey  # SLOT-PALETTE-U06
REELRIM = principled('reelrim', (0.050, 0.050, 0.050), rough=0.35, metal=0.6)  # SLOT-PALETTE-U06
WORD = principled('word', (0.95, 0.95, 0.95), rough=0.3, emit=0.9, ecol=(1, 1, 1))
KNOB = principled('knob', (0.42, 0.012, 0.014), rough=0.10, coat=1.0, spec=0.7)   # iter8: glossy red ball like ref4
GLASS = glass_mat()
def smoke_glass():
    """iter8: real tinted glass in front of the glow panels: dark cool tint transmission + strong fresnel gloss, so strip
    lights leave soft diagonal reflection streaks across it."""
    m = bpy.data.materials.new('smokegl'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.40, 0.40, 0.40, 1)  # SLOT-PALETTE-U06-R: let the vertical smoked gradient read through  # SLOT-PALETTE-U06: neutral smoke tint
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.055  # SLOT-PALETTE-U06-R: softer smoked-glass reflection, no hard diagonal streak
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.12
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = 0.10  # faint edge reflection floor
    nt.links.new(lw.outputs['Fresnel'], ad.inputs[0]); nt.links.new(ad.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m
SMOKEGL = smoke_glass()
# iter6 (reviewer e71dd89e): one non-chrome accent like refs 1/4: lit award glass on top, deep red belly glass, red payline pointers
AWARD = smoked('awardglass', ecol=(0.60, 0.59, 0.57), edge=0.0, band=0.06)  # SLOT-PALETTE-U06   # iter8: neutral cool smoke, no beige edge; depth comes from back glow + front glass
BELLY = smoked('bellyglass', ecol=(0.60, 0.59, 0.57), edge=0.0, band=0.06)  # SLOT-PALETTE-U06   # iter8: same cool smoke (no orange edge)

def backglow(name, col=(0.62, 0.60, 0.56), strength=0.55):  # SLOT-PALETTE-U06: warm-neutral inner glow, not blue
    """iter8: the panel BEHIND the smoked glass: a soft radial inner glow (bright centre-low, dark corners) so the
    glass reads as depth with light inside, not a blank box. No text, no artwork."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1)
    # SLOT-PALETTE-U06-R: soft VERTICAL smoked gradient (bright top -> deep bottom) + faint edge band;
    # replaces the radial wedge whose hard diagonal split read as a CG gradient tell.
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = strength * 0.30; mr.inputs['To Max'].default_value = strength
    nt.links.new(sp.outputs['Z'], mr.inputs['Value'])
    def _edge(out):
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        nt.links.new(out, inv.inputs[1])
        mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'
        nt.links.new(out, mn.inputs[0]); nt.links.new(inv.outputs[0], mn.inputs[1]); return mn.outputs[0]
    _ex = nt.nodes.new('ShaderNodeMath'); _ex.operation = 'MULTIPLY'; _ex.inputs[1].default_value = 3.0
    nt.links.new(_edge(sp.outputs['X']), _ex.inputs[0])
    _mn = nt.nodes.new('ShaderNodeMath'); _mn.operation = 'MINIMUM'
    nt.links.new(_ex.outputs[0], _mn.inputs[0]); nt.links.new(_edge(sp.outputs['Z']), _mn.inputs[1])
    _em = nt.nodes.new('ShaderNodeMapRange'); _em.interpolation_type = 'SMOOTHSTEP'
    _em.inputs['From Min'].default_value = 0.0; _em.inputs['From Max'].default_value = 0.10
    _em.inputs['To Min'].default_value = strength * 0.80; _em.inputs['To Max'].default_value = 0.0
    nt.links.new(_mn.outputs[0], _em.inputs['Value'])
    _ad = nt.nodes.new('ShaderNodeMath'); _ad.operation = 'ADD'
    nt.links.new(mr.outputs['Result'], _ad.inputs[0]); nt.links.new(_em.outputs['Result'], _ad.inputs[1])
    nt.links.new(_ad.outputs[0], em.inputs['Strength'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m
HDRGLOW = backglow('hdrglow', col=(0.60, 0.59, 0.58), strength=0.34)  # SLOT-PALETTE-U06
BELLYGLOW = backglow('bellyglow', col=(0.60, 0.59, 0.58), strength=0.26)  # SLOT-PALETTE-U06-R: lower panel gains smoked depth, not a black void  # SLOT-PALETTE-U06  # SLOT-PALETTE-U06
REDPTR = principled('redptr', (0.6, 0.02, 0.02), rough=0.2, emit=9.0, ecol=(1.0, 0.08, 0.04))   # iter7: brighter payline

def link(o, m):
    o.data.materials.clear(); o.data.materials.append(m)

def smooth(o, ang=35):
    for p in o.data.polygons: p.use_smooth = True
    try:
        o.data.set_sharp_from_angle(angle=math.radians(ang))
    except Exception:
        pass

def bevel(o, w, seg=4):
    md = o.modifiers.new('bev', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'
    md.harden_normals = False
    return md

def box(name, loc, size, m, bev=0.0, seg=4, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    link(o, m)
    if bev: bevel(o, bev, seg); smooth(o)
    if parent: o.parent = parent
    return o

def cylx(name, c, r, length, m, verts=64, parent=None, axis='X'):
    rot = {'X': (0, math.pi / 2, 0), 'Y': (math.pi / 2, 0, 0), 'Z': (0, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=length, vertices=verts, location=c, rotation=rot)
    o = bpy.context.object; o.name = name; link(o, m); smooth(o, 40)
    if parent: o.parent = parent
    return o

def seg_cyl(name, p0, p1, r, m, verts=24, parent=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=verts, location=(p0 + p1) / 2)
    o = bpy.context.object; o.name = name; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y'); link(o, m); smooth(o, 40)
    if parent: o.parent = parent
    return o

def sphere(name, c, r, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=48, ring_count=24)
    o = bpy.context.object; o.name = name; link(o, m); smooth(o, 80)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def boolean_diff(target, cutter):
    md = target.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cutter; md.solver = 'EXACT'
    cutter.parent = target.parent; cutter.display_type = 'WIRE'; cutter.hide_render = True
    # boolean before bevel
    target.modifiers.move(len(target.modifiers) - 1, 0)

# ---------------- world: dark void to camera, soft studio surround for reflections ----------------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
wout = nt.nodes.new('ShaderNodeOutputWorld')
lp = nt.nodes.new('ShaderNodeLightPath')
void = nt.nodes.new('ShaderNodeBackground'); void.inputs['Color'].default_value = (0.010, 0.012, 0.019, 1)
studio = nt.nodes.new('ShaderNodeBackground')
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
ramp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
cr = ramp.color_ramp
cr.elements[0].position = 0.0; cr.elements[0].color = (0.01, 0.01, 0.012, 1)
cr.elements[1].position = 1.0; cr.elements[1].color = (0.20, 0.20, 0.20, 1)  # SLOT-PALETTE-U06-R: top reflection mid light-grey, not blown white
e = cr.elements.new(0.52); e.color = (0.02, 0.022, 0.026, 1)
e = cr.elements.new(0.565); e.color = (0.008, 0.008, 0.008, 1)  # SLOT-PALETTE-U06-R: near-black reflection band below the softbox
e = cr.elements.new(0.60); e.color = (2.0, 2.0, 2.0, 1)  # SLOT-PALETTE-U06-R: neutral softbox band -> long chrome highlight
e = cr.elements.new(0.645); e.color = (0.010, 0.010, 0.010, 1)  # SLOT-PALETTE-U06-R: near-black reflection band above the softbox (chrome alternates bright/dark like refs 1/4)
e = cr.elements.new(0.70); e.color = (0.16, 0.16, 0.16, 1)
e = cr.elements.new(0.78); e.color = (0.025, 0.025, 0.025, 1)  # SLOT-PALETTE-U06-R: second dark band before the mid-grey top
# iter8: Blender's bundled studio HDRI added to glossy rays so chrome reflects a real studio (long bevel highlights)
hdri = nt.nodes.new('ShaderNodeTexEnvironment')
hdri.image = bpy.data.images.load(os.path.join(os.path.dirname(bpy.app.binary_path), '4.2', 'datafiles', 'studiolights', 'world', 'studio.exr'))
hmp = nt.nodes.new('ShaderNodeMapping'); hmp.inputs['Rotation'].default_value = (0, 0, math.radians(float(os.environ.get('SLOT_HDRI_ROT', 200))))
nt.links.new(tc.outputs['Generated'], hmp.inputs['Vector']); nt.links.new(hmp.outputs['Vector'], hdri.inputs['Vector'])
hmix = nt.nodes.new('ShaderNodeMixRGB'); hmix.blend_type = 'ADD'; hmix.inputs['Fac'].default_value = float(os.environ.get('SLOT_HDRI', 0.22))  # SLOT-PALETTE-U06-R: less HDRI wash so dark chrome bands survive  # SLOT-PALETTE-U06: less HDRI colour cast, chrome highlights stay
nt.links.new(ramp.outputs['Color'], hmix.inputs['Color1']); nt.links.new(hdri.outputs['Color'], hmix.inputs['Color2'])
nt.links.new(hmix.outputs['Color'], studio.inputs['Color']); studio.inputs['Strength'].default_value = 1.0
mixw = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Glossy Ray'], mixw.inputs['Fac'])
nt.links.new(void.outputs[0], mixw.inputs[1]); nt.links.new(studio.outputs[0], mixw.inputs[2])
nt.links.new(mixw.outputs[0], wout.inputs['Surface'])

# ---------------- local space (left): 13 straight arrows from origin, axes, faded XY grid ----------------
O = Vector((-1.95, 0.35, -0.25))
AXR, GRR, CR = PAL['axis']['radius'], PAL['grid']['radius'], PAL['concept_radius']
AXM = principled('axis', tuple(PAL['axis']['color']), rough=0.5, emit=0.5)

def arrow(o, tip, r, m, head=3.0, hl=None):
    tip = Vector(tip); o = Vector(o); d = (tip - o).normalized(); hl = hl or r * 7
    seg_cyl('shaft', o, tip - d * hl, r, m, 20)
    bpy.ops.mesh.primitive_cone_add(radius1=r * head, depth=hl, vertices=32, location=tip - d * hl / 2)
    c = bpy.context.object; c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = d.to_track_quat('Z', 'Y'); link(c, m); smooth(c, 50)

AXIS_OBJS = []
for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
    _before = set(bpy.data.objects)
    arrow(O, O + Vector(d) * 1.75, AXR, AXM, head=2.5, hl=0.07)
    AXIS_OBJS.append([o for o in bpy.data.objects if o not in _before])

# grid: one curve object, emission+alpha falloff by distance from origin (soft, monotonic)
gm = bpy.data.materials.new('grid'); gm.use_nodes = True; g = gm.node_tree
for n in list(g.nodes): g.nodes.remove(n)
go = g.nodes.new('ShaderNodeOutputMaterial'); gmix = g.nodes.new('ShaderNodeMixShader')
gtr = g.nodes.new('ShaderNodeBsdfTransparent'); gem = g.nodes.new('ShaderNodeEmission')
gem.inputs['Color'].default_value = (*PAL['grid']['color'], 1); gem.inputs['Strength'].default_value = 0.2
geo = g.nodes.new('ShaderNodeNewGeometry'); vd = g.nodes.new('ShaderNodeVectorMath'); vd.operation = 'DISTANCE'
vd.inputs[1].default_value = tuple(O)
mr = g.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.15; mr.inputs['From Max'].default_value = 2.1
mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0; mr.interpolation_type = 'SMOOTHSTEP'
g.links.new(geo.outputs['Position'], vd.inputs[0]); g.links.new(vd.outputs['Value'], mr.inputs['Value'])
g.links.new(mr.outputs['Result'], gmix.inputs['Fac']); g.links.new(gtr.outputs[0], gmix.inputs[1]); g.links.new(gem.outputs[0], gmix.inputs[2])
g.links.new(gmix.outputs[0], go.inputs['Surface'])
cu = bpy.data.curves.new('grid', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = GRR; cu.bevel_resolution = 1
S, N = 0.3, 9
for i in range(-N, N + 1):
    for horiz in (0, 1):
        sp = cu.splines.new('POLY'); sp.points.add(1)
        a, b = -N * S, N * S; c = i * S
        p0 = (O.x + a, O.y + c, O.z) if horiz else (O.x + c, O.y + a, O.z)
        p1 = (O.x + b, O.y + c, O.z) if horiz else (O.x + c, O.y + b, O.z)
        sp.points[0].co = (*p0, 1); sp.points[1].co = (*p1, 1)
gobj = bpy.data.objects.new('grid', cu); sc.collection.objects.link(gobj); cu.materials.append(gm)

random.seed(613)
dirs = []
for k in range(13):   # 3D spread (not a flat fan): azimuth all round, varied elevation
    az = math.radians(-35 + k * (300 / 13) + random.uniform(-8, 8)); el = math.radians(random.uniform(6, 52))
    dirs.append(Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))).normalized())
for k, v in enumerate(dirs):
    # row 57535 (Hadi 19:20): saturated sRGB slot palette -> linear (old values were sRGB fed as linear = pastel); low emit keeps colour rich
    col = tuple((u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4) for u in PAL['slot_arrows']['colors'][k])
    m = principled('c%d' % k, col, rough=0.35, emit=0.08)
    arrow(O, O + v * random.uniform(1.05, 1.5), CR, m)
sphere('origin', O, 0.055, principled('o', (1, 0.96, 0.88), emit=5))

# ---------------- the slot machine (built in its own frame, front = -Y) ----------------
M = empty('machine')
W, D, H = 1.40, 1.00, 2.12           # cabinet iter8: 1.40 : 2.41 overall = 1:1.72 like ref1/ref3, deep (0.7 W)
WIN_W, WIN_H, WIN_Z = 1.16, 0.60, 1.40
HDR_Z, HDR_H = 0.12 + H - 0.21, 0.27
FY = -D / 2                           # front face y

plinth = box('plinth', (0, 0, 0.06), (W + 0.10, D + 0.08, 0.12), GRAPH, bev=0.02, parent=M)
body = box('body', (0, 0, 0.12 + H / 2), (W, D, H), BODY, bev=0.035, parent=M)
crown = box('crown', (0, 0.0, 0.12 + H + 0.06), (W + 0.04, D + 0.04, 0.12), CHROME, bev=0.05, seg=6, parent=M)
cap = box('cap', (0, 0.0, 0.12 + H + 0.14), (W - 0.06, D - 0.06, 0.06), BODY, bev=0.025, parent=M)
# window cavity
cutter = box('winCut', (0, FY + 0.30, WIN_Z), (WIN_W, 0.70, WIN_H), CAV)
boolean_diff(body, cutter)
# dark liner inside cavity (top, bottom, sides, back) so the reels sit in shadow
box('linBack', (0, FY + 0.62, WIN_Z), (WIN_W, 0.02, WIN_H), CAV, parent=M)
box('linTop', (0, FY + 0.31, WIN_Z + WIN_H / 2 - 0.005), (WIN_W, 0.62, 0.01), CAV, parent=M)
box('linBot', (0, FY + 0.31, WIN_Z - WIN_H / 2 + 0.005), (WIN_W, 0.62, 0.01), CAV, parent=M)
for s in (-1, 1):
    box('linSide', (s * (WIN_W / 2 - 0.005), FY + 0.31, WIN_Z), (0.01, 0.62, WIN_H), CAV, parent=M)
# chrome bezel (thick, bevelled ring around window)
# iter8: DEEP stepped chrome bezel - outer frame stands 0.10 proud of the face, inner tunnel 0.16 deep, so you look INTO the machine
bz = box('bezel', (0, FY - 0.05, WIN_Z), (WIN_W + 0.20, 0.10, WIN_H + 0.20), CHROME, bev=0.04, seg=6, parent=M)
bzc = box('bezCut', (0, FY - 0.05, WIN_Z), (WIN_W + 0.02, 0.4, WIN_H + 0.02), CAV)
boolean_diff(bz, bzc)
tun = box('tunnel', (0, FY + 0.03, WIN_Z), (WIN_W + 0.02, 0.16, WIN_H + 0.02), SATIN, bev=0.0, parent=M)
tunc = box('tunCut', (0, FY + 0.03, WIN_Z), (WIN_W - 0.03, 0.5, WIN_H - 0.03), CAV); boolean_diff(tun, tunc)
# glass
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, FY + 0.10, WIN_Z), rotation=(math.pi / 2, 0, 0))
gl = bpy.context.object; gl.scale = (WIN_W, WIN_H, 1); link(gl, GLASS); gl.parent = M
# payline pointers
for s in (-1, 1):
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.05, depth=0.02, location=(s * (WIN_W / 2 + 0.055), FY - 0.105, WIN_Z),
                                    rotation=(math.pi / 2, 0, math.radians(90 if s < 0 else -90)))
    p = bpy.context.object; link(p, REDPTR); p.parent = M; p.rotation_euler = (math.pi / 2, math.radians(-90 * s), 0)

# header: recessed dark-glass panel with chrome frame + ribs
box('hdrBack', (0, FY + 0.05, HDR_Z), (W - 0.24, 0.02, HDR_H), HDRGLOW, parent=M)   # iter8: inner glow 6 cm behind the glass
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, FY - 0.005, HDR_Z), rotation=(math.pi / 2, 0, 0)); _g = bpy.context.object
_g.scale = (W - 0.24, HDR_H, 1); link(_g, SMOKEGL); _g.parent = M
for s_ in (-1, 1):
    box('hdrWall', (s_ * (W - 0.24) / 2, FY + 0.02, HDR_Z), (0.01, 0.06, HDR_H), CAV, parent=M)
box('hdrWallT', (0, FY + 0.02, HDR_Z + HDR_H / 2), (W - 0.24, 0.06, 0.01), CAV, parent=M)
box('hdrWallB', (0, FY + 0.02, HDR_Z - HDR_H / 2), (W - 0.24, 0.06, 0.01), CAV, parent=M)
hb = box('hdrFrame', (0, FY - 0.025, HDR_Z), (W - 0.14, 0.06, HDR_H + 0.08), CHROME, bev=0.02, seg=5, parent=M)
hc = box('hdrCut', (0, FY - 0.025, HDR_Z), (W - 0.24, 0.3, HDR_H), CAV); boolean_diff(hb, hc)
for i in range(0):
    seg_cyl('hrib', (-(W - 0.32) / 2, FY - 0.012, 1.785 + i * 0.036), ((W - 0.32) / 2, FY - 0.012, 1.785 + i * 0.036), 0.007, SATIN, 16, parent=M)
# ribbed chrome band under the window
for i in range(7):
    z = 0.86 + i * 0.024
    seg_cyl('rib', (-W / 2 + 0.04, FY - 0.012, z), (W / 2 - 0.04, FY - 0.012, z), 0.011, CHROME, 20, parent=M)
# lower door: lighter grey inset with chrome frame
box('doorBack', (0, FY + 0.05, 0.50), (W - 0.26, 0.02, 0.50), BELLYGLOW, parent=M)   # iter8: inner glow behind belly glass
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, FY - 0.005, 0.50), rotation=(math.pi / 2, 0, 0)); _g = bpy.context.object
_g.scale = (W - 0.26, 0.50, 1); link(_g, SMOKEGL); _g.parent = M
for s_ in (-1, 1):
    box('doorWall', (s_ * (W - 0.26) / 2, FY + 0.02, 0.50), (0.01, 0.06, 0.50), CAV, parent=M)
box('doorWallT', (0, FY + 0.02, 0.75), (W - 0.26, 0.06, 0.01), CAV, parent=M)
box('doorWallB', (0, FY + 0.02, 0.25), (W - 0.26, 0.06, 0.01), CAV, parent=M)
df = box('doorFrame', (0, FY - 0.025, 0.50), (W - 0.16, 0.06, 0.58), CHROME, bev=0.02, seg=5, parent=M)
dc = box('doorCut', (0, FY - 0.02, 0.50), (W - 0.26, 0.3, 0.50), CAV); boolean_diff(df, dc)
# vent grille in the door (recessed dark slots, like ref1)
for i in range(0):
    box('slot', (0, FY - 0.03, 0.37 + i * 0.033), (W - 0.42, 0.012, 0.012), CAV, bev=0.004, parent=M)
# coin tray
tray = box('tray', (0, FY - 0.07, 0.19), (0.62, 0.16, 0.08), CHROME, bev=0.03, seg=5, parent=M)
tc_ = box('trayCut', (0, FY - 0.09, 0.215), (0.54, 0.16, 0.06), CAV); boolean_diff(tray, tc_)
# side trim strip (chrome) on both front vertical edges
for s in (-1, 1):
    box('edge', (s * (W / 2 + 0.005), FY + 0.02, 0.12 + H / 2), (0.025, 0.05, H - 0.04), CHROME, bev=0.01, parent=M)

# ---------------- reels ----------------
R, RWID, GAP = 0.34, 0.352, 0.022
REEL_Y = FY + 0.17 + R          # iter8: reels sit back behind the deep bezel tunnel
STEP = 2 * math.pi / 10
WORDS = [
    ['sails', 'size', 'length', 'hull', 'crew', 'price', 'mast', 'colour', 'keel', 'deck'],
    ['cabins', 'age', 'weight', 'engines', 'fuel', 'carrying', 'draft', 'wake', 'rudder', 'flag'],
    ['comfort', 'speed', 'range', 'depth', 'noise', 'time aboard', 'ports', 'route', 'safety', 'storage'],
]
REST_IDX, LAND_IDX = 1, 5      # rest row: size · age · speed ; landed: price · carrying · time aboard
# SLOT-STICKER-U06 (row 57575, Hadi 18:30 stickers + 19:20 bigger/coloured): every reel word is a die-cut
# sticker - dark drop-shadow copy, cream offset backing (the die-cut edge), raised face floating off the drum.
# Per-word size fills the reel width (short words no longer shrink to the longest word's size). The chosen
# words (rest size/age/speed and landed price/carrying/time aboard) take the X/Y/Z axis colours by reel,
# taken from the slot arrow palette (red/green/blue); all other words stay white. SLOT_STICKER=0 = plain words.
def _w(txt):
    bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = txt; t.data.font = font; t.data.size = 1.0
    bpy.context.view_layer.update(); d = t.dimensions.x; bpy.data.objects.remove(t); return d
_STICKER = os.environ.get('SLOT_STICKER', '1') == '1'
_BORDER = float(os.environ.get('SLOT_STICKER_BORDER', 0.0045))   # cream edge, world units each side (~4 px at 1920)
def _srgb(c):
    return tuple((u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4) for u in c)
_AXIS_COLS = [_srgb(c) for c in ((0.92, 0.12, 0.10), (0.08, 0.80, 0.28), (0.10, 0.32, 0.95))]   # X red, Y green, Z blue (deepened from palette hues so AgX+emission does not wash them pastel)
WORD_AXIS = [principled('word_axis%d' % i, tuple(u * 0.06 for u in c), rough=0.55, emit=0.9, ecol=c) for i, c in enumerate(_AXIS_COLS)]   # dark diffuse base: the white reel lamp must not wash the colour pastel; emission carries it
STICKER_CREAM = principled('sticker_cream', _srgb((1.0, 0.93, 0.76)), rough=0.35, emit=0.30, ecol=_srgb((1.0, 0.93, 0.76)))
STICKER_SHADOW = principled('sticker_shadow', (0.004, 0.004, 0.005), rough=0.9)
WORD_DIM = principled('word_dim', (0.32, 0.33, 0.36), rough=0.4, emit=0.55, ecol=(0.75, 0.78, 0.85))
WORD_MATS = [WORD, WORD_DIM] + WORD_AXIS + [STICKER_CREAM]
def _word_size(txt):
    return min(float(os.environ.get('SLOT_WORD_MAX', 0.170)), (RWID * 0.92 - 2 * _BORDER) / _w(txt))
print('WORD_SIZES', {w_: round(_word_size(w_), 3) for col in WORDS for w_ in col})
reels = []
for i in range(3):
    x = (i - 1) * (RWID + GAP)
    piv = empty('reel%d' % i, (x, REEL_Y, WIN_Z), parent=M)
    cylx('drum', (0, 0, 0), R, RWID, REEL, 96, parent=piv)
    for s in (-1, 1):
        cylx('rim', (s * (RWID / 2 + 0.006), 0, 0), R + 0.012, 0.012, REELRIM, 96, parent=piv)
    for k, wtxt in enumerate(WORDS[i]):
        phi = k * STEP
        n = Vector((0, -math.cos(phi), math.sin(phi))); tv = Vector((0, math.sin(phi), math.cos(phi)))
        mtx = Matrix((Vector((1, 0, 0)), tv, n)).transposed().to_4x4()
        chosen = k in (REST_IDX, LAND_IDX)
        layers = [('shadow', STICKER_SHADOW, _BORDER + 0.003, R + 0.002, -0.008),
                  ('cream', STICKER_CREAM, _BORDER, R + 0.005, 0.0),
                  ('face', WORD_AXIS[i] if chosen else WORD_DIM, 0.0, R + 0.011, 0.0)] if _STICKER else \
                 [('face', WORD, 0.0, R + 0.007, 0.0)]
        for lname, mat, off, rad, drop in layers:
            bpy.ops.object.text_add(); t = bpy.context.object; t.name = 'w_%d_%d_%s' % (i, k, lname)
            t.data.body = wtxt; t.data.font = font; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
            t.data.size = _word_size(wtxt); t.data.offset = off
            t.data.extrude = 0.004 if lname == 'face' else 0.002
            t.data.bevel_depth = 0.0012; t.data.bevel_resolution = 2; t.data.resolution_u = 6
            link(t, mat); t.parent = piv
            m = mtx.copy(); m.translation = n * rad + tv * drop + Vector((-0.018, 0, 0))
            t.matrix_parent_inverse = Matrix.Identity(4); t.matrix_basis = m
    reels.append(piv)
# iter8 payline focus, applied to every word face + cream edge: glow falls off with height from the payline
_PAYZ_SUBS = []
for _mat in WORD_MATS:
    _wn = _mat.node_tree; _wb = _wn.nodes['Principled BSDF']
    _geo = _wn.nodes.new('ShaderNodeNewGeometry'); _sz = _wn.nodes.new('ShaderNodeSeparateXYZ')
    _wn.links.new(_geo.outputs['Position'], _sz.inputs[0])
    _sub = _wn.nodes.new('ShaderNodeMath'); _sub.operation = 'SUBTRACT'; _wn.links.new(_sz.outputs['Z'], _sub.inputs[0])
    _PAYZ_SUBS.append(_sub)   # world z of the payline is set on every mat after the machine is placed
    _ab = _wn.nodes.new('ShaderNodeMath'); _ab.operation = 'ABSOLUTE'; _wn.links.new(_sub.outputs[0], _ab.inputs[0])
    _fr = _wn.nodes.new('ShaderNodeMapRange'); _fr.interpolation_type = 'SMOOTHSTEP'
    _fr.inputs['From Min'].default_value = 0.05; _fr.inputs['From Max'].default_value = 0.17
    _fr.inputs['To Min'].default_value = (1.45 if _mat in WORD_AXIS else 1.5) if _mat is not STICKER_CREAM else 0.35
    _fr.inputs['To Max'].default_value = 0.35 if _mat is not STICKER_CREAM else 0.10
    _wn.links.new(_ab.outputs[0], _fr.inputs['Value']); _wn.links.new(_fr.outputs['Result'], _wb.inputs['Emission Strength'])
# reel lamp: hidden strip light above the window lighting the reel faces, like real machines
bpy.ops.object.light_add(type='AREA', location=(0, FY + 0.14, WIN_Z + WIN_H / 2 - 0.02), rotation=(math.radians(-50), 0, 0))
lamp = bpy.context.object; lamp.data.shape = 'RECTANGLE'; lamp.data.size = WIN_W * 0.95; lamp.data.size_y = 0.04
lamp.data.energy = 3; lamp.data.color = (1, 0.96, 0.9); lamp.visible_camera = False; lamp.visible_glossy = False; lamp.parent = M
# iter7: payline lamp - narrow hidden strip in front of the glass lighting the middle row so the payline reads first
bpy.ops.object.light_add(type='AREA', location=(0, FY + 0.06, WIN_Z), rotation=(math.radians(90), 0, 0))
pl = bpy.context.object; pl.data.shape = 'RECTANGLE'; pl.data.size = WIN_W; pl.data.size_y = 0.05
pl.data.energy = 2.5; pl.data.color = (1, 0.97, 0.92); pl.visible_camera = False; pl.visible_glossy = False; pl.parent = M
pl.data.spread = math.radians(40)
# reel dividers (thin chrome plates between reels, visible through window)
for s in (-1, 1):
    x = s * (RWID + GAP) / 2
    box('div', (x, FY + 0.22, WIN_Z), (0.008, 0.14, WIN_H), CAV, parent=M)   # iter8: dark gaps between drums

# ---------------- lever (right side face) ----------------
HUBZ = 1.36
box('leverPlate', (W / 2 + 0.012, 0.0, HUBZ), (0.025, 0.30, 0.34), CHROME, bev=0.012, parent=M)
# iter8: ROUND chrome hub (ref2/ref4): stepped discs + domed cap, no block
cylx('hubBase', (W / 2 + 0.04, 0.0, HUBZ), 0.17, 0.05, CHROME, 96, parent=M)
cylx('hub', (W / 2 + 0.12, 0.0, HUBZ), 0.13, 0.11, CHROME, 96, parent=M)
cylx('hubRing', (W / 2 + 0.18, 0.0, HUBZ), 0.10, 0.02, SATIN, 96, parent=M)
_dome = sphere('hubCap', (W / 2 + 0.19, 0.0, HUBZ), 0.085, CHROME, parent=M); _dome.scale = (0.45, 1, 1)
LP = empty('leverPivot', (W / 2 + 0.20, 0.0, HUBZ), parent=M)
seg_cyl('crank', (0, 0, 0), (0.07, 0, 0), 0.03, CHROME, 24, parent=LP)
seg_cyl('arm', (0.07, 0, 0), (0.07, 0.0, 0.92), 0.026, CHROME, 32, parent=LP)
seg_cyl('collar', (0.07, 0, 0.86), (0.07, 0, 0.92), 0.036, CHROME, 32, parent=LP)
sphere('knob', (0.07, 0.0, 1.00), 0.088, KNOB, parent=LP)
LP.rotation_euler = (math.radians(8), 0, 0)  # iter8: rest leans slightly BACK (+X rot = toward +Y = back)

# iter7: soft floor under the machine - real shadow from the key light, fading into the void at its edges
fm = bpy.data.materials.new('floor'); fm.use_nodes = True; fn = fm.node_tree
for n in list(fn.nodes): fn.nodes.remove(n)
fo = fn.nodes.new('ShaderNodeOutputMaterial'); fmx = fn.nodes.new('ShaderNodeMixShader')
ftr = fn.nodes.new('ShaderNodeBsdfTransparent'); fdf = fn.nodes.new('ShaderNodeBsdfDiffuse'); fdf.inputs['Color'].default_value = (0.02, 0.021, 0.025, 1)
ftc = fn.nodes.new('ShaderNodeTexCoord'); fvl = fn.nodes.new('ShaderNodeVectorMath'); fvl.operation = 'LENGTH'
fsc = fn.nodes.new('ShaderNodeMapping'); fsc.inputs['Scale'].default_value = (1.0, 1.35, 1.0)
fmr = fn.nodes.new('ShaderNodeMapRange'); fmr.interpolation_type = 'SMOOTHSTEP'
fmr.inputs['From Min'].default_value = 0.25; fmr.inputs['From Max'].default_value = 1.9; fmr.inputs['To Min'].default_value = 1.0; fmr.inputs['To Max'].default_value = 0.0
fn.links.new(ftc.outputs['Object'], fsc.inputs['Vector']); fn.links.new(fsc.outputs['Vector'], fvl.inputs[0]); fn.links.new(fvl.outputs['Value'], fmr.inputs['Value'])
fn.links.new(fmr.outputs['Result'], fmx.inputs['Fac']); fn.links.new(ftr.outputs[0], fmx.inputs[1]); fn.links.new(fdf.outputs[0], fmx.inputs[2])
fn.links.new(fmx.outputs[0], fo.inputs['Surface'])
bpy.ops.mesh.primitive_plane_add(size=4.4, location=(0, 0.1, 0.0005)); fl = bpy.context.object; fl.name = 'floor'; link(fl, fm); fl.parent = M
fdf.inputs['Color'].default_value = (0.028, 0.028, 0.028, 1)  # SLOT-PALETTE-U06-R: lit floor pool one step up (still dark) so black contact band reads/measures >=30% darker   # iter8: floor just above the void so the contact shadow reads, no bright pool
# iter8: dark contact shadow hugging the plinth (ambient-occlusion blob), so the base sits ON the floor
cm = bpy.data.materials.new('contact'); cm.use_nodes = True; cn = cm.node_tree
for n in list(cn.nodes): cn.nodes.remove(n)
co = cn.nodes.new('ShaderNodeOutputMaterial'); cmx = cn.nodes.new('ShaderNodeMixShader')
ctr = cn.nodes.new('ShaderNodeBsdfTransparent'); cbk = cn.nodes.new('ShaderNodeBsdfDiffuse'); cbk.inputs['Color'].default_value = (0, 0, 0, 1)
ctc = cn.nodes.new('ShaderNodeTexCoord'); csx = cn.nodes.new('ShaderNodeSeparateXYZ'); cn.links.new(ctc.outputs['Object'], csx.inputs[0])
def _ax(o, half):
    ab = cn.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; cn.links.new(o, ab.inputs[0])
    mr_ = cn.nodes.new('ShaderNodeMapRange'); mr_.interpolation_type = 'SMOOTHSTEP'
    mr_.inputs['From Min'].default_value = half; mr_.inputs['From Max'].default_value = half + 0.30  # SLOT-PALETTE-U06: wider contact band
    mr_.inputs['To Min'].default_value = 1.0; mr_.inputs['To Max'].default_value = 0.0
    cn.links.new(ab.outputs[0], mr_.inputs['Value']); return mr_.outputs['Result']
cmu = cn.nodes.new('ShaderNodeMath'); cmu.operation = 'MULTIPLY'
cn.links.new(_ax(csx.outputs['X'], (W + 0.10) / 2), cmu.inputs[0]); cn.links.new(_ax(csx.outputs['Y'], (D + 0.08) / 2), cmu.inputs[1])
cfa = cn.nodes.new('ShaderNodeMath'); cfa.operation = 'MULTIPLY'; cfa.inputs[1].default_value = 0.98  # SLOT-PALETTE-U06: near-opaque contact shadow
cn.links.new(cmu.outputs[0], cfa.inputs[0]); cn.links.new(cfa.outputs[0], cmx.inputs['Fac'])
cn.links.new(ctr.outputs[0], cmx.inputs[1]); cn.links.new(cbk.outputs[0], cmx.inputs[2]); cn.links.new(cmx.outputs[0], co.inputs['Surface'])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.0015)); cs_ = bpy.context.object; cs_.name = 'floorContact'
cs_.scale = (W + 0.5, D + 0.5, 1); bpy.ops.object.transform_apply(scale=True); link(cs_, cm); cs_.parent = M

# place machine: right third, front turned toward camera
# SLOT-CAMERA attempt 3 (row 57495): attempt-2 framing (Hadi 19:16/19:20 closer) + reviewer fixes: yaw -36->-42
# (side:front ~0.38, true ~30deg turn to arrows), scale 1.20->1.15, base raised 0.12 (SLOT_MZ) onto arrows' floor line.
M.location = (float(os.environ.get('SLOT_MX', 2.10)), float(os.environ.get('SLOT_MY', 0.65)), float(os.environ.get('SLOT_MZ', -0.40)))
M.rotation_euler = (0, 0, math.radians(float(os.environ.get('SLOT_YAW', -42))))   # SLOT-CAMERA: front turned toward arrows (left), payline level (level cam)
_ms = float(os.environ.get('SLOT_MS', 1.15)); M.scale = (_ms, _ms, _ms)
bpy.context.view_layer.update(); [_s.inputs.__getitem__(1).__setattr__('default_value', (M.matrix_world @ Vector((0, 0, WIN_Z))).z) for _s in _PAYZ_SUBS]; print("MSCALE", M.scale[:], "KEY")

# ---------------- lights ----------------
def area(name, loc, rot, size, energy, col=(1, 1, 1), shape='RECTANGLE', sy=None):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot); L = bpy.context.object; L.name = name
    L.data.shape = shape; L.data.size = size; L.data.size_y = sy or size; L.data.energy = energy; L.data.color = col
    L.visible_camera = False; L.visible_glossy = True
    return L
area('key', (0.6, -3.6, 3.4), (math.radians(52), 0, math.radians(-25)), 2.8, 520, (1, 0.97, 0.93), sy=1.8)
area('fill', (-1.0, -4.5, 0.8), (math.radians(82), 0, math.radians(-30)), 3.0, 110, (0.96, 0.97, 1.0))  # SLOT-PALETTE-U06
area('rim', (4.2, 2.6, 2.4), (math.radians(60), 0, math.radians(130)), 1.6, 800, (0.96, 0.97, 1.0), sy=0.5)  # SLOT-PALETTE-U06
area('rim2', (0.6, 2.8, 2.6), (math.radians(60), 0, math.radians(-150)), 1.6, 380, (0.96, 0.97, 1.0), sy=0.6)  # SLOT-PALETTE-U06
area('top', (2.0, 0.4, 4.2), (0, 0, 0), 1.6, 120)
# iter8: tall thin strip softboxes (seen only in reflections) -> long vertical/horizontal highlights on chrome bevels, like ref4
_mx = M.location.x
for nm_, loc_, rot_, sz_, en_ in (('stripL', (_mx - 1.6, -2.2, 1.0), (math.radians(90), 0, math.radians(-35)), 0.12, 160),
                                  ('stripR', (_mx + 1.9, -1.6, 1.0), (math.radians(90), 0, math.radians(50)), 0.12, 140),
                                  ('stripT', (_mx, -1.8, 2.9), (math.radians(35), 0, 0), 2.4, 90)):
    L_ = area(nm_, loc_, rot_, sz_, en_, (1, 1, 1), sy=(3.2 if nm_ != 'stripT' else 0.10))
    L_.visible_diffuse = False

# ---------------- camera ----------------
# SLOT-CAMERA (row 57495, Hadi 18:30 "perspective feels wrong"): long lens, camera pulled back along the same line so framing holds
_CAM0 = Vector((0.2, -6.6, 2.45)); _TGT0 = Vector((0.2, 0.3, 0.92))
_LENS = float(os.environ.get('SLOT_LENS', 80)); _k = float(os.environ.get('SLOT_CAMDIST', _LENS / 35.0))
bpy.ops.object.camera_add(location=tuple(_TGT0 + (_CAM0 - _TGT0) * _k)); cam = bpy.context.object; sc.camera = cam
cam.data.lens = _LENS; cam.data.sensor_width = 36; cam.data.clip_end = 200
tgt = empty('camTarget', tuple(_TGT0))
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
cam.data.dof.use_dof = False
if os.environ.get('SLOT_LEVEL', '1') == '1':
    # SLOT-CAMERA: level camera + vertical lens shift (architectural view) -> every vertical edge exactly vertical, same framing
    cam.constraints.clear(); _d = _TGT0 - cam.location; _hd = math.hypot(_d.x, _d.y)
    cam.rotation_euler = (math.radians(90), 0, math.atan2(_d.y, _d.x) - math.radians(90))
    cam.data.shift_y = (_LENS * (_d.z / _hd)) / 36.0 * (RW / RH if RW >= RH else 1) / (RW / RH)

# SLOT-AXIS-LABELS-U06 (row 58906, Hadi 19:20 items 2-3 + 19:33 cumulative): each pull discovers ONE
# axis and keeps it -- pull1 price (X), pull2 +carrying (Y), pull3 +time aboard (Z). A discovered axis
# and its label take that axis colour (same sRGB values as the reel words _AXIS_COLS: X red, Y green,
# Z blue; pairwise CIE76 dE 142/143/179, all >>20); undiscovered axes stay pale, unlabelled.
# SLOT_AXIS_PULL=0..3 selects the accumulated state (default 3 = landed); the regroup/integration
# row (58866) drives it per pull in the film. Palette dep 60324 is cabinet chrome/glass only and
# explicitly keeps the slot_arrows palette, so these axis colours are already final.
_AXIS_LABELS = [('price', (1, 0, 0), (0.92, 0.12, 0.10), 'LEFT'),
                ('carrying', (0, 1, 0), (0.08, 0.80, 0.28), 'CENTER'),
                ('time aboard', (0, 0, 1), (0.10, 0.32, 0.95), 'CENTER')]
_PULL = max(0, min(3, int(os.environ.get('SLOT_AXIS_PULL', 3))))
def _lin(c):
    return tuple((u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4) for u in c)
for _i, (_txt, _d, _col, _align) in enumerate(_AXIS_LABELS):
    if _i >= _PULL:
        continue
    _lc = _lin(_col)
    _am = principled('axis_%d' % _i, tuple(u * 0.25 for u in _lc), rough=0.4, emit=0.85, ecol=_lc)
    for _o in AXIS_OBJS[_i]:
        _o.data.materials.clear(); _o.data.materials.append(_am)
    _tip = O + Vector(_d) * 1.75
    # carrying (Y, depth axis): tip projects into the arrow fan, so its label sits camera-left of the tip, in front of the fan
    _off = Vector((0.10, 0, 0.02)) if _i == 0 else Vector((0, 0, 0.14)) if _i == 2 else Vector((-1.10, -0.60, 1.00))
    for _lname, _mat, _drop in (('face', principled('axis_label_%d' % _i, tuple(u * 0.06 for u in _lc), rough=0.5, emit=(1.9 if _i == 2 else 1.45), ecol=_lc), Vector((0, 0, 0))),):  # flat emissive face (reviewer 7/10: embossed/shadow read cheap, blue dim)
        bpy.ops.object.text_add(); _t = bpy.context.object; _t.name = 'axis_label_%d_%s' % (_i, _lname)
        _t.data.body = _txt; _t.data.font = font; _t.data.align_x = _align; _t.data.align_y = 'CENTER'
        _t.data.size = float(os.environ.get('SLOT_AXIS_LABEL_SIZE', 0.28)); _t.data.extrude = 0.0015
        _t.data.bevel_depth = 0.0004; _t.data.bevel_resolution = 1; _t.data.resolution_u = 6
        link(_t, _mat); _t.location = _tip + _off + _drop; _t.rotation_euler = cam.rotation_euler
    if _i == 1 and _PULL >= 2:  # leader from the carrying label (void, upper-left) to the Y tip inside the fan
        _cu = bpy.data.curves.new('axis_label_leader', 'CURVE'); _cu.dimensions = '3D'; _cu.bevel_depth = 0.020; _cu.bevel_resolution = 2
        _sp = _cu.splines.new('POLY'); _sp.points.add(1)
        # leader runs in FRONT of the fan (camera side, -Y) from the label's right edge to the Y tip,
        # so it is not buried behind concept arrows and survives 390px (reviewer 7/10 fault 1)
        _a = _tip + Vector((-1.10, -0.60, 1.00)) + Vector((0.58, -0.45, -0.02))
        _b = _tip + Vector((0, -0.45, 0))
        _sp.points[0].co = (*_a, 1); _sp.points[1].co = (*_b, 1)
        _lo = bpy.data.objects.new('axis_label_leader', _cu); sc.collection.objects.link(_lo); _cu.materials.append(_am)
        sphere('axis_label_ytip_ring', _b, 0.070, _am)  # visible Y-tip marker in front of the fan (survives 390px)
print('AXIS_LABELS pull', _PULL, [x[0] for x in _AXIS_LABELS[:_PULL]])

# ---------------- animation: lever pull -> spin -> stop L to R ----------------
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 72
def key_lever(f, deg):
    LP.rotation_euler = (math.radians(deg), 0, 0); LP.keyframe_insert('rotation_euler', index=0, frame=f)
key_lever(1, 8); key_lever(6, 8); PULL = -float(os.environ.get('SLOT_PULL', 62)); key_lever(12, PULL); key_lever(22, PULL); key_lever(32, 8)   # iter8: forward/down toward viewer
a_rest = REST_IDX * STEP
for i, piv in enumerate(reels):
    stop = 44 + i * 8
    a_land = LAND_IDX * STEP + 2 * math.pi * (4 + i)
    # spin direction: reel top moves toward the viewer (classic): angle decreases -> use negative turns
    a_land = LAND_IDX * STEP - 2 * math.pi * (4 + i)
    kf = [(1, a_rest), (11, a_rest), (16, a_rest - 1.2), (stop - 5, a_land + 1.6), (stop, a_land)]
    for f, v in kf:
        piv.rotation_euler = (v, 0, 0); piv.keyframe_insert('rotation_euler', index=0, frame=f)
for o in [LP] + reels:
    fc = o.animation_data.action.fcurves[0]
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
for piv in reels:
    kps = piv.animation_data.action.fcurves[0].keyframe_points
    kps[2].interpolation = 'LINEAR'
    kps[3].interpolation = 'BACK'; kps[3].easing = 'EASE_OUT'; kps[3].back = 1.2
    kps[1].interpolation = 'SINE'; kps[1].easing = 'EASE_IN'
lfc = LP.animation_data.action.fcurves[0].keyframe_points
lfc[3].interpolation = 'BACK'; lfc[3].easing = 'EASE_OUT'; lfc[3].back = 1.6

# SLOT-SCENE-CACHE-1950: bake bevel/boolean modifiers once so motion steps don't re-run EXACT booleans.
if os.environ.get("SLOT_BAKE", "1") == "1":
    _dg = bpy.context.evaluated_depsgraph_get()
    for _o in [o for o in bpy.data.objects if o.type == 'MESH' and len(o.modifiers)]:
        _me = bpy.data.meshes.new_from_object(_o.evaluated_get(_dg), preserve_all_data_layers=True, depsgraph=_dg)
        _o.modifiers.clear(); _o.data = _me

# ---------------- render settings ----------------
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.015
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 8; cy.glossy_bounces = 5; cy.diffuse_bounces = 3; cy.transmission_bounces = 4; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 6
sc.render.resolution_x, sc.render.resolution_y = RW, RH; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 1.0
for _o in bpy.data.objects:
    _o.cycles.motion_steps = 7   # curved (not chord) rotation blur on reels/lever
sc.render.image_settings.file_format = 'PNG'

def still(f, name):
    _auto_mblur(f); sc.frame_set(f); sc.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)

def _moving(f):   # does any animated object move inside the shutter around frame f?
    anim = [o for o in bpy.data.objects if o.animation_data and o.animation_data.action]
    def mats(t):
        sc.frame_set(int(t), subframe=t - int(t)); return [o.matrix_world.copy() for o in anim]
    a, b = mats(f - 0.5), mats(f + 0.5)
    return any(max(abs(x - y) for rx, ry in zip(ma, mb) for x, y in zip(rx, ry)) > 1e-6 for ma, mb in zip(a, b))

def _auto_mblur(f):
    force = os.environ.get('SLOT_MBLUR')
    sc.render.use_motion_blur = (force == '1') if force in ('0', '1') else _moving(f)
    print('SLOT motion blur', 'ON' if sc.render.use_motion_blur else 'OFF', 'at frame', f)

def probe():
    from bpy_extras.object_utils import world_to_camera_view
    dg = bpy.context.evaluated_depsgraph_get()
    def under(o):
        while o:
            if o == M: return True
            o = o.parent
        return False
    for f in (1, 19, 72):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        xs, ys = [], []; kx = []
        for o in sc.objects:
            if o.type not in ('MESH', 'FONT') or o.hide_render or o.name.startswith('floor') or not under(o): continue
            for c in o.bound_box:
                v = world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)); xs.append(v.x * RW); ys.append((1 - v.y) * RH)
                if o.name.startswith('knob'): kx.append(v.x * RW)
        print('PROBE f%d x %.0f..%.0f  y %.0f..%.0f  centre %.3f  knob_x_max %.0f' % (f, min(xs), max(xs), min(ys), max(ys), (min(xs)+max(xs))/2/RW, max(kx)))
    # arrows/grid extent (objects not under M, not floor)
    xs = []
    for o in sc.objects:
        if o.type in ('MESH',) and not under(o) and o.name not in ('grid',):
            for c in o.bound_box:
                v = world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)); xs.append(v.x * RW)
    print('PROBE arrows x max %.0f' % max(xs))

def probe_tilt():
    # SLOT-CAMERA done-check: tilt of the cabinet's left/right front vertical edges on screen (deg from vertical)
    from bpy_extras.object_utils import world_to_camera_view
    sc.frame_set(1); bpy.context.view_layer.update()
    def px(v):
        c = world_to_camera_view(sc, cam, M.matrix_world @ Vector(v)); return (c.x * RW, (1 - c.y) * RH)
    z0, z1 = 0.12, 0.12 + H
    for nm, x in (('left', -W / 2), ('right', W / 2)):
        a, b = px((x, -D / 2, z0)), px((x, -D / 2, z1))
        print('TILT %s %.2f deg' % (nm, math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))))
if MODE == 'probe': probe(); probe_tilt()
if MODE == 'still1': still(1, 'frame_1_rest.png')
elif MODE == 'still2': still(19, 'frame_2_spin.png')
elif MODE == 'still3': still(72, 'frame_3_landed.png')
elif MODE == 'still4':
    # iter8 frame 4: B060 push-in framing on the reel window (the move itself is a JSON camera value later, not baked)
    sc.frame_set(72); bpy.context.view_layer.update()
    wc = M.matrix_world @ Vector((0, FY, WIN_Z))
    cam.constraints.clear(); cam.data.lens = float(os.environ.get('SLOT_CLOSE_LENS', 85))
    dist = float(os.environ.get('SLOT_CLOSE_DIST', 3.0))
    cam.location = (wc.x - 0.0, wc.y - dist, wc.z + 0.04); cam.rotation_euler = (math.radians(90), 0, 0)
    _auto_mblur(72); sc.frame_set(72)
    sc.render.filepath = os.path.join(OUT, 'frame_4_landed_closeup.png'); bpy.ops.render.render(write_still=True)
elif MODE == 'close3':
    cam.location = (1.6, -4.6, 2.05); tgt.location = (2.05, 0.6, 1.12); cam.data.lens = 35
    still(72, 'frame_3b_landed_close.png')
elif MODE == 'anim':
    sc.render.image_settings.file_format = 'FFMPEG'; sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'HIGH'; sc.render.filepath = os.path.join(OUT, 'slot_pull.mp4')
    bpy.ops.render.render(animation=True)
if MODE in ('blend', 'still3'):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'slot_v2.blend'))
