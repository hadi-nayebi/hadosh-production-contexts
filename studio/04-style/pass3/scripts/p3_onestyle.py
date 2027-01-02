"""One-style proof (pass 3, step 1): her typing in a window of the quay set at the KF01 framing, set and people in
one scene, one paint system, one light rule.

Set: the quay set (env_quay.build_set: fronts, trees, lamps, the quay wall, water with its mirror pass, cloud_v2)
plus her house just west of the hero block on the same quay line (front plane y = 16.5, facing the river): a
rusticated ground floor, her floor with the open window (louvred shutters open 25 deg off the wall, a deep reveal,
sill and surround), a balcony door with its balcony and flowers to the left (KF01), the floor above, the corner
and its side wall. Behind the window a real room (walls, floor, ceiling, shelf with books, plant, side table with
the lamp), desk, chair, laptop.
Light rule (the same for set and people): the set's painted key (sun 250 deg / 25 deg, lilac shadow tint, peach
lit tint); inside, the warm lamp; the laptop screen lights her face (KF01's point). People get the scene rig
(env_paint.set_char_rig): key from the lamp, the laptop as the point source, a warm rim, the set's tints.
Camera: 3/4, 30 deg east of the window axis, her on the right third, head ~170 px, lens 45 mm.
Usage: p3_onestyle.py OUT.png [--before] [--pct 100] [--spp 16] [--save FILE.blend]
--before: the characters' v3 files and materials (pass3/bake/old) lit by lights, as they were (the 'before')."""
import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3common as C  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

E, EP = C.E, C.EP
import env_kit as K  # noqa: E402
import env_quay as Q  # noqa: E402

OUT = sys.argv[1]
BEFORE = '--before' in sys.argv
PCT = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 100
SPP = int(sys.argv[sys.argv.index('--spp') + 1]) if '--spp' in sys.argv else 16
if BEFORE:
    C.CHAR_BLEND = C.BAKE + '/old'

FLOOR = 6.4          # her floor (ground floor 4.4 m above the quay top at 2.0)
WY = 16.5            # facade plane
SILL = FLOOR + 0.76  # desk height = sill height (KF01: the desk top runs at the sill)
TOP = FLOOR + 2.15
HW = 0.80            # half width of the opening
REV = 0.36           # reveal depth
KEY = Q.KEY3        # the quay set's low warm key (pass 3)


def pm(name, base, **kw):
    """env_common.paint_mat taking a hex or a base-colour builder"""
    if callable(base):
        return E.paint_mat(name, None, base_socket=base, **kw)
    return E.paint_mat(name, base, **kw)


def glow_fn(pos, col, radius, wrap=0.35):
    """emit_add builder: albedo-free warm light falling off from a point (wrapped N.L, 1/(1+(d/r)^2))"""
    def f(nt):
        b = EP.NB(nt)
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        d = b.vmath('SUBTRACT', tuple(pos), geo.outputs['Position'])
        dist = b.vmath('LENGTH', d)
        ndl = b.math('DIVIDE', b.math('ADD', b.vmath('DOT_PRODUCT', geo.outputs['Normal'], b.vmath('NORMALIZE', d)), wrap),
                     1.0 + wrap, clamp=True)
        q = b.math('DIVIDE', dist, radius)
        fall = b.math('DIVIDE', 1.0, b.math('ADD', 1.0, b.math('MULTIPLY', q, q)))
        k = b.math('MULTIPLY', ndl, fall)
        return b.vmath('SCALE', tuple(E.lin(col)[:3]), scale=k)
    return f


