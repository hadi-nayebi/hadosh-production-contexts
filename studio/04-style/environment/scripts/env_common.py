"""Environment team shared helpers: scene (the look's Cycles settings via lookdev's lscene), painted materials built on
EnvPaint, the compositor finish (Kuwahara 4-6 only to blend the material strokes), timed renders, sheet helpers.
Nothing here calls a random generator."""
import math
import os
import sys
import time
import json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.dirname(HERE)
STUDIO = '/home/claude/q4/wt/studio'
LOOKS = STUDIO + '/04-style/lookdev/scripts'
for p in (HERE, LOOKS):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy  # noqa: E402
import lscene as S  # noqa: E402
import env_paint as EP  # noqa: E402

D = S.D
A = S.A
RENDERS = os.path.join(ENV, 'renders')
FRAMES = os.path.join(ENV, 'frames')
BAKE = os.path.join(ENV, 'bake')
BLEND = os.path.join(ENV, 'blend')
for d in (RENDERS, FRAMES, BAKE, BLEND):
    os.makedirs(d, exist_ok=True)


def lin(c):
    if isinstance(c, str):
        v = D.lin(c)
        return (v[0], v[1], v[2], 1.0)
    if len(c) == 3:
        return (c[0], c[1], c[2], 1.0)
    return tuple(c)


def dvec(bearing, elev):
    b, e = math.radians(bearing), math.radians(elev)
    return (math.sin(b) * math.cos(e), math.cos(b) * math.cos(e), math.sin(e))


def scene(name, spp=16, pct=100, night=False, paint_sky=True, streaks=True):
    sc = S.scene(name, spp=spp, pct=pct, night=night)
    if streaks and not night:
        S.sky_streaks()
    if paint_sky:
        EP.paint_world()
    return sc


