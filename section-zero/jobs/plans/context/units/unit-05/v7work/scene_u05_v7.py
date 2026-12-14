"""v7 (UPDF-99-U05-V7, 2026-12-14): + shot 'colmap':'film' (fan/speed kinds colour each arrow by its BOAT WORD with the
print/film colour colp[word] = the colour P120/P121 already use, so one colour map runs through the whole unit: F7);
+ shot 'photos' (list of photo planes, P104 both kept prints); + shot 'frames' (ghost print-frame rectangles of lit
tubes, F8); + straight 'avg_frac' (average grows from the far origin, F14) and 'avg_only_alpha'; + shot 'axes' partial growth
is just a shorter 'to'. Everything else identical to v6c.
v6c (fix round 2, 2026-12-13): + shot 'fade' for kind straight = [full_len, fade_len, steps]: each shaft is solid only
for full_len behind its cone, then steps segments fade alpha/strength to nothing; the far origin sphere is skipped.
v6b (fix round 1, 2026-12-13): + kind 'custom' (explicit arrows list, P120 camera match), shot 'transparent',
shot 'gcore' (phantom global-origin sphere size; 0 = hidden, P114), shot 'proj_extra' (named world points projected).
Unit 5 storyboard v5 (P12-P27 re-rendered on the FILM held-frame arrangement; see FILM LAYOUT below). Based on v4 — real 3D panels rendered in Blender (Cycles CPU) from seeded data.
Run: blender -b --disable-autoexec --python scene_u05_v4.py -- <shots.json> <outdir> [panel,panel,...]

Hadi review 2026-12-13 03:47 EST: no 2D fans, no flat planes/shaded areas, arrows are proper 3D geometry
(tube shafts + cone heads, emissive, film glow), local-space bending defined by equations near the local origin,
style = film P10-P12 (dark void, glowing coloured arrows, soft halo at origin).

DATA (data_u05_v4.json, documented there): 13 boat words, (size, history) read from the B033 photograph
(J0065-snapshot-6322.webp, origin px (603,343)), speed = seeded/assigned values; colours = film b052 palette.
World axes: size -> +X, history -> +Y, speed -> +Z (tray plane = XY, speed stands up out of it).

BEND EQUATION (P17, local origin O_l, shared axis a, unit direction d_i, length R):
  stem  s in [-L,0]:  p_i(s) = O_l + s*a + delta_i * (1 + s/L)^0 ... (stems parallel, lateral offset delta_i = eps*perp(d_i))
  bend  t in [0,1]:   cubic Hermite  p_i(t) = h00(t) P0 + h10(t) m0 a + h01(t) P1 + h11(t) m1 d_i
          P0 = O_l + delta_i, P1 = O_l + R d_i, m0 = k0 R (k0=0.35), m1 = k1 R (k1=0.9)
          h00=2t^3-3t^2+1, h10=t^3-2t^2+t, h01=-2t^3+3t^2, h11=t^3-t^2
  -> tangent a at the local origin (continuous with the shared stem), tangent d_i at the tip; with k0 small the
     curvature is concentrated right after the local origin, so arrows run together and split only near it.
FILM LAYOUT (v5, P12-P27): tip_i = T0 + along_i*a + k*(Dc-along_i)/Dc*(film_x_i*Y + film_z_i*Z), film px from staging
  spaces.b052 tip-* (head-on, 1 unit = 1 px), k = film_k, Dc = film_cam_D (P12 eye distance), along_i = v4 speed*R. The (Dc-along)/Dc factor
  keeps the head-on projection from the P12 camera exactly the film's pattern (scaled), while the tips keep real depth.
STRAIGHT (P13-P16, P21-P25): far origin F = T0 - D*a; arrow i = straight segment F -> T0 + R*d_i (real geometry;
  the head-on film view P10-P12 is the same set seen down the axis).
"""
import bpy, sys, json, math, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index('--') + 1:]
SHOTS = json.load(open(argv[0])); OUT = argv[1]
ONLY = set(argv[2].split(',')) if len(argv) > 2 and argv[2] else None
DATA = json.load(open(os.path.join(os.path.dirname(argv[0]), 'data_u05_v6.json')))
os.makedirs(OUT, exist_ok=True)

def hexrgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]

MATS = {}
def emis(col, strength=3.0, alpha=1.0, lit=False):
    """lit=True (fresh check v6, 2026-12-13): shaded Principled surface (key + rim light give a highlight side and a
    shadow side across every shaft) with a small emission so the film glow/halo stays. lit=False: pure emission
    (origin cores, photo)."""
    key = (tuple(col), strength, alpha, lit)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m%d' % len(MATS)); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    if lit:
        e = nt.nodes.new('ShaderNodeBsdfPrincipled')
        e.inputs['Base Color'].default_value = col; e.inputs['Roughness'].default_value = 0.28
        e.inputs['Metallic'].default_value = 0.0
        e.inputs['Emission Color'].default_value = col; e.inputs['Emission Strength'].default_value = 0.22 * strength
        e.inputs['Coat Weight'].default_value = 0.6; e.inputs['Coat Roughness'].default_value = 0.08
    else:
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col; e.inputs[1].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if alpha < 1:
        t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs[0].default_value = alpha
        nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    else:
        nt.links.new(e.outputs[0], o.inputs[0])
    MATS[key] = m; return m

def lights(cam, target, shot):
    """Camera-relative key (upper-left, in front) + rim (behind the subject) + soft fill, so tubes read round."""
    f = (Vector(target) - cam.location).normalized(); up = Vector((0, 0, 1)) if abs(f.z) < 0.9 else Vector((0, 1, 0))
    x = f.cross(up).normalized(); y = x.cross(f).normalized()
    def sun(name, d, e, ang=4.0):
        ld = bpy.data.lights.new(name, 'SUN'); ld.energy = e; ld.angle = math.radians(ang)
        ob = bpy.data.objects.new(name, ld); bpy.context.collection.objects.link(ob)
        ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = (-d.normalized()).to_track_quat('-Z', 'Y'); return ob
    k = shot.get('light', 1.0)
    sun('key', (-x * 0.7 + y * 0.8 + f * 0.6), 3.2 * k)      # light travels from upper-left-front into the scene
    sun('rim', (x * 0.5 + y * 0.3 - f * 1.0), 2.4 * k, 2.0)  # from behind -> bright edge
    sun('fill', (x * 0.8 - y * 0.4 + f * 0.5), 0.6 * k, 20.0)

def tube(points, radius, mat):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for p, q in zip(sp.points, points): p.co = (q[0], q[1], q[2], 1)
    ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(mat); return ob

def cone(base, tip, radius, mat):
    base, tip = Vector(base), Vector(tip); d = tip - base; L = d.length
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=radius, radius2=0, depth=L, location=(base + tip) / 2)
    ob = bpy.context.object; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    ob.data.materials.append(mat); return ob

def sphere(c, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=24, ring_count=12)
    bpy.context.object.data.materials.append(mat); return bpy.context.object

def arrow(points, col, r=0.014, strength=1.0, head=None, alpha=1.0, lit=True):
    """points: polyline (3D). head: (length, radius) of the cone at the last point."""
    m = emis(col, strength, alpha, lit)
    pts = [Vector(p) for p in points]
    hl, hr = head or (r * 9, r * 3.2)
    end = pts[-1]; dirv = (pts[-1] - pts[-2]).normalized()
    # trim shaft so the cone sits on it
    acc = 0; cut = len(pts) - 1
    while cut > 0 and (end - pts[cut - 1]).length < hl: cut -= 1
    shaft = pts[:cut] + [end - dirv * hl * 0.9]
    if len(shaft) >= 2: tube(shaft, r, m)
    cone(end - dirv * hl, end, hr, m)