def her_house(kit, M):
    mb = kit.mb
    x0, x1 = -2.3, 4.0     # the corner 1.3 m past her window: beyond it the quay runs away west (KF01's view)
    # ground floor: rusticated, one shop window and a door (dark, unlit: it is her floor that lives)
    kit.wall_with_openings(x0, x1, WY, 2.0, FLOOR, [(-1.6, 0.6, 2.3, 5.2)], mat='wall_rust')
    kit.window(-0.5, WY, 2.3, 2.2, 2.9, False, 0, 98, 0, style='cap')
    mb.box('trim', x0, x1, WY - 0.18, WY, FLOOR - 0.22, FLOOR, 'swetb')          # string course
    kit.shadow_strip(x0, x1, WY, FLOOR - 0.22, 0.4)
    # her floor: her window (open, no glass) and the balcony door (lit room card) to its left
    door = (2.2, 3.1)      # the next opening east (out of frame right), lit
    kit.wall_with_openings(x0, x1, WY, FLOOR, FLOOR + 3.3, [(-HW, HW, SILL, TOP), (door[0], door[1], FLOOR + 0.02, FLOOR + 2.45)])
    kit.window(sum(door) / 2, WY, FLOOR + 0.02, door[1] - door[0], 2.43, True, 1, 98, 1, style='cap')
    # her window: reveal in the warm spill material, surround, sill, keystone cap
    s = 0.17
    for q in (((-HW, WY, SILL), (-HW, WY + REV, SILL), (-HW, WY + REV, TOP), (-HW, WY, TOP)),
              ((HW, WY + REV, SILL), (HW, WY, SILL), (HW, WY, TOP), (HW, WY + REV, TOP)),
              ((-HW, WY, TOP), (-HW, WY + REV, TOP), (HW, WY + REV, TOP), (HW, WY, TOP))):
        mb.quad('reveal', *q)
    mb.box('reveal', -HW - 0.02, HW + 0.02, WY - 0.02, WY + REV, SILL - 0.03, SILL, 't')
    mb.box('trim', -HW - s, -HW, WY - 0.07, WY, SILL, TOP + s, 'swet')
    mb.box('trim', HW, HW + s, WY - 0.07, WY, SILL, TOP + s, 'swet')
    mb.box('trim', -HW, HW, WY - 0.07, WY, TOP, TOP + s, 'stb')
    mb.box('trim', -HW - s - 0.14, HW + s + 0.14, WY - 0.20, WY, SILL - 0.13, SILL, 'swetb')
    kit.shadow_strip(-HW - s - 0.14, HW + s + 0.14, WY, SILL - 0.13, 0.42)
    mb.box('trim', -HW - s - 0.12, HW + s + 0.12, WY - 0.17, WY, TOP + s, TOP + s + 0.15, 'swetb')
    kit.shadow_strip(-HW - s - 0.12, HW + s + 0.12, WY, TOP + s, 0.3)
    # louvred shutters, open 25 deg off the wall (KF01): a frame and 17 slats each, tilted 30 deg
    for sx in (-1, 1):
        hx = sx * (HW + s)                      # hinge line
        a = math.radians(25.0)
        wdt = HW * 0.98
        ux, uy = sx * math.cos(a), -math.sin(a)  # along the shutter, away from the hinge
        nx, ny = -uy * sx, ux * sx               # its outward normal (toward -y)

        def P(t, z, off=0.0):
            return (hx + ux * t + nx * off * -1, WY - 0.03 + uy * t + ny * off * -1, z)
        th = 0.045
        for (t0, t1, z0, z1) in ((0.0, 0.07, SILL, TOP + s * 0.6), (wdt - 0.07, wdt, SILL, TOP + s * 0.6),
                                 (0.0, wdt, SILL, SILL + 0.08), (0.0, wdt, TOP + s * 0.6 - 0.08, TOP + s * 0.6),
                                 (0.0, wdt, (SILL + TOP) / 2 - 0.04, (SILL + TOP) / 2 + 0.04)):
            mb.quad('shutter_r', P(t0, z0, th), P(t1, z0, th), P(t1, z1, th), P(t0, z1, th))
            mb.quad('shutter_r', P(t1, z0, th), P(t1, z0, 0), P(t1, z1, 0), P(t1, z1, th))
        n = 17
        for k in range(n):
            zc = SILL + 0.10 + (TOP + s * 0.6 - SILL - 0.2) * (k + 0.5) / n
            hz = 0.5 * (TOP - SILL) / n * 0.95
            # a slat: top edge set back 0.03 (tilt), so its upper face catches the key and its lower edge shades
            mb.quad('slat', P(0.07, zc - hz, th * 0.9), P(wdt - 0.07, zc - hz, th * 0.9), P(wdt - 0.07, zc + hz, th * 0.2),
                    P(0.07, zc + hz, th * 0.2))
            mb.quad('slat_dk', P(0.07, zc - hz - 0.004, th * 0.9), P(wdt - 0.07, zc - hz - 0.004, th * 0.9),
                    P(wdt - 0.07, zc - hz - 0.02, th * 0.2), P(0.07, zc - hz - 0.02, th * 0.2))
    # the floor above: two windows, a cornice; the corner: quoins and the side wall
    kit.wall_with_openings(x0, x1, WY, FLOOR + 3.3, FLOOR + 6.6, [(-HW, HW, FLOOR + 4.0, FLOOR + 6.0), (door[0], door[1], FLOOR + 4.0, FLOOR + 6.0)])
    kit.window(0.0, WY, FLOOR + 4.0, 2 * HW, 2.0, False, 0, 98, 2, style='cap', shutters=True)
    kit.window(sum(door) / 2, WY, FLOOR + 4.0, door[1] - door[0], 2.0, True, 2, 98, 2, style='key', shutters=False)
    mb.box('trim', x0 - 0.2, x1, WY - 0.35, WY, FLOOR + 6.6, FLOOR + 6.9, 'swetb')
    kit.shadow_strip(x0, x1, WY, FLOOR + 6.6, 0.7)
    mb.quad('wall', (x0, WY + 12.0, 2.0), (x0, WY, 2.0), (x0, WY, FLOOR + 6.9), (x0, WY + 12.0, FLOOR + 6.9))
    for k in range(int((FLOOR + 6.6 - 2.0) / 0.55)):
        z = 2.0 + k * 0.55
        w = 0.55 if k % 2 == 0 else 0.35
        mb.box('trim', x0 - 0.05, x0 + w, WY - 0.05, WY + w, z + 0.02, z + 0.53, 'swetb')


