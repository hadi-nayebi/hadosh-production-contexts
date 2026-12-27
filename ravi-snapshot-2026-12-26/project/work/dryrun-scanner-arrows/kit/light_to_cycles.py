"""Convert a Units 5-6 scene from the inherited `light` CPU rasterizer to Cycles, keeping the light look.

Why (CYCLES-U56, Dec 24, 2026): one renderer film-wide. Units 1-4 render in Cycles with kit/render_preset.py.
`light` (unit5-ravi-v1/work/project/light) reads one RGBA colour per object, ignores shader nodes and instances,
and freezes mesh geometry when the renderer is created. That forced per-frame-keyed segment objects for grids and
fixed-count dashes. In Cycles the researched methods (GRID-METHOD.md: linked grid asset + Attribute(Instancer)
alpha, per-vertex fade, Geometry Nodes dashes evaluated every frame) work as written.

Method (standard Blender, no custom renderer):
- Objects: ONE shared material `LightLook` for every object (not one per object). It reads the object colour and
  alpha with the Object Info node and the custom properties `flat` / `bloom` with the Attribute node (type Object),
  and reproduces `light`'s shading formula (raster.cpp lines 149-157) in shader math as an Emission, mixed with
  Transparent BSDF by alpha. Emission + max_bounces 0 makes the image independent of scene lights, exactly as
  `light` is.
- Photo plates (`plate` property): one material per plate image: Image Texture -> Emission x object colour.
- World: `light`'s screen-space radial background (raster.cpp constructor, `rad0`, `rad1`, `halo`) rebuilt as a
  world shader on Texture Coordinate > Window, mixed by camera['interior'] / camera['halo'] through drivers.
- Bloom: the shader writes colour x alpha x bloom into a shader AOV `bloom`; the compositor blurs it three ways and
  adds 0.18 / 0.115 / 0.080 of each, like raster.cpp `resolve()`.
- Render settings: kit/render_preset.apply (Cycles, CPU, 3 samples, Standard view) — the Units 1-4 preset.

Sources: Blender 4.3 manual — Object Info node (Color, Alpha), Attribute node (Object type reads custom properties),
Emission / Transparent BSDF / Mix Shader, Texture Coordinate (Window), AOV Output node + View Layer shader AOVs,
compositor Blur node; Cycles light paths (max bounces). Look-match thresholds: kit/render_preset.LOOK_MATCH.
"""
import math
import bpy

SUN = (-0.574927, -0.269497, 0.772558)          # raster.cpp line 54 (world space)

def _srgb2lin(c):
    x = c / 255.0
    return x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4

RAD0 = [(0, 33, 60, 60), (64, 30, 59, 60), (100, 24, 55, 59), (125, 21, 54, 57), (155, 17, 50, 55), (203, 12, 47, 54),
        (270, 10, 42, 50), (330, 8, 39, 45), (400, 8, 36, 43), (480, 7, 33, 41), (540, 6, 32, 40), (600, 6, 30, 39),
        (700, 6, 29, 38), (820, 5, 25, 34)]                      # raster.cpp stops (last 20000 stop is off-frame)
GLOW = [(0, 255, 170, 65), (13, 241, 144, 50), (15, 205, 107, 32), (17, 181, 91, 30), (20, 158, 81, 35),
        (22, 142, 77, 38), (26, 120, 72, 43), (32, 99, 66, 47), (38, 83, 65, 49), (46, 68, 64, 53), (52, 55, 63, 56),
        (68, 44, 61, 59), (86, 35, 59, 60), (106, 23, 55, 58)]