def plane_img(path, center, w, h, rot, strength=1.0, alpha=1.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=center)
    ob = bpy.context.object; ob.scale = (w, h, 1); ob.rotation_euler = rot
    m = bpy.data.materials.new('img'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(path)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(tx.outputs[0], e.inputs[0])
    if alpha < 1:
        t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    else: nt.links.new(e.outputs[0], o.inputs[0])
    ob.data.materials.append(m); return ob

def setup(shot):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.curves): bpy.data.curves.remove(c)
    for l in list(bpy.data.lights): bpy.data.lights.remove(l)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = shot.get('samples', 48); sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = shot.get('res', (1280, 720)); sc.render.film_transparent = bool(shot.get('transparent', False))
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.0035, 0.0045, 0.006, 1); bg.inputs[1].default_value = 1
    # compositor: soft film glow
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers'); g = nt.nodes.new('CompositorNodeGlare')
    g.glare_type = 'FOG_GLOW'; g.quality = 'HIGH'; g.threshold = shot.get('glow_thr', 0.5); g.size = shot.get('glow_size', 8); g.mix = shot.get('glow_mix', 0.0)
    comp = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(rl.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], comp.inputs[0])
    # camera
    cam = bpy.data.cameras.new('cam'); cam.lens = shot.get('lens', 50); co = bpy.data.objects.new('cam', cam)
    bpy.context.collection.objects.link(co); sc.camera = co
    co.location = shot['eye']; f = (Vector(shot['target']) - Vector(shot['eye'])).normalized()
    u = Vector(shot.get('up', (0, 0, 1)))
    if abs(f.dot(u.normalized())) > 0.9: u = Vector((0, 1, 0))
    x = f.cross(u).normalized(); y = x.cross(f).normalized()
    M = Matrix((x, y, -f)).transposed()
    co.rotation_mode = 'QUATERNION'; co.rotation_quaternion = M.to_quaternion()
    if shot.get('roll'): co.rotation_quaternion = co.rotation_quaternion @ Matrix.Rotation(math.radians(shot['roll']), 4, 'Z').to_quaternion()
    cam.clip_end = 1000
    lights(co, shot['target'], shot)
    return sc, co

W = DATA['words']
COLP = {w['film_word']: w['col'] for w in W}   # v7: print/film colour per boat word
def wcol(wd, shot):
    if shot.get('colmap') == 'film': return COLP[wd['name']]
    return wd.get('col_v4', wd['col']) if shot.get('col_v4') else wd['col']
def vec(wd, speed_on=True, zscale=1.0):
    s = DATA['scale']
    return Vector((wd['size'] * s, wd['history'] * s, (wd['speed'] * s * zscale) if speed_on else 0))

def vmap(v, shot):
    """Straight/bend panels: the shared axis is +X, so the local differences (size, history, speed) are laid in the
    plane facing the axis: size -> +Y, history -> +Z, speed -> +X (along the axis). Seen head-on from +X (camera
    beyond the tips looking back to the far origin) this shows size to the right and history up = the photograph's
    pattern, unmirrored (fresh check v6: P13 must continue P12's head-on layout, P27 was mirrored)."""
    if not shot.get('remap', True): return v
    return Vector((v.z, v.x, v.y))

def tipvec(wd, shot):
    """v5: world offset of a tip from T0 / local origin on the film arrangement (axis +X, film x -> +Y, film z -> +Z)."""
    k = DATA['film_k']; Dc = DATA['film_cam_D']; R = shot.get('R', 1.6)
    al = wd['speed'] * R; f = (Dc - al) / Dc
    return Vector((al, wd['film_px'][0] * k * f, wd['film_px'][1] * k * f))

def hermite(P0, m0, P1, m1, n=40):
    out = []
    for k in range(n + 1):
        t = k / n; h00 = 2*t**3 - 3*t**2 + 1; h10 = t**3 - 2*t**2 + t; h01 = -2*t**3 + 3*t**2; h11 = t**3 - t**2
        out.append(P0 * h00 + m0 * h10 + P1 * h01 + m1 * h11)
    return out