def room_build(M):
    """the room behind her window: mauve walls warmed by the lamp (emission add), floor, ceiling, shelf + books,
    plant; everything pre-lit"""
    ry0, ry1 = WY + REV, WY + REV + 2.6
    rx0, rx1 = -1.6, 2.3
    # the lamp must show inside the opening at this camera (30 deg east): at depth d the opening shows x in
    # [-0.8 - 0.58 d, 0.8 - 0.58 d]; at d = 1.3 that is [-1.55, 0.05]
    lamp = Vector((-0.18, WY + REV + 0.95, FLOOR + 1.12))
    gl = glow_fn(lamp, '#FFB27A', 1.1)
    wallm = E.paint_mat('p3_roomwall', '#6E5266', key=KEY, Light_Mul=0.10, Light_Add=0.40, emit_add=gl,
                        Shadow_Tint=(0.62, 0.52, 0.72, 1.0), Value_Jitter=0.07, Stroke_Px=24.0, haze_scale=0.0)
    floorm = E.paint_mat('p3_roomfloor', '#5A3C3A', key=KEY, up=(0.0, 1.0, 0.0), Light_Mul=0.0, Light_Add=0.38,
                         emit_add=glow_fn(lamp, '#FF9A60', 0.8), haze_scale=0.0)
    D = E.D
    obs = []
    obs.append(D.mesh('p3_room', np.array([(rx0, ry0, FLOOR), (rx0, ry1, FLOOR), (rx0, ry1, FLOOR + 2.8), (rx0, ry0, FLOOR + 2.8),
                                           (rx1, ry1, FLOOR), (rx1, ry0, FLOOR), (rx1, ry0, FLOOR + 2.8), (rx1, ry1, FLOOR + 2.8)]),
                      [[0, 1, 2, 3], [4, 5, 6, 7], [1, 4, 7, 2]], mat=wallm))
    obs.append(D.mesh('p3_ceil', np.array([(rx0, ry0, FLOOR + 2.8), (rx0, ry1, FLOOR + 2.8), (rx1, ry1, FLOOR + 2.8), (rx1, ry0, FLOOR + 2.8)]),
                      [[3, 2, 1, 0]], mat=wallm))
    obs.append(D.mesh('p3_floor', np.array([(rx0, ry0, FLOOR), (rx1, ry0, FLOOR), (rx1, ry1, FLOOR), (rx0, ry1, FLOOR)]),
                      [[0, 1, 2, 3]], mat=floorm))
    return obs, lamp


