"""Arrow factory core (Blender side): the ONE arrow-family look + reusable primitives, driven by a small JSON spec.
Hadi 2026-12-20 05:13 (R-BLENDER-FACTORY) + 05:14 (ness ride as one long scene, halo, distance reveal, punch-through).

Look sources (copied, not reinvented): arrow tube/head/lit material + camera-relative key/rim/fill suns + fog-glow
compositor = U8 library renderer (u08_render_core.py, coordinator decision C6, itself = U5/U7 scene look);
joiner glass (transparent body, Fresnel rim) = U9 ride STYLE (ride6.py glass()); grid green = ride6 GREEN.

Per-object controls are OBJECT custom properties read by the shared materials through Attribute(OBJECT) nodes,
so a reveal/fade/halo change per frame never rebuilds a shader and every object of one style shares one material:
  fa_alpha      0..1   opacity multiplier (distance reveal and keyed fades write this)
  fa_halo_near  m      camera distance where the halo starts eating the object (0 = no halo)
  fa_halo_far   m      camera distance where it is fully gone (per pixel, so a long line sinks into the dark ahead)
  fa_half       m      grid half size; fa_edge 0..1 soft-edge width as fraction of half (grids only)
"""
import bpy, bmesh, math, json, os, hashlib
from mathutils import Vector, Matrix, Quaternion

VERSION = 'af-1'

def hexrgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]

# ---------------------------------------------------------------- materials (one per style+colour, shared)
_MATS = {}

def _attr(nt, name):
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = name; return a.outputs['Fac']

def _opacity(nt, edge=False):
    """fa_alpha x halo(view distance) [x soft grid edge] -> one opacity socket."""
    L = nt.links.new
    cam = nt.nodes.new('ShaderNodeCameraData')
    near, far = _attr(nt, 'fa_halo_near'), _attr(nt, 'fa_halo_far')
    # halo = 1 - clamp((d - near) / max(far - near, eps)); far <= 0 -> halo off (1)
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; L(cam.outputs['View Distance'], sub.inputs[0]); L(near, sub.inputs[1])
    span = nt.nodes.new('ShaderNodeMath'); span.operation = 'SUBTRACT'; L(far, span.inputs[0]); L(near, span.inputs[1])
    spn = nt.nodes.new('ShaderNodeMath'); spn.operation = 'MAXIMUM'; L(span.outputs[0], spn.inputs[0]); spn.inputs[1].default_value = 1e-4
    div = nt.nodes.new('ShaderNodeMath'); div.operation = 'DIVIDE'; div.use_clamp = True; L(sub.outputs[0], div.inputs[0]); L(spn.outputs[0], div.inputs[1])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L(div.outputs[0], inv.inputs[1])
    # smooth it (smoothstep look, no hard front)
    sm = nt.nodes.new('ShaderNodeMapRange'); sm.interpolation_type = 'SMOOTHSTEP'; L(inv.outputs[0], sm.inputs['Value'])
    on = nt.nodes.new('ShaderNodeMath'); on.operation = 'GREATER_THAN'; L(far, on.inputs[0]); on.inputs[1].default_value = 0.0
    # halo_eff = on ? sm : 1  ==  1 - on*(1-sm)
    oneminus = nt.nodes.new('ShaderNodeMath'); oneminus.operation = 'SUBTRACT'; oneminus.inputs[0].default_value = 1.0; L(sm.outputs['Result'], oneminus.inputs[1])
    gate = nt.nodes.new('ShaderNodeMath'); gate.operation = 'MULTIPLY'; L(on.outputs[0], gate.inputs[0]); L(oneminus.outputs[0], gate.inputs[1])
    halo = nt.nodes.new('ShaderNodeMath'); halo.operation = 'SUBTRACT'; halo.inputs[0].default_value = 1.0; L(gate.outputs[0], halo.inputs[1])
    op = nt.nodes.new('ShaderNodeMath'); op.operation = 'MULTIPLY'; L(halo.outputs[0], op.inputs[0]); L(_attr(nt, 'fa_alpha'), op.inputs[1])
    out = op.outputs[0]
    if edge:  # radial soft edge in the grid's own plane (object coords)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(tc.outputs['Object'], ln.inputs[0])
        rel = nt.nodes.new('ShaderNodeMath'); rel.operation = 'DIVIDE'; L(ln.outputs['Value'], rel.inputs[0]); L(_attr(nt, 'fa_half'), rel.inputs[1])
        e0 = nt.nodes.new('ShaderNodeMath'); e0.operation = 'SUBTRACT'; e0.inputs[0].default_value = 1.0; L(_attr(nt, 'fa_edge'), e0.inputs[1])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L(rel.outputs[0], mr.inputs['Value'])
        L(e0.outputs[0], mr.inputs['From Min']); mr.inputs['From Max'].default_value = 1.0
        mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
        op2 = nt.nodes.new('ShaderNodeMath'); op2.operation = 'MULTIPLY'; L(out, op2.inputs[0]); L(mr.outputs['Result'], op2.inputs[1])
        out = op2.outputs[0]
    return out