# ---------------------------------------------------------------- node helpers
class G:
    def __init__(self, tree):
        self.t = tree; self.n = tree.nodes; self.l = tree.links
    def node(self, kind, **props):
        nd = self.n.new(kind)
        for k, v in props.items():
            setattr(nd, k, v)
        return nd
    def link(self, a, b):
        self.l.new(a, b)
    def math(self, op, a, b=None, clamp=False):
        nd = self.node('ShaderNodeMath', operation=op, use_clamp=clamp)
        self._in(nd.inputs[0], a)
        if b is not None:
            self._in(nd.inputs[1], b)
        return nd.outputs[0]
    def vmath(self, op, a, b=None):
        nd = self.node('ShaderNodeVectorMath', operation=op)
        self._in(nd.inputs[0], a)
        if b is not None:
            self._in(nd.inputs[1], b)
        return nd.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else nd.outputs['Vector']
    def _in(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.link(v, sock)
        else:
            sock.default_value = v
    def mixrgb(self, fac, a, b, blend='MIX'):
        nd = self.node('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        self._in(nd.inputs['Factor'], fac); self._in(nd.inputs[6], a); self._in(nd.inputs[7], b)
        return nd.outputs[2]
    def scale(self, vec, s):
        nd = self.node('ShaderNodeVectorMath', operation='SCALE')
        self._in(nd.inputs[0], vec); self._in(nd.inputs['Scale'], s)
        return nd.outputs['Vector']

def _ramp(g, fac, stops, rmax):
    nd = g.node('ShaderNodeValToRGB')
    cr = nd.color_ramp; cr.interpolation = 'LINEAR'; cr.color_mode = 'RGB'
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    for i, (r, R, Gc, B) in enumerate(stops):
        e = cr.elements[0] if i == 0 else cr.elements.new(r / rmax)
        e.position = r / rmax
        e.color = (_srgb2lin(R), _srgb2lin(Gc), _srgb2lin(B), 1.0)
    g._in(nd.inputs[0], fac)
    return nd.outputs['Color']

# ---------------------------------------------------------------- object material
def light_look_material():
    m = bpy.data.materials.get('LightLook')
    if m:
        return m
    m = bpy.data.materials.new('LightLook'); m.use_nodes = True
    g = G(m.node_tree); g.n.clear()
    oi = g.node('ShaderNodeObjectInfo')
    geo = g.node('ShaderNodeNewGeometry')
    flat = g.node('ShaderNodeAttribute', attribute_type='OBJECT', attribute_name='flat').outputs['Fac']
    bloom = g.node('ShaderNodeAttribute', attribute_type='OBJECT', attribute_name='bloom').outputs['Fac']
    look = geo.outputs['Incoming']                                  # unit vector toward the viewer
    n0 = geo.outputs['True Normal']                                 # face normal, like raster.cpp
    sgn = g.math('SIGN', g.vmath('DOT_PRODUCT', n0, look))         # flip n to face the viewer
    n = g.scale(n0, sgn)
    facing = g.math('MAXIMUM', g.vmath('DOT_PRODUCT', n, look), 0.0)
    facing = g.math('MINIMUM', facing, 1.0)
    diffuse = g.math('MAXIMUM', g.vmath('DOT_PRODUCT', n, SUN), 0.0)
    half = g.vmath('NORMALIZE', g.vmath('ADD', look, SUN))
    spec = g.math('POWER', g.math('MAXIMUM', g.vmath('DOT_PRODUCT', n, half), 0.0), 18.0)
    rim = g.math('SUBTRACT', 1.0, facing)
    k = g.math('ADD', 0.58, g.math('MULTIPLY', 0.44, diffuse))
    k = g.math('ADD', k, g.math('MULTIPLY', 0.055, facing))
    k = g.math('ADD', k, g.math('MULTIPLY', 0.22, g.math('MULTIPLY', rim, rim)))
    k = g.math('ADD', k, g.math('MULTIPLY', 0.09, spec))
    # col * k + (.18,.19,.20) * spec
    kv = g.node('ShaderNodeCombineXYZ'); g._in(kv.inputs[0], k); g._in(kv.inputs[1], k); g._in(kv.inputs[2], k)
    lit = g.vmath('MULTIPLY', oi.outputs['Color'], kv.outputs[0])
    sv = g.node('ShaderNodeCombineXYZ'); g._in(sv.inputs[0], g.math('MULTIPLY', .18, spec))
    g._in(sv.inputs[1], g.math('MULTIPLY', .19, spec)); g._in(sv.inputs[2], g.math('MULTIPLY', .20, spec))
    lit = g.vmath('ADD', lit, sv.outputs[0])
    isflat = g.math('GREATER_THAN', flat, 0.5)
    shade = g.mixrgb(isflat, lit, oi.outputs['Color'])
    alpha = g.math('MINIMUM', g.math('MAXIMUM', oi.outputs['Alpha'], 0.0), 1.0)
    # One-sided closed meshes: `light` keeps only the nearest surface of each object (raster.cpp put()), so the back
    # layer of a closed translucent mesh never shows. Standard Cycles method: Geometry > Backfacing drives a mix to
    # Transparent BSDF (Blender manual, Geometry node "Backfacing"; Cycles has no material backface-culling switch,
    # that setting is EEVEE/Workbench only). Applied only where the object is closed (`lightcull` = 1), so open cards
    # and planes stay two-sided as in `light`.
    cull = g.node('ShaderNodeAttribute', attribute_type='OBJECT', attribute_name='lightcull').outputs['Fac']
    keep = g.math('SUBTRACT', 1.0, g.math('MULTIPLY', geo.outputs['Backfacing'], g.math('GREATER_THAN', cull, 0.5)))
    alpha = g.math('MULTIPLY', alpha, keep)
    em = g.node('ShaderNodeEmission'); g._in(em.inputs['Color'], shade); em.inputs['Strength'].default_value = 1.0
    tr = g.node('ShaderNodeBsdfTransparent')
    mix = g.node('ShaderNodeMixShader'); g._in(mix.inputs[0], alpha)
    g.link(tr.outputs[0], mix.inputs[1]); g.link(em.outputs[0], mix.inputs[2])
    out = g.node('ShaderNodeOutputMaterial', target='ALL'); g.link(mix.outputs[0], out.inputs['Surface'])
    aov = g.node('ShaderNodeOutputAOV'); aov.aov_name = 'bloom'
    g._in(aov.inputs['Color'], g.scale(shade, g.math('MULTIPLY', alpha, bloom)))
    m.blend_method = 'BLEND'
    return m

def plate_material(src):
    """Photo plate: keep its Exposure image, show it unlit (x object colour, like light)."""
    img = src.node_tree.nodes['Exposure'].image
    name = 'LightPlate|' + img.name
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = G(m.node_tree); g.n.clear()
    tx = g.node('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Linear'
    oi = g.node('ShaderNodeObjectInfo')
    col = g.mixrgb(1.0, tx.outputs['Color'], oi.outputs['Color'], 'MULTIPLY')
    em = g.node('ShaderNodeEmission'); g._in(em.inputs['Color'], col)
    tr = g.node('ShaderNodeBsdfTransparent')
    mix = g.node('ShaderNodeMixShader'); g._in(mix.inputs[0], oi.outputs['Alpha'])
    g.link(tr.outputs[0], mix.inputs[1]); g.link(em.outputs[0], mix.inputs[2])
    out = g.node('ShaderNodeOutputMaterial'); g.link(mix.outputs[0], out.inputs['Surface'])
    return m

def _assign(obj, mat):
    if len(obj.material_slots) == 0:
        obj.data.materials.append(mat)
    for s in obj.material_slots:
        s.link = 'OBJECT'; s.material = mat

# ---------------------------------------------------------------- world
def light_world(scene):
    w = bpy.data.worlds.new('LightField'); w.use_nodes = True; scene.world = w
    g = G(w.node_tree); g.n.clear()
    tc = g.node('ShaderNodeTexCoord')
    sep = g.node('ShaderNodeSeparateXYZ'); g.link(tc.outputs['Window'], sep.inputs[0])
    W, H = scene.render.resolution_x, scene.render.resolution_y
    a = g.math('MULTIPLY', g.math('SUBTRACT', sep.outputs['X'], 0.5), W * 1280.0 / W)
    b = g.math('MULTIPLY', g.math('SUBTRACT', 0.5, sep.outputs['Y']), H * 1280.0 / W)   # y down, as raster
    rr = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', a, a), g.math('MULTIPLY', b, b)))
    rad0 = _ramp(g, g.math('DIVIDE', rr, 820.0), RAD0, 820.0)
    glow = _ramp(g, g.math('DIVIDE', rr, 106.0), GLOW, 106.0)
    inside = g.math('LESS_THAN', rr, 106.0001)
    halo = g.mixrgb(inside, rad0, glow)
    x0 = g.math('MULTIPLY', g.math('ADD', a, 36.0), .00165)
    y0 = g.math('MULTIPLY', g.math('ADD', b, 58.0), .0024)
    t = g.math('EXPONENT', g.math('MULTIPLY', -1.58, g.math('ADD', g.math('MULTIPLY', x0, x0), g.math('MULTIPLY', y0, y0))))
    dx = g.math('SUBTRACT', x0, .72); dy = g.math('SUBTRACT', y0, .64)
    u = g.math('EXPONENT', g.math('MULTIPLY', -2.5, g.math('ADD', g.math('MULTIPLY', dx, dx), g.math('MULTIPLY', dy, dy))))
    c0 = (_srgb2lin(4), _srgb2lin(12), _srgb2lin(23), 1); c1 = (_srgb2lin(11), _srgb2lin(37), _srgb2lin(48), 1)
    rad1 = g.mixrgb(t, c0, c1)
    uv = g.node('ShaderNodeCombineXYZ'); g._in(uv.inputs[0], g.math('MULTIPLY', u, .00027))
    g._in(uv.inputs[1], g.math('MULTIPLY', u, .00165)); g._in(uv.inputs[2], g.math('MULTIPLY', u, .0038))
    rad1 = g.vmath('ADD', rad1, uv.outputs[0])
    interior = g.node('ShaderNodeValue'); interior.name = interior.label = 'interior'
    haloamt = g.node('ShaderNodeValue'); haloamt.name = haloamt.label = 'halo'
    img = g.mixrgb(interior.outputs[0], rad0, rad1)
    img = g.vmath('ADD', img, g.scale(g.vmath('SUBTRACT', halo, rad0), haloamt.outputs[0]))
    bg = g.node('ShaderNodeBackground'); g._in(bg.inputs['Color'], img); bg.inputs['Strength'].default_value = 1.0
    out = g.node('ShaderNodeOutputWorld'); g.link(bg.outputs[0], out.inputs['Surface'])
    cam = scene.camera
    for node, key, dflt in ((interior, 'interior', 1.0), (haloamt, 'halo', 0.0)):
        fc = node.outputs[0].driver_add('default_value'); d = fc.driver; d.type = 'SCRIPTED'
        v = d.variables.new(); v.name = 'p'; v.type = 'SINGLE_PROP'
        v.targets[0].id_type = 'OBJECT'; v.targets[0].id = cam
        has_obj = key in cam.keys(); has_data = key in cam.data.keys()
        if has_obj:
            v.targets[0].data_path = '["%s"]' % key
        elif has_data:
            v.targets[0].id_type = 'CAMERA'; v.targets[0].id = cam.data; v.targets[0].data_path = '["%s"]' % key
        else:
            node.outputs[0].driver_remove('default_value'); node.outputs[0].default_value = dflt; continue
        d.expression = 'min(1,max(0,p))'
    return w

# ---------------------------------------------------------------- compositor bloom
BLOOM_MIX = (0.18, 0.115, 0.080)
# Triple/double box blurs at half resolution (raster.cpp resolve) -> Gaussian sigma in full-res px:
#  accent r=1 x3: var 3*(9-1)/12 = 2 -> sigma 1.414 half = 2.83 full
#  soft  += r=4 x2 (W/310): var 2 + 2*80/12 = 15.33 -> 3.92 half = 7.83 full
#  mist  += r=13 x3 (W/100): var 15.33 + 3*728/12 = 197.3 -> 14.05 half = 28.1 full
BLOOM_SIGMA = (2.83, 7.83, 28.1)

def bloom_compositor(scene, blur_ratio=None):
    vl = scene.view_layers[0]
    if 'bloom' not in [a.name for a in vl.aovs]:
        a = vl.aovs.add(); a.name = 'bloom'; a.type = 'COLOR'
    scene.use_nodes = True
    t = scene.node_tree; t.nodes.clear()
    rl = t.nodes.new('CompositorNodeRLayers')
    comp = t.nodes.new('CompositorNodeComposite')
    acc = rl.outputs['Image']
    for w, s in zip(BLOOM_MIX, BLOOM_SIGMA):
        bl = t.nodes.new('CompositorNodeBlur'); bl.filter_type = 'GAUSS'; bl.use_relative = False
        # blur_ratio = node size / measured sigma of Blender's Gaussian blur (impulse test, native_bench.py step A);
        # falls back to the uncalibrated 3-sigma assumption
        bl.size_x = bl.size_y = int(round((blur_ratio or 3.0) * s))
        t.links.new(rl.outputs['bloom'], bl.inputs['Image'])
        mul = t.nodes.new('CompositorNodeMixRGB'); mul.blend_type = 'ADD'; mul.inputs[0].default_value = w
        t.links.new(acc, mul.inputs[1]); t.links.new(bl.outputs[0], mul.inputs[2])
        acc = mul.outputs[0]
    t.links.new(acc, comp.inputs['Image'])

# ---------------------------------------------------------------- entry
def is_closed(obj, depsgraph):
    """True when every edge of the evaluated mesh is shared by exactly two faces (watertight)."""
    try:
        ev = obj.evaluated_get(depsgraph); me = ev.to_mesh()
    except Exception:
        return False
    try:
        if me is None or not me.polygons:
            return False
        cnt = [0] * len(me.edges)
        for lp in me.loops:
            cnt[lp.edge_index] += 1
        return all(c == 2 for c in cnt)
    finally:
        ev.to_mesh_clear()

def convert(scene, threads=2, bloom=True, cull_closed=False, blur_ratio=None):
    """Convert the open scene in place (never save over a production file). Returns a summary dict."""
    import importlib, sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import render_preset
    look = light_look_material()
    n = dict(objects=0, plates=0, lights_hidden=0, bloom_objects=0)
    dg = bpy.context.evaluated_depsgraph_get() if cull_closed else None
    n['closed_culled'] = 0
    for obj in scene.objects:
        if obj.type in {'LIGHT'}:
            obj.hide_render = True; n['lights_hidden'] += 1; continue
        if obj.type not in {'FONT', 'CURVE', 'MESH', 'SURFACE', 'META'}:
            continue
        if obj.get('plate', False) and obj.material_slots and obj.material_slots[0].material:
            _assign(obj, plate_material(obj.material_slots[0].material)); n['plates'] += 1
        else:
            _assign(obj, look)
        n['objects'] += 1
        if cull_closed and is_closed(obj, dg):
            obj['lightcull'] = 1.0; n['closed_culled'] += 1
        if float(obj.get('bloom', 0.0)) > 0:
            n['bloom_objects'] += 1
    light_world(scene)
    render_preset.apply(scene, threads=threads)
    scene.render.film_transparent = False
    scene.view_settings.look = 'None'; scene.view_settings.exposure = 0; scene.view_settings.gamma = 1
    if bloom and n['bloom_objects']:
        bloom_compositor(scene, blur_ratio)
    n['preset'] = [(k, ok) for k, ok, _ in render_preset.check(scene)]
    return n