def props_build(lamp):
    """desk, chair, laptop, lamp, shelf and books, plant: CharPaint flats (they obey the character rig: lamp key,
    laptop light) so the people and their furniture share one light"""
    import cposes as P
    import cmat
    stage = bpy.data.objects.new('p3_stage', None)
    bpy.context.scene.collection.objects.link(stage)
    parts = P.chair((0, 0.05), col='#5A3428') + P.desk((0, -0.40), size=(0.74, 0.46), col='#6E4632') + \
        P.laptop((0, -0.40), 0.73, col='#8C8AA4', screen_col='#FFF2DE', screen_str=2.2)
    for o in parts:
        o.parent = stage
    # lamp on a side table deeper in the room, right of her in frame (KF01)
    tbl = P.box('p3_sidetable', (lamp.x, lamp.y, FLOOR + 0.35), (0.45, 0.45, 0.7), '#5E3A2C')
    stem = P.cyl('p3_lampstem', (lamp.x, lamp.y, FLOOR + 0.70), (lamp.x, lamp.y, FLOOR + 1.02), 0.012, '#8A6A40')
    import bmesh
    sh = bpy.data.meshes.new('p3_shade'); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=24, radius1=0.15, radius2=0.09, depth=0.19)
    bm.to_mesh(sh); bm.free()
    shade = bpy.data.objects.new('p3_shade', sh); bpy.context.scene.collection.objects.link(shade)
    shade.location = (lamp.x, lamp.y, lamp.z)
    shade.data.materials.append(cmat.emit_material('p3_shade', '#FFD9A6', 2.4))
    # shelf and books on the back wall above her (KF01), colours by a fixed table
    by = WY + REV + 2.6 - 0.14
    shelf = P.box('p3_shelf', (-1.05, by, FLOOR + 1.78), (1.0, 0.22, 0.03), '#6A4030')
    cols = ['#8A3A3A', '#3A5A7A', '#C89A4A', '#5A7A4A', '#7A4A6A', '#D8C8A8', '#4A4A6A', '#A86A3A', '#6A8A8A', '#9A5A4A',
            '#B07050', '#4E6A8A']
    x = -1.52
    books = []
    for k, c in enumerate(cols):
        w = 0.04 + 0.012 * ((k * 7) % 3)
        hgt = 0.21 + 0.03 * ((k * 5) % 4)
        books.append(P.box('p3_book', (x + w / 2, by, FLOOR + 1.795 + hgt / 2), (w, 0.16, hgt), c, bevel=0.003))
        x += w + 0.005
    # a trailing plant on the shelf's right end: 14 leaf dabs on a fixed spiral
    leaves = []
    for k in range(14):
        a = k * 2.39996
        r = 0.05 + 0.012 * k
        leaves.append(P.box('p3_leaf', (-0.62 + r * math.cos(a) * 0.8, by - 0.05 - 0.02 * (k % 3), FLOOR + 1.86 - 0.035 * k),
                            (0.09, 0.02, 0.06), '#6C7E4E', bevel=0.01))
    return stage, parts, [tbl, stem, shade, shelf] + books + leaves