def material(style, col, strength=1.0):
    """style: lit (U8 library arrow: Principled + coat + small emission), emit (pure emission: origin cores, ticks),
    glass (U9 joiner: transparent body + Fresnel rim), grid (emission + soft radial edge)."""
    key = (style, tuple(round(c, 5) for c in col), round(strength, 4))
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new('fa_%s_%d' % (style, len(_MATS))); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if style == 'lit':
        e = nt.nodes.new('ShaderNodeBsdfPrincipled')
        e.inputs['Base Color'].default_value = col; e.inputs['Roughness'].default_value = 0.28; e.inputs['Metallic'].default_value = 0.0
        e.inputs['Emission Color'].default_value = col; e.inputs['Emission Strength'].default_value = 0.22 * strength
        e.inputs['Coat Weight'].default_value = 0.6; e.inputs['Coat Roughness'].default_value = 0.08
        surf = e.outputs[0]
    elif style == 'glass':
        fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.45
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = col; em.inputs[1].default_value = strength
        body = nt.nodes.new('ShaderNodeMath'); body.operation = 'MULTIPLY_ADD'; L(fr.outputs[0], body.inputs[0])
        body.inputs[1].default_value = 0.75; body.inputs[2].default_value = 0.25          # body 25 % + rim
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        L(body.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); surf = mx.outputs[0]
    else:  # emit, grid
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col; e.inputs[1].default_value = strength; surf = e.outputs[0]
    op = _opacity(nt, edge=(style == 'grid'))
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    L(op, mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(surf, mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    try: m.cycles.emission_sampling = 'NONE'   # emissive arrows light nothing visible on the void: no light sampling
    except Exception: pass
    _MATS[key] = m; return m

# ---------------------------------------------------------------- geometry (bmesh, one object per primitive)
def _props(ob, spec):
    ob['fa_alpha'] = float(spec.get('alpha', 1.0))
    h = spec.get('halo') or {}
    ob['fa_halo_near'] = float(h.get('near', 0.0)); ob['fa_halo_far'] = float(h.get('far', 0.0))
    ob['fa_half'] = float(spec.get('half', 1.0)); ob['fa_edge'] = float(spec.get('edge_soft', 0.0))
    ob['fa_id'] = spec['id']

def _link(name, bm, mat):
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

TUBE_SEG = 16

def _tube(bm, a, b, r, seg=None):
    seg = seg or TUBE_SEG
    a, b = Vector(a), Vector(b); d = b - a
    if d.length < 1e-6: return
    q = d.to_track_quat('Z', 'Y'); M = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length, matrix=M)

def _cone(bm, base, tip, r, seg=32):
    base, tip = Vector(base), Vector(tip); d = tip - base
    if d.length < 1e-6: return
    q = d.to_track_quat('Z', 'Y'); M = Matrix.Translation((base + tip) / 2) @ q.to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=0, depth=d.length, matrix=M)

def _polyarrow(bm, pts, r, head, grow=1.0):
    """pts polyline; head (len, radius) or None; grow 0..1 draws the arrow from pts[0] along its length."""
    P = [Vector(p) for p in pts]
    seglen = [(P[i+1] - P[i]).length for i in range(len(P) - 1)]; total = sum(seglen)
    if total < 1e-9 or grow <= 0: return
    keep = total * min(1.0, grow); Q = [P[0]]; acc = 0
    for i, s in enumerate(seglen):
        if acc + s >= keep: Q.append(P[i] + (P[i+1] - P[i]) * ((keep - acc) / max(s, 1e-9))); break
        Q.append(P[i+1]); acc += s
    if head:
        hl, hr = head; hl = min(hl, 0.5 * keep)
        end = Q[-1]; dv = (Q[-1] - Q[-2]).normalized(); shaft_end = end - dv * hl * 0.9
        S = Q[:-1] + [shaft_end]
        for i in range(len(S) - 1): _tube(bm, S[i], S[i+1], r)
        _cone(bm, end - dv * hl, end, hr)
    else:
        for i in range(len(Q) - 1): _tube(bm, Q[i], Q[i+1], r)