def build(shot):
    sc, cam = setup(shot); kind = shot['kind']; proj = {}
    O = Vector(shot.get('origin', (0, 0, 0)))
    if shot.get('photo'):
        ph = shot['photo']; plane_img(ph['path'], ph['center'], ph['w'], ph['h'], ph.get('rot', (0, 0, 0)), ph.get('strength', 1.0), ph.get('alpha', 1.0))
    for ph in shot.get('photos', []):
        plane_img(ph['path'], ph['center'], ph['w'], ph['h'], ph.get('rot', (0, 0, 0)), ph.get('strength', 1.0), ph.get('alpha', 1.0))
    for fr in shot.get('frames', []):   # v7 F8: ghost print frame = rectangle of thin lit tubes
        c = Vector(fr['center']); u = Vector(fr['u']).normalized() * fr['w'] / 2; v = Vector(fr['v']).normalized() * fr['h'] / 2
        pts = [c - u - v, c + u - v, c + u + v, c - u + v, c - u - v]
        m = emis(hexrgb(fr.get('col', '#f0e6c8')), fr.get('strength', 1.2), fr.get('alpha', 0.5), True)
        for a0, a1 in zip(pts[:-1], pts[1:]): tube([a0, a1], fr.get('r', 0.01), m)
    if shot.get('axes'):
        for ax in shot['axes']:
            a = Vector(ax['from']); b = Vector(ax['to'])
            arrow([a, b], hexrgb(ax.get('col', '#f4f1e6')), r=ax.get('r', 0.012), strength=ax.get('strength', 2.2), head=ax.get('head'), lit=True)
            proj['axis-' + ax['name']] = list(world_to_camera_view(sc, cam, b + (b - a).normalized() * 0.15))[:2]
    if kind in ('fan', 'speed'):   # local arrows from one origin O (flat or with speed)
        zs = shot.get('zscale', 1.0); flat = kind == 'fan'
        for wd in W:
            v = vec(wd, not flat, zs); tip = O + v + Vector((0, 0, shot.get('zlift', 0)))
            st = shot.get('dim', {}).get(wd['name'], shot.get('strength', 1.0))
            arrow([O + Vector((0, 0, shot.get('zlift', 0))), tip], hexrgb(wcol(wd, shot)), r=shot.get('r', 0.014), strength=st)  # v5: P8/P9 keep the v4 photo colour map
            proj[wd['name']] = list(world_to_camera_view(sc, cam, tip))[:2]
            proj[wd['name'] + '@b'] = list(world_to_camera_view(sc, cam, tip - v.normalized() * 0.3))[:2]
            gl = shot.get('ghost_only')
            if shot.get('ghost') and not flat and abs(v.z) > 0.05 and (gl is None or wd['name'] in gl):   # faint flat position = where it was before speed
                g = O + vec(wd, False); arrow([O, g], hexrgb(wcol(wd, shot)), r=0.008, strength=0.5, alpha=0.35)
                # faint vertical link from the flat tip to the lifted tip
                n = 14
                for k in range(n):
                    if k % 2: continue
                    p0 = g.lerp(tip, k / n); p1 = g.lerp(tip, (k + 1) / n); tube([p0, p1], 0.005, emis(hexrgb(wcol(wd, shot)), 0.8, 0.6, True))
        sphere(O, shot.get('core', 0.05), emis(hexrgb('#fff3c4'), 12))
    if kind == 'straight':   # far origin F, arrows straight to tips around T0 (local ball seen from far)
        a = Vector(shot['axis']).normalized(); T0 = Vector(shot.get('T0', (0, 0, 0))); D = shot['D']; R = shot['R']
        F = T0 - a * D
        for wd in W:
            tip = T0 + tipvec(wd, shot)
            st = shot.get('dim', {}).get(wd['name'], shot.get('strength', 1.0))
            if shot.get('fade'):   # v6c P123: solid near the tip, fading into the dark behind; no meeting point drawn
                fl, fd, nst = shot['fade']; u = (tip - F).normalized(); s0 = tip - u * fl
                arrow([s0, tip], hexrgb(wd['col']), r=shot.get('r', 0.014), strength=st, head=shot.get('head'))
                for k in range(nst):
                    a0 = s0 - u * (fd * k / nst); a1 = s0 - u * (fd * (k + 1) / nst); al = 0.85 * (1 - (k + 0.5) / nst) ** 1.6
                    tube([a0, a1], shot.get('r', 0.014), emis(hexrgb(wd['col']), st * max(0.15, 1 - k / nst), max(0.03, al), True))
            else:
                arrow([F, tip], hexrgb(wd['col']), r=shot.get('r', 0.014), strength=st, head=shot.get('head'), alpha=shot.get('alpha', 1.0))  # v5: alpha<1 = the coloured arrows visibly dim (P22-P24, fresh v8 note)
            proj[wd['name']] = list(world_to_camera_view(sc, cam, tip))[:2]
            proj[wd['name'] + '@b'] = list(world_to_camera_view(sc, cam, tip - (tip - F).normalized() * 0.3))[:2]
        if shot.get('average'):
            avg = sum((tipvec(w, shot) for w in W), Vector()) / len(W)
            tip = T0 + avg
            av = shot['average']
            tip = F + (tip - F) * av.get('frac', 1.0)   # v7 F14: the average grows out of the far origin
            arrow([F, tip], hexrgb(av.get('col', '#fff6dc')), r=av.get('r', 0.05), strength=av.get('strength', 6), head=av.get('head'))
            proj['average'] = list(world_to_camera_view(sc, cam, tip))[:2]
            proj['average@b'] = list(world_to_camera_view(sc, cam, tip - (tip - F).normalized() * 0.3))[:2]
        if not shot.get('fade'): sphere(F, shot.get('core', 0.12), emis(hexrgb('#fff3c4'), 14))
        proj['far_origin'] = list(world_to_camera_view(sc, cam, F))[:2]
    if kind == 'bend':
        a = Vector(shot['axis']).normalized(); L = shot['L']; R = shot['R']; eps = shot.get('eps', 0.025)
        k0, k1 = shot.get('k0', 0.35), shot.get('k1', 0.9)
        mean = sum((tipvec(w, shot) for w in W), Vector()) / len(W)
        lat_min = shot.get('lat_min', 0.5)
        for wd in W:
            # differentiating direction = this word minus the shared part (mean), so the 13 directions surround the
            # local origin in 3D (up, down, back, sideways) instead of all leaning one way (v6: 7 of 13 fanned right).
            c = tipvec(wd, shot) - mean
            if wd['name'] in shot.get('dir_override', {}): c = Vector(shot['dir_override'][wd['name']])
            ax = c.dot(a); lat = c - a * ax
            ln = lat.normalized() if lat.length > 1e-6 else Vector((0, 0, 1))
            fa = max(-0.75, min(0.9, ax / max(c.length, 1e-6)))   # forward/back share, clamped
            fl = max(lat_min, math.sqrt(max(0.0, 1 - fa * fa)))
            d = (ln * fl + a * fa).normalized(); perp = ln
            delta = perp * eps
            stem = [O - a * L + delta, O + delta]
            bend = hermite(O + delta, a * k0 * R, O + d * R, d * k1 * R)
            arrow(stem + bend[1:], hexrgb(wd['col']), r=shot.get('r', 0.014), strength=shot.get('strength', 1.0))
            proj[wd['name']] = list(world_to_camera_view(sc, cam, O + d * R))[:2]
            proj[wd['name'] + '@b'] = list(world_to_camera_view(sc, cam, bend[-6]))[:2]
        sphere(O, shot.get('core', 0.05), emis(hexrgb('#fff3c4'), 12))
        proj['local_origin'] = list(world_to_camera_view(sc, cam, O))[:2]
    if kind == 'phantom':   # v6 item 5 (HADI_FEEDBACK 21:52): global origin G, marker M on the shared shaft;
        # behind M the bundle is ONE straight line; ahead of M the arrows restart from M and fan out.
        a = Vector(shot['axis']).normalized(); T0 = Vector(shot.get('T0', (0, 0, 0))); G = T0 - a * shot['D']; M = T0 + a * shot['m']
        mode = shot.get('mode', 'tips'); R = shot.get('R', 1.6); r = shot.get('r', 0.03)
        mean = sum((tipvec(w, shot) for w in W), Vector()) / len(W)
        for i, wd in enumerate(W):
            col = hexrgb(wd['col'])
            if shot.get('stem_solid', True) and (M - G).length > 0.05:
                ang = 2 * math.pi * i / len(W); off = Vector((0, math.cos(ang), math.sin(ang))) * r * 0.6
                tube([G + off, M + off], r, emis(col, shot.get('stem_strength', 1.0), shot.get('stem_alpha', 1.0), True))
            if mode == 'tips':
                tip = T0 + tipvec(wd, shot) * shot.get('spread', 1.0)
            else:   # local: the 13 short arrows in their three local directions (word minus shared mean)
                c = tipvec(wd, shot) - mean; ln = c.normalized() if c.length > 1e-6 else Vector((0, 0, 1))
                tip = M + ln * shot.get('Rl', 1.3)
            arrow([M, tip], col, r=r, strength=shot.get('strength', 1.0), head=shot.get('head'))
            proj[wd['name']] = list(world_to_camera_view(sc, cam, tip))[:2]
        if shot.get('gcore', 1) > 0: sphere(G, shot.get('core', 0.12), emis(hexrgb('#fff3c4'), 14))
        sphere(M, shot.get('mcore', shot.get('core', 0.12) * 0.85), emis(hexrgb('#fff3c4'), shot.get('mstrength', 7), shot.get('malpha', 0.75)))
        proj['global_origin'] = list(world_to_camera_view(sc, cam, G))[:2]; proj['marker'] = list(world_to_camera_view(sc, cam, M))[:2]
    for sp in shot.get('spheres', []):   # v6: extra origins (global origin, phantom origin copies)
        sphere(Vector(sp['c']), sp.get('r', 0.08), emis(hexrgb(sp.get('col', '#fff3c4')), sp.get('strength', 10)))
        proj['sphere-' + sp.get('name', '')] = list(world_to_camera_view(sc, cam, Vector(sp['c'])))[:2]
    for ds in shot.get('dashes', []):   # v6: dashed lit line (origin -> phantom origin)
        a0 = Vector(ds['from']); a1 = Vector(ds['to']); n = ds.get('n', 30); m = emis(hexrgb(ds.get('col', '#fff3c4')), ds.get('strength', 1.5), 1.0, True)
        for k in range(0, n, 2): tube([a0.lerp(a1, k / n), a0.lerp(a1, (k + 1) / n)], ds.get('r', 0.01), m)
    if kind == 'custom':   # v6b P120: explicit 3D arrows (fit_p120.json: tips on the speed print's camera rays)
        for ar in shot['arrows']:
            arrow([Vector(ar['from']), Vector(ar['to'])], hexrgb(ar['col']), r=ar.get('r', shot.get('r', 0.014)), strength=ar.get('strength', shot.get('strength', 1.0)), head=ar.get('head', shot.get('head')))   # v7: per-arrow r/strength/head
            proj[ar['name']] = list(world_to_camera_view(sc, cam, Vector(ar['to'])))[:2]
        if shot.get('core', 0.05) > 0: sphere(Vector(shot['origin']), shot.get('core', 0.05), emis(hexrgb('#fff3c4'), 12))
        proj['origin'] = list(world_to_camera_view(sc, cam, Vector(shot['origin'])))[:2]
    for nm, pt in shot.get('proj_extra', {}).items(): proj[nm] = list(world_to_camera_view(sc, cam, Vector(pt)))[:2]
    if shot.get('lift'):   # v6: flat fan drawn a hair above the photo plane so it reads as extracted from it
        pass
    sc.render.filepath = os.path.join(OUT, 'p%02d.png' % shot['panel'])
    bpy.ops.render.render(write_still=True)
    json.dump(proj, open(os.path.join(OUT, 'p%02d.proj.json' % shot['panel']), 'w'))

for shot in SHOTS:
    if ONLY and str(shot['panel']) not in ONLY: continue
    build(shot); print('RENDERED', shot['panel'], flush=True)