def main():
    sc = E.scene('onestyle', spp=SPP, pct=PCT)
    env = bpy.data.collections.new('ENV'); sc.collection.children.link(env)
    chars = bpy.data.collections.new('CHARS'); sc.collection.children.link(chars)
    before = set(o.name for o in bpy.data.objects)
    kit, obs = Q.build_set()
    M = K.materials()
    # her house with the kit's builder and materials, plus the window's warm spill (reveal and the stone round it)
    spill_pt = (0.0, WY + REV + 0.9, SILL + 0.55)
    M['reveal'] = pm('p3_reveal', K.ashlar('#C8A8B4', '#BEA0AE', '#A88A9C', 1.15, 0.42), key=KEY, lens=K.LENS,
                              haze_scale=0.10, emit_add=glow_fn(spill_pt, '#FF9E5E', 0.9, wrap=0.6), Value_Jitter=0.09)
    M['wall_spill'] = M['wall']
    M['shutter_r'] = E.paint_mat('p3_shutter', '#8C5A52', key=KEY, lens=K.LENS, haze_scale=0.10, Value_Jitter=0.07,
                                 emit_add=glow_fn(spill_pt, '#FF9E5E', 1.3, wrap=0.2))
    M['slat'] = E.paint_mat('p3_slat', '#93605A', key=KEY, lens=K.LENS, haze_scale=0.10, Value_Jitter=0.06,
                            emit_add=glow_fn(spill_pt, '#FF9E5E', 1.3, wrap=0.2))
    M['slat_dk'] = E.paint_mat('p3_slatdk', '#4A2E36', key=KEY, lens=K.LENS, haze_scale=0.10, Light_Mul=0.0, Light_Add=0.3)
    # the wall round her window takes the spill too (the stone glows warm round a lit room: review 3.1)
    wallsp = pm('p3_wallspill', K.ashlar('#BEA0B4', '#B396AB', '#9C8298', 1.15, 0.42), key=KEY, lens=K.LENS,
                         haze_scale=0.10, Value_Jitter=0.11, Break=0.22, Lit_Tint=(1.06, 0.95, 0.88, 1.0),
                         emit_add=glow_fn((spill_pt[0], WY + 0.3, spill_pt[2]), '#E8884E', 1.5, wrap=0.0))
    kit2 = K.Kit(M)
    her_house(kit2, M)
    # her floor strip in the spill wall
    house = kit2.build('herhouse')
    for o in house:
        if o.name == 'herhouse_wall':
            o.data.materials.clear(); o.data.materials.append(wallsp)
    room, lamp = room_build(M)
    wob = Q.water()
    Q.sky_band()
    C.collect_new(before, env)
    # character (appended) + props
    rig, coll = C.append_char('her', chars)
    import cposes as P
    stage, props, extra = props_build(lamp)
    P.typing(rig, seat_z=0.47, desk_z=0.73, lean=8, head_down=10, look=-8)
    P.set_expr(rig, smile=0.5, look=(0, -10))
    rig.parent = stage
    stage.location = (-0.58, WY + REV + 0.48, FLOOR)
    stage.rotation_euler = (0, 0, math.radians(60.0))
    bpy.context.view_layer.update()
    C.into(chars, props + extra + [stage])
    # camera: 30 deg east of the window axis, aimed so her head sits on the right third
    head = rig.matrix_world @ rig.pose.bones['head'].head
    lap = [o for o in props if o.name.startswith('lap_screen')][0]
    lap_c = lap.matrix_world.translation.copy()
    dist = float(os.environ.get('P3_DIST', '4.3'))
    lens = float(os.environ.get('P3_LENS', '45'))
    a = math.radians(30.0)
    cpos = head + Vector((math.sin(a), -math.cos(a), 0.0)) * dist + Vector((0, 0, 0.40))
    fwd = (head - cpos).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    # her head at x = 0.66 of the frame: aim 0.16 frame-widths left of her
    fw = dist * 36.0 / lens
    tgt = head - right * (0.16 * fw) + Vector((0, 0, -0.02))
    cam = C.new_cam(cpos, tgt, lens)
    # the character rig: the set's tints, key from the lamp, the laptop on her face, a warm rim from the lamp side
    kd = (lamp - head).normalized()
    EP.set_char_rig(sc, key_dir=tuple(kd), lit=(1.16, 0.94, 0.76), shadow=(0.50, 0.46, 0.72), term=(0.98, 0.56, 0.48),
                    pt_pos=tuple(lap_c), pt_col=(1.7, 1.30, 0.95), pt_rad=0.50,
                    rim_dir=tuple((lamp - head + Vector((0, 0.5, 0.3))).normalized()), rim_col=(0.55, 0.32, 0.18), lens=lens)
    if BEFORE:
        # v3 materials are lit shaders: give them the v3 size-test lights (lamp, room fill, rim); the set stays pre-lit
        import crender as R
        li = R.point_light('lamp_light', tuple(lamp), 60.0, '#FFB870', radius=0.05)
        fill = R.area_light('room_fill', (0.4, WY + 2.6, FLOOR + 2.5), (0.2, WY + 1.0, FLOOR + 0.9), 170, '#FFC898', size=1.4)
        rim = R.area_light('rim', tuple(head + Vector((0.3, 0.8, 0.5))), tuple(head), 35, '#FFB890', size=0.5)
        C.into(chars, [li, fill, rim])
    hp, top, chin = C.head_px(sc, cam, 'her')
    print('HEADPX %.1f top %.0f chin %.0f' % (hp, top, chin), flush=True)
    if os.environ.get('P3_MEASURE') == '1':
        return
    C.layers(sc)
    vl_env, vl_ch = sc.view_layers['env'], sc.view_layers['chars']
    if BEFORE:
        vl_ch.layer_collection.children['ENV'].holdout = True
    # cloud top-left, as in the quay set
    cp = Q.CAM['pos']
    Q.link_cloud((cp[0] + 3600 * math.sin(math.radians(300)), cp[1] + 3600 * math.cos(math.radians(300))))
    # mirror pass for the river (env layer only, half resolution)
    c = E.D.Cam(tuple(cpos), math.degrees(math.atan2((tgt - cpos).x, (tgt - cpos).y)),
                math.degrees(math.atan2((tgt - cpos).z, math.hypot((tgt - cpos).x, (tgt - cpos).y))), lens)
    hide = [o for o in bpy.data.objects if o.name == 'water' or o.name.endswith('_pave')]
    for o in hide:
        o.hide_render = True
    keepM = cam.matrix_world.copy()
    mc = Q.mirror_camera(c)
    from mathutils import Matrix
    R_, U, F = c.right, mc.up, mc.fwd
    cam.matrix_world = Matrix(((R_[0], U[0], -F[0], mc.pos[0]), (R_[1], U[1], -F[1], mc.pos[1]),
                               (R_[2], U[2], -F[2], mc.pos[2]), (0, 0, 0, 1)))
    vl_ch.use = False
    sc.render.resolution_percentage = max(1, PCT // 2)
    rx0, ry0, sw0 = sc.render.resolution_x, sc.render.resolution_y, cam.data.sensor_width
    sc.render.resolution_x, sc.render.resolution_y = int(round(rx0 * Q.OVERSCAN)), int(round(ry0 * Q.OVERSCAN))
    cam.data.sensor_width = sw0 * Q.OVERSCAN
    sc.render.use_compositing = False
    mpath = os.path.join(C.FRAMES, 'onestyle_mirror%s.png' % ('_before' if BEFORE else ''))
    C.timed_render(mpath, 'onestyle_mirror' + ('_before' if BEFORE else ''))
    for o in hide:
        o.hide_render = False
    vl_ch.use = True
    sc.render.resolution_x, sc.render.resolution_y = rx0, ry0
    cam.data.sensor_width = sw0
    sc.render.resolution_percentage = PCT
    cam.matrix_world = keepM
    fpx = c.fpx * PCT / 100.0
    hrow = int(round(sc.render.resolution_y * PCT / 100.0 / 2 + math.tan(math.radians(c.pitch)) * fpx))
    ng = Q.comp(sc, mpath, hrow, finish=False)
    go = [n for n in ng.nodes if n.type == 'GROUP_OUTPUT'][0]
    src = go.inputs[0].links[0].from_socket
    ng.links.remove(go.inputs[0].links[0])
    fin = C.char_comp(ng, src, env_kw=4.0, ch_kw=0.0 if BEFORE else 3.0)
    ng.links.new(fin, go.inputs[0])
    sc.render.use_compositing = True
    C.timed_render(OUT, 'onestyle' + ('_before' if BEFORE else ''))
    if '--save' in sys.argv:
        E.save_blend(sys.argv[sys.argv.index('--save') + 1])


if __name__ == '__main__':
    main()