def bend_path(a, origin, axis, bend, n=24):
    """Joining line from far point a into origin: straight far away, curving steeply close in so it arrives along axis
    (the phantom-origin look, Hadi 23:48). bend 0 = straight; 1 = arrives fully along axis."""
    a, O, ax = Vector(a), Vector(origin), Vector(axis).normalized()
    L = (O - a).length; c = O - ax * L * 0.35 * bend           # quadratic Bezier control on the axis behind the origin side
    pts = []
    for i in range(n + 1):
        t = i / n; t2 = t ** 1.6                                 # spend samples near the origin where it bends
        pts.append(list((1 - t2) ** 2 * a + 2 * (1 - t2) * t2 * c + t2 ** 2 * O))
    return pts

def build_object(spec, base_dir='.'):
    """Create one primitive from its spec dict; returns the Blender object (or list)."""
    k = spec['kind']; col = hexrgb(spec.get('col', '#fff3c4')); st = float(spec.get('strength', 1.0))
    style = spec.get('style') or {'arrow': 'lit', 'arrows': 'lit', 'joiners': 'glass', 'grid': 'grid', 'glow': 'emit', 'dashes': 'lit'}.get(k, 'emit')
    mat = material(style, col, st); bm = bmesh.new()
    if k == 'arrow':
        _polyarrow(bm, spec['pts'], spec.get('r', 0.014), None if spec.get('nohead') else spec.get('head', [spec.get('r', 0.014) * 9, spec.get('r', 0.014) * 3.2]), spec.get('grow', 1.0))
    elif k == 'arrows':
        for it in spec['items']:
            r = it.get('r', spec.get('r', 0.014))
            _polyarrow(bm, it['pts'], r, None if it.get('nohead', spec.get('nohead')) else it.get('head', spec.get('head', [r * 9, r * 3.2])), it.get('grow', spec.get('grow', 1.0)))
    elif k == 'joiners':
        # n lines from far directions into a local origin, perpendicular to the ridden axis (they lie across it) and
        # bending into the axis near the origin; punch-through keeps them perpendicular on the far side too
        O = Vector(spec['origin']); ax = Vector(spec.get('axis', (0, 1, 0))).normalized()
        u = ax.orthogonal().normalized(); v = ax.cross(u).normalized(); n = int(spec.get('n', 12)); R = float(spec.get('length', 60.0))
        import random; rnd = random.Random(spec.get('seed', 7)); r = spec.get('r', 0.03)
        for i in range(n):
            th = 2 * math.pi * (i + rnd.uniform(-0.3, 0.3)) / n
            a = O + (u * math.cos(th) + v * math.sin(th)) * R + ax * rnd.uniform(-1, 1) * R * spec.get('spread', 0.1)
            pts = bend_path(a, O, ax if spec.get('bend', 0) else (O - a), spec.get('bend', 0.0))
            _polyarrow(bm, pts, r, None if spec.get('nohead', True) else [r * 9, r * 3.2], spec.get('grow', 1.0))
    elif k == 'grid':
        half = float(spec.get('half', 10)); n = int(spec.get('n', 10)); r = spec.get('r', 0.02)
        for i in range(-n, n + 1):
            t = half * i / n
            _tube(bm, (t, -half, 0), (t, half, 0), r, 8); _tube(bm, (-half, t, 0), (half, t, 0), r, 8)
    elif k == 'glow':
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=spec.get('r', 0.05), matrix=Matrix.Translation(Vector(spec['c'])))
    elif k == 'dashes':
        a0, a1 = Vector(spec['from']), Vector(spec['to']); n = int(spec.get('n', 30))
        for j in range(0, n, 2): _tube(bm, a0.lerp(a1, j / n), a0.lerp(a1, (j + 1) / n), spec.get('r', 0.01), 8)
    elif k == 'card':
        bm.free(); return card(spec, base_dir)
    else:
        bm.free(); raise ValueError('unknown kind ' + k)
    ob = _link('fa_' + spec['id'], bm, mat)
    if k == 'grid':   # grid is built in its own XY plane, then placed with its normal
        nrm = Vector(spec.get('normal', (0, 0, 1))).normalized()
        ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = nrm.to_track_quat('Z', 'Y'); ob.location = spec.get('center', (0, 0, 0))
    _props(ob, spec); return ob