def paint_mat(name, base, key=(215.0, 38.0), up=(0.0, 0.0, 1.0), flow_view=0.0, obj_space=0.0, stroke_px=26.0,
              lens=28.0, haze_scale=1.0, base_socket=None, emit_add=None, **inputs):
    """an emission material: base colour (hex, tuple, or a builder fn(nt) -> socket) through EnvPaint, then the haze
    group, then Emission. emit_add(nt) -> colour socket is added after the haze (lit windows, glows).
    With ENV_FLAT=1 it returns the 'before' material (lookdev v1's smooth wrap-lambert) for before/after sheets."""
    if os.environ.get('ENV_FLAT') == '1':
        return flat_mat(name, base_socket if base_socket is not None else base, key=key, haze_scale=haze_scale)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N = nt.nodes
    N.clear()
    L = nt.links.new
    g = N.new('ShaderNodeGroup'); g.node_tree = EP.env_paint_group()
    if base_socket is not None:
        L(base_socket(nt), g.inputs['Base Color'])
    else:
        g.inputs['Base Color'].default_value = lin(base)
    g.inputs['Key Direction'].default_value = dvec(*key)
    g.inputs['Up'].default_value = up
    g.inputs['Flow From View'].default_value = flow_view
    g.inputs['Object Space'].default_value = obj_space
    g.inputs['Stroke Px'].default_value = stroke_px
    g.inputs['Lens'].default_value = lens
    for k, v in inputs.items():
        sock = g.inputs.get(k.replace('_', ' '))
        if sock is None:
            raise KeyError(k)
        if callable(v):
            L(v(nt), sock)
        else:
            sock.default_value = lin(v) if (sock.type == 'RGBA' and not isinstance(v, (int, float))) else v
    hz = N.new('ShaderNodeGroup'); hz.node_tree = A.haze_group(); hz.inputs['Scale'].default_value = haze_scale
    L(g.outputs['Color'], hz.inputs['Color'])
    col = hz.outputs['Color']
    if emit_add is not None:
        ad = N.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1.0
        L(col, ad.inputs[6]); L(emit_add(nt), ad.inputs[7])
        col = ad.outputs[2]
    em = N.new('ShaderNodeEmission')
    L(col, em.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial')
    L(em.outputs[0], o.inputs['Surface'])
    m['paint_group'] = g.name
    return m


def flat_mat(name, base, key=(215.0, 38.0), haze_scale=1.0, wrap=0.5):
    """the 'before' material: the lookdev v1 style, a smooth wrap-lambert pre-lit emission, no strokes"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; N.clear(); L = nt.links.new
    b = EP.NB(nt)
    geo = N.new('ShaderNodeNewGeometry')
    ndl = b.vmath('DOT_PRODUCT', geo.outputs['Normal'], dvec(*key))
    lam = b.math('DIVIDE', b.math('ADD', ndl, wrap), 1.0 + wrap, clamp=True)
    k = b.math('ADD', 0.45, b.math('MULTIPLY', lam, 0.75))
    rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = lin(base) if not callable(base) else (1, 1, 1, 1)
    src = base(nt) if callable(base) else rgb.outputs[0]
    col = b.vmath('SCALE', src, scale=k)
    hz = N.new('ShaderNodeGroup'); hz.node_tree = A.haze_group(); hz.inputs['Scale'].default_value = haze_scale
    L(col, hz.inputs['Color'])
    em = N.new('ShaderNodeEmission'); L(hz.outputs['Color'], em.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial'); L(em.outputs[0], o.inputs['Surface'])
    return m


def comp_tree(sc=None):
    sc = sc or bpy.context.scene
    ng = bpy.data.node_groups.new('comp_' + sc.name, 'CompositorNodeTree')
    sc.compositing_node_group = ng
    sc.render.use_compositing = True
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    return ng


def kuwahara(ng, sock, size=5.0):
    kw = ng.nodes.new('CompositorNodeKuwahara')
    kw.inputs['Type'].default_value = 'Anisotropic'
    kw.inputs['Size'].default_value = size
    kw.inputs['Uniformity'].default_value = 4
    kw.inputs['Sharpness'].default_value = 0.7
    kw.inputs['Eccentricity'].default_value = 1.4
    kw.inputs['High Precision'].default_value = os.environ.get('KW_HP', '0') == '1'
    ng.links.new(sock, kw.inputs['Image'])
    return kw.outputs[0]


def canvas_image(w, hgt):
    """canvas tooth laid AFTER the Kuwahara (the filter erases any tooth put into the materials): a 2 px hash grain
    plus 90 px blotches, the lookdev canvas recipe; soft-light at 0.35 so it shows in mids and lights"""
    name = 'canvas_%dx%d' % (w, hgt)
    im = bpy.data.images.get(name)
    if im:
        return im
    path = os.path.join(BAKE, name + '.png')
    if not os.path.exists(path):
        y, x = np.mgrid[0:hgt, 0:w].astype(np.float32)
        g = EP.hv(np.floor(x / 2), np.floor(y / 2), 3.0)
        b = EP.noise1(x / 90.0 + np.floor(y / 90.0) * 7.31, 5.0)
        v = np.clip(0.5 + 0.22 * (g - 0.5) + 0.18 * (b - 0.5), 0, 1)
        img = bpy.data.images.new(name, w, hgt, alpha=False)
        img.pixels.foreach_set(np.stack([v, v, v, np.ones_like(v)], -1)[::-1].astype(np.float32).ravel())
        img.filepath_raw = path
        img.file_format = 'PNG'
        img.save()
        bpy.data.images.remove(img)
    im = bpy.data.images.load(path)
    im.name = name
    im.colorspace_settings.name = 'Non-Color'
    return im


def paint_finish(ng, sock, size=4.0, canvas=0.35):
    """Kuwahara (size 4-6, only to blend the material strokes) then the canvas tooth"""
    sc = bpy.context.scene
    out = kuwahara(ng, sock, size) if size > 0 else sock
    if canvas > 0:
        w = sc.render.resolution_x * sc.render.resolution_percentage // 100
        hh = sc.render.resolution_y * sc.render.resolution_percentage // 100
        ci = ng.nodes.new('CompositorNodeImage'); ci.image = canvas_image(w, hh)
        mx = ng.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'SOFT_LIGHT'
        mx.inputs[0].default_value = canvas
        ng.links.new(out, mx.inputs[6]); ng.links.new(ci.outputs['Image'], mx.inputs[7])
        out = mx.outputs[2]
    return out


def finish(sc=None, size=4.0, rl_sock=None, ng=None):
    """Render Layers -> Kuwahara (size 4-6: blends the strokes the materials painted; it does not paint) -> output"""
    sc = sc or bpy.context.scene
    ng = ng or comp_tree(sc)
    if rl_sock is None:
        rl = ng.nodes.new('CompositorNodeRLayers')
        rl_sock = rl.outputs['Image']
    out = paint_finish(ng, rl_sock, size)
    go = ng.nodes.new('NodeGroupOutput')
    ng.links.new(out, go.inputs[0])
    return ng


def render(path, label=None):
    sc = bpy.context.scene
    import resource
    sc.render.filepath = path
    t0 = time.time()
    c0 = resource.getrusage(resource.RUSAGE_SELF)
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    c1 = resource.getrusage(resource.RUSAGE_SELF)
    cpu = (c1.ru_utime - c0.ru_utime) + (c1.ru_stime - c0.ru_stime)
    load = os.getloadavg()[0]
    # cpu / 4: the wall time this frame would take alone on the 4 cores (the character team shares them)
    print('RENDER %s %.1f s wall, %.1f s cpu/4 (load %.2f)' % (os.path.basename(path), dt, cpu / 4.0, load), flush=True)
    tj = os.path.join(RENDERS, 'times.json')
    d = json.load(open(tj)) if os.path.exists(tj) else {}
    d[label or os.path.basename(path)] = dict(seconds=round(dt, 2), cpu4=round(cpu / 4.0, 2), pct=sc.render.resolution_percentage,
                                               spp=sc.cycles.samples, load=round(load, 2),
                                               when=time.strftime('%m-%d %H:%M'))
    json.dump(d, open(tj, 'w'), indent=1)
    return dt


def relink_paint_lib():
    """swap this file's local painted-finish groups for the ones linked from blend/paint_lib.blend, so every asset
    and shot uses the one library copy (an update to paint_lib reaches them all)"""
    names = ('EnvPaint', 'EnvPaintSky', 'EnvStrokes', 'EnvJitter')
    local = {n: bpy.data.node_groups.get(n) for n in names}
    local = {k: v for k, v in local.items() if v is not None and v.library is None}
    if not local or not os.path.exists(EP.LIB):
        return
    with bpy.data.libraries.load(EP.LIB, link=True) as (src, dst):
        dst.node_groups = [n for n in src.node_groups if n in local]
    linked = {g.name: g for g in dst.node_groups if g is not None}
    for n, g in local.items():
        if n in linked:
            g.user_remap(linked[n])
    for n, g in local.items():
        if n in linked and g.users == 0:
            bpy.data.node_groups.remove(g)
    im = bpy.data.images.get('stroke_atlas')
    if im is not None and im.library is None and im.users == 0:
        bpy.data.images.remove(im)


def save_blend(path, pack=False, relink=True):
    bpy.context.preferences.filepaths.save_version = 0
    if relink:
        relink_paint_lib()
    if pack:
        bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    b1 = path + '1'
    if os.path.exists(b1):
        os.remove(b1)
    print('saved', path, '%.1f MB' % (os.path.getsize(path) / 1e6), flush=True)