def card(spec, base_dir='.'):
    """Camera-facing tag card: an image plane kept face-on by a Track-To constraint to the camera (same camera, so it
    re-projects per frame; lettering stays a 2D asset, as R-KIND allows for face-on text)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=spec['pos']); ob = bpy.context.object; ob.name = 'fa_' + spec['id']
    img = bpy.data.images.load(os.path.join(base_dir, spec['image']), check_existing=True)
    h = float(spec.get('height', 1.0)); ob.scale = (h * img.size[0] / max(1, img.size[1]), h, 1)
    m = bpy.data.materials.new('fa_card_' + spec['id']); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = float(spec.get('strength', 1.0)); L(tx.outputs['Color'], e.inputs[0])
    op = _opacity(nt); mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L(op, mul.inputs[0]); L(tx.outputs['Alpha'], mul.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    L(mul.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    try: m.cycles.emission_sampling = 'NONE'
    except Exception: pass
    ob.data.materials.append(m)
    c = ob.constraints.new('TRACK_TO'); c.target = bpy.context.scene.camera; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    _props(ob, spec); return ob

# ---------------------------------------------------------------- scene, camera, lights, compositor
def scene_setup(render):
    global TUBE_SEG; TUBE_SEG = int(render.get('tube_segments', 16))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = int(min(64, render.get('samples', 16))); sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = bool(render.get('denoise', True))
    sc.render.resolution_x, sc.render.resolution_y = render.get('res', (1280, 720)); sc.render.resolution_percentage = 100
    sc.render.film_transparent = bool(render.get('transparent', True)); sc.render.use_motion_blur = False
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = tuple(render.get('void_linear', (0.0035, 0.0045, 0.006))) + (1,); bg.inputs[1].default_value = 1
    g = render.get('glow') or {}
    sc.use_nodes = g.get('mix', 0.0) > -1.0
    if sc.use_nodes:
        nt = sc.node_tree; nt.nodes.clear()
        rl = nt.nodes.new('CompositorNodeRLayers'); gl = nt.nodes.new('CompositorNodeGlare'); comp = nt.nodes.new('CompositorNodeComposite')
        gl.glare_type = 'FOG_GLOW'; gl.quality = 'HIGH'; gl.threshold = g.get('thr', 0.5); gl.size = g.get('size', 8); gl.mix = g.get('mix', 0.0)
        nt.links.new(rl.outputs[0], gl.inputs[0]); nt.links.new(gl.outputs[0], comp.inputs[0])
    cam = bpy.data.cameras.new('fa_cam'); co = bpy.data.objects.new('fa_cam', cam); sc.collection.objects.link(co); sc.camera = co
    cam.clip_start = render.get('clip_start', 0.1); cam.clip_end = render.get('clip_end', 20000.0)
    suns = []
    for name, e, ang in (('key', 3.2, 4.0), ('rim', 2.4, 2.0), ('fill', 0.6, 20.0)):
        ld = bpy.data.lights.new('fa_' + name, 'SUN'); ld.energy = e * render.get('light', 1.0); ld.angle = math.radians(ang)
        ob = bpy.data.objects.new('fa_' + name, ld); sc.collection.objects.link(ob); ob.rotation_mode = 'QUATERNION'; suns.append(ob)
    return sc, co, suns

def place_camera(co, suns, key):
    """key: {eye, target, up, lens}. Same look-at maths and camera-relative suns as u08_render_core."""
    eye, tgt = Vector(key['eye']), Vector(key['target']); f = (tgt - eye).normalized()
    u = Vector(key.get('up', (0, 0, 1)))
    if abs(f.dot(u.normalized())) > 0.9: u = Vector((0, 1, 0))
    x = f.cross(u).normalized(); y = x.cross(f).normalized()
    co.location = eye; co.rotation_mode = 'QUATERNION'; co.rotation_quaternion = Matrix((x, y, -f)).transposed().to_quaternion()
    if key.get('roll'): co.rotation_quaternion = co.rotation_quaternion @ Matrix.Rotation(math.radians(key['roll']), 4, 'Z').to_quaternion()
    co.data.lens = key.get('lens', 50)
    up = Vector((0, 0, 1)) if abs(f.z) < 0.9 else Vector((0, 1, 0)); lx = f.cross(up).normalized(); ly = lx.cross(f).normalized()
    for ob, d in zip(suns, ((-lx * 0.7 + ly * 0.8 + f * 0.6), (lx * 0.5 + ly * 0.3 - f * 1.0), (lx * 0.8 - ly * 0.4 + f * 0.5))):
        ob.rotation_quaternion = (-d.normalized()).to_track_quat('-Z', 'Y')
