"""Self-test for kit/grid_asset.py (storage: origin-grid/stability/GRID-METHOD.md; look: REV-KIT-GRID.md, job RD-KIT-GRID).

Pure part (no Blender, run any time):  python3 kit/selftest_grid_asset.py
Blender part (ONLY in a session Ravi admits; never queue on render-slot/blender.lock yourself):
  ~/workspace/tools/blender-4.3.2/blender -b --factory-startup -t 1 --python-exit-code 1 \
      -P kit/selftest_grid_asset.py -- --blender /tmp/grid_asset_scene.blend
  builds kit/assets/grid.blend, links it into an empty scene, places 20 grids (both Z variants), checks the evaluated
  depsgraph (constant scale, keys, drivers, GN radius = formula and >= 1.5 px near/far), writes the view-layer setup,
  renders two tiny Cycles frames (320x180, 3 spp).
Load part (fresh process, loaded memory of that scene):
  ... -P kit/selftest_grid_asset.py -- --load /tmp/grid_asset_scene.blend
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_asset as ga
import origin_grid as og
import film_frame as ff

FRAMES, N_GRIDS = 3000, 20
# REV-KIT-GRID measured cases (size, camera distance range) where the KIT-GRID tubes fell under 1.5 px
REV_CASES = dict(u4_suspended=(1.29, 5.46, 6.58), u5_local=(.0404, .176, .246), u6_local_a=(.034, .143, .195),
                 u6_local_b=(.040, .143, .195))
FOCAL = ga.focal_px(35., 36., 1280.)


def rss():
    with open('/proc/self/status') as fh:
        for line in fh:
            if line.startswith('VmRSS'): return int(line.split()[1]) / 1024


def make_occs():
    random.seed(7)
    hubs = {'H%02d' % i: (random.uniform(-4, 4), random.uniform(-4, 4), random.uniform(0, 2)) for i in range(N_GRIDS)}
    occs = []
    for i, (h, p) in enumerate(hubs.items()):
        a = 20 + 100 * i
        occs.append(ga.Occurrence('g%02d' % i, h, p, size=random.uniform(.4, 1.6), appear=a, leave=a + 600 + 40 * i,
                                  pulses=[a + 80, a + 300], level=.8, env=ga.ENVS[i % 2], reason='selftest'))
    return hubs, occs


def bezier_y_at_x(k0, k1, x):
    """Blender-style cubic Bezier between two keys with flat handles at 1/3 of the gap: solve x(t)=x, return y(t)."""
    (a, va), (b, vb) = k0, k1
    h = (b - a) / 3.
    xs, ys = (a, a + h, b - h, b), (va, va, vb, vb)
    lo, hi = 0., 1.
    for _ in range(60):
        t = (lo + hi) / 2
        if ga.bezier_segment(*xs, t) < x: lo = t
        else: hi = t
    return ga.bezier_segment(*ys, (lo + hi) / 2)


def pure():
    fails = []
    hubs, occs = make_occs()
    # 1 fixed geometry: origin on hub, world axes, constant scale, steady hold
    fails += ga.check_occurrences(occs, hubs, range(1, FRAMES + 1))
    for o in occs:
        if not ff.basis_ok(*o.transform_at(o.full)[1]): fails.append((o.name, 'basis'))
        if hasattr(o, 'scale_keys'): fails.append((o.name, 'scale keys still exist'))
    # 2 keys: 2 eased keys per ramp (in + out = 4), 2 reveal keys; Bezier-with-flat-1/3-handles == smoothstep
    for o in occs:
        if len(o.alpha_keys()) != 4: fails.append((o.name, 'alpha keys', len(o.alpha_keys())))
        if len(o.reveal_keys()) != 2: fails.append((o.name, 'reveal keys'))
        if o.alpha_at(o.leave) != 0. or o.alpha_at(o.appear) != 0.: fails.append((o.name, 'alpha ends not 0'))
        if abs(o.alpha_at((o.exit0 + o.leave) / 2.) - o.level / 2) > 1e-9: fails.append((o.name, 'exit not eased mid'))
    k = [(10., 0.), (40., .8)]
    err = max(abs(bezier_y_at_x(*k, x) - ga.interp_ease(k, x)) for x in [10 + .25 * i for i in range(121)])
    if err > 1e-6: fails.append(('bezier != ease', err))
    # 3 width: constant on screen, floor 1.5 px; REV's under-floor cases now >= 1.5 everywhere
    d = ga.build_mesh_data()
    worst = {}
    for tag, (size, d0, d1) in REV_CASES.items():
        o = ga.Occurrence(tag, 'h', (0, 0, 0), size, 1, 400)
        dep = lambda f, d0=d0, d1=d1: d0 + (d1 - d0) * f / 400.
        bad = o.width_report(dep, FOCAL, range(1, 401, 7), d, step=7)
        if bad: fails.append((tag, 'under floor', bad[:3]))
        px = [2 * ga.radius_local(d['wtarget'][i], d['taper'][i], dd, FOCAL, size) * size * FOCAL / dd
              for dd in (d0, d1) for i in range(0, len(d['verts']), 7)]
        worst[tag] = (min(px), max(px))
    centre = [i for i, (x, y, z) in enumerate(d['verts']) if d['principal'][i] == 1. and abs(x) <= ga.DS and abs(y) <= ga.DS]
    pxc = {round(ga.width_px(d['wtarget'][i], d['taper'][i]), 2) for i in centre}
    if not centre or pxc != {ga.PRINCIPAL_PX}: fails.append(('principal centre px', pxc))
    side = [i for i, p in enumerate(d['principal']) if p == 0.]      # target 1.5 x taper <= 1.5 -> floor holds: all 1.5
    if {round(ga.width_px(d['wtarget'][i], d['taper'][i]), 9) for i in side} != {ga.LINE_PX}: fails.append('line px')
    # 4 mesh: lines only (no Z inside the grid mesh), flat, fade in range
    if any(abs(v[2]) > 0 for v in d['verts']): fails.append('Z axis inside the lines mesh')
    if not (0 <= min(d['fade']) and max(d['fade']) <= 1): fails.append('fade range')
    # 5 reveal: centre-out along every line, inner lines first, == Unit 4 source build within 1 frame
    sp = og.Spec((0, 0, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 1., 100, 400, 700, name='ref')
    byline, i0 = [], 0
    for lid, along, off, kk, n, principal in og.LINES:
        he = og.half_extent(along, off); m = max(2, int(math.ceil(2 * he / ga.DS)))
        byline.append((lid, along, off, principal, list(range(i0, i0 + m + 1)))); i0 += m + 1
    worst_dt = 0
    o = ga.Occurrence('ref', 'h', (0, 0, 0), 1., 100, 700)
    st_cache = {f: og.state(f, sp) for f in range(100, 100 + ga.REVEAL_T + 3)}
    for lid, along, off, principal, idx in byline:
        rv = [d['reveal'][i] for i in idx]
        ss = [abs(d['verts'][i][0] if along == 'x' else d['verts'][i][1]) for i in idx]
        order = sorted(range(len(idx)), key=lambda j: ss[j])
        if any(rv[order[j + 1]] < rv[order[j]] - 1e-12 for j in range(len(order) - 1)): fails.append((lid, 'not centre-out'))
        he = og.half_extent(along, off)
        for j in range(0, len(idx), 9):
            frac = ss[j] / he if he else 1.
            f_src = next((f for f in sorted(st_cache) if 0 < st_cache[f]['lines'][lid]['grow'] >= frac - 1e-9), None)
            f_new = next((f for f in sorted(st_cache) if ga.reveal_visible(o.reveal_at(f), rv[j]) >= 1.), None)
            if f_src is None or f_new is None: fails.append((lid, j, 'never appears', f_src, f_new)); continue
            worst_dt = max(worst_dt, abs(f_src - f_new))
    if worst_dt > 1: fails.append(('reveal differs from Unit 4 source', worst_dt))
    if min(d['reveal'][i] for i in centre) > min(d['reveal']) + 1e-12: fails.append('centre not first')
    if abs(max(d['reveal']) - 1.) > 1e-6: fails.append(('reveal max', max(d['reveal'])))
    # 6 Z ends: grow with the first lines over Z_GROW frames, full length after
    for sign, L in ((1, og.Z_POS_LEN), (-1, og.Z_NEG_LEN)):
        if abs(ga.z_end(ga.Z_GROW / ga.REVEAL_T, sign, 1.3) - sign * L * 1.3) > 1e-9: fails.append('z end full')
        if ga.z_end(0., sign, 1.3) != 0: fails.append('z end start')
    nkeys = sum(len(o.alpha_keys()) + len(o.reveal_keys()) + 4 * len(o.ring_keys()[0]) for o in occs)
    print('PURE edges=%d points=%d fade[min,max]=[%.3f,%.3f] open=%d f keys(20 grids, incl. rings)=%d '
          'reveal_vs_U4source_max_dt=%d f fails=%d' % (len(d['edges']), len(d['verts']), min(d['fade']), max(d['fade']),
                                                     ga.REVEAL_T, nkeys, worst_dt, len(fails)))
    for t, (a, b) in worst.items(): print('  width %-12s drawn px min %.3f max %.3f (floor %.1f)' % (t, a, b, ga.FLOOR_PX))
    for f in fails[:20]: print('  FAIL', f)
    return fails, hubs, occs


def blender(path):
    import bpy, mathutils, time
    fails, hubs, occs = pure()
    t0 = time.time(); ga.build_library(); t_build = time.time() - t0
    lib_mb = os.path.getsize(ga.LIB_PATH) / 1e6
    bpy.ops.wm.read_factory_settings(use_empty=True)
    r0 = rss()
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens, cam.data.sensor_width = 35., 36.
    linked = ga.link_asset()
    for n, idb in linked.items():
        if idb.library is None: fails.append((n, 'not linked'))
    hobs = {h: ff.hub(h, location=p) for h, p in hubs.items()}
    bpy.context.view_layer.update()
    made = {o.name: ga.place(o, hobs[o.hub], linked, cam) for o in occs}
    r1 = rss()
    for o in occs:
        ob = made[o.name]['grid']
        if ob.animation_data and any(fc.data_path == 'scale' for fc in ob.animation_data.action.fcurves):
            fails.append((o.name, 'scale keyed'))
        if (o.env == 'workshop') != ('z spindle' in made[o.name]['z'][0].name): fails.append((o.name, 'Z variant'))
    # frame checks (evaluated values)
    random.seed(3); checked = 0
    frames = sorted(set(random.sample(range(1, FRAMES + 1), 40) + [o.full for o in occs] + [o.exit0 + 7 for o in occs]
                        + [o.appear + 9 for o in occs]))
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in occs:
            ob = made[o.name]['grid'].evaluated_get(dg); M = ob.matrix_world
            if (M.translation - mathutils.Vector(o.hub_point)).length > 1e-5: fails.append((o.name, f, 'origin'))
            R = M.to_3x3().normalized()
            if not ff.basis_ok(tuple(R.col[0]), tuple(R.col[1]), tuple(R.col[2])): fails.append((o.name, f, 'axes'))
            if abs(M.to_scale().x - o.size) > 1e-5: fails.append((o.name, f, 'scale'))
            if abs(ob['grid_alpha'] - o.alpha_at(f)) > 2e-4: fails.append((o.name, f, 'grid_alpha', ob['grid_alpha'], o.alpha_at(f)))
            if abs(ob['grid_reveal'] - o.reveal_at(f)) > 1e-5: fails.append((o.name, f, 'grid_reveal'))
            if abs(ob.color[3] - ob['grid_alpha']) > 1e-5: fails.append((o.name, f, 'color alpha driver'))
            if o.env == 'computer':
                end = made[o.name]['z'][0].evaluated_get(dg)
                if abs(end.location.z - ga.z_end(o.reveal_at(f), 1, o.size)) > 1e-5: fails.append((o.name, f, 'z end'))
            checked += 1
    # GN width: evaluated tube radius at a known point == formula, >= 1.5 px, near and far camera
    o = occs[0]; gob = made[o.name]['grid']; hp = mathutils.Vector(o.hub_point)
    d = ga.build_mesh_data()
    ip = [i for i, p in enumerate(d['principal']) if p == 1. and d['verts'][i][1] == 0. and d['verts'][i][0] > .4][0]
    s0, tap = d['verts'][ip][0], d['taper'][ip]
    sc.frame_set(o.full + 10)
    width_rows = []
    for dist in (o.size * 1.2, o.size * 9.):
        cam.location = hp + mathutils.Vector((0, -dist * .8, dist * .6))
        cam.rotation_euler = (hp - cam.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        ev = gob.evaluated_get(dg); me = ev.to_mesh()
        ring = [v.co for v in me.vertices if abs(v.co.x - s0) < 1e-5 and abs(v.co.y) < .05]
        ev.to_mesh_clear()
        if not ring: fails.append(('width probe', dist, 'no ring verts')); continue
        r_loc = max(math.hypot(c.y, c.z) for c in ring)
        pw = cam.matrix_world.inverted() @ (gob.matrix_world @ mathutils.Vector((s0, 0, 0)))
        depth = -pw.z
        want = ga.radius_local(ga.PRINCIPAL_PX, tap, depth, FOCAL, o.size)
        px = 2 * r_loc * o.size * FOCAL / depth
        width_rows.append((round(dist, 3), round(depth, 3), round(r_loc, 7), round(want, 7), round(px, 3)))
        if abs(r_loc - want) > 1e-3 * want + 1e-7: fails.append(('radius != formula', dist, r_loc, want))
        if px < ga.FLOOR_PX - 1e-3: fails.append(('under 1.5 px', dist, px))
    # Cycles: hold renders, before-appear is black
    cam.location = hp + mathutils.Vector((0, -4.5 * o.size, 3.2 * o.size))
    cam.rotation_euler = (hp - cam.location).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0, 0, 0, 1)
    r.engine = 'CYCLES'; sc.cycles.samples = 3; sc.cycles.device = 'CPU'
    r.resolution_x, r.resolution_y = 320, 180
    r.threads_mode = 'FIXED'; r.threads = 1; r.dither_intensity = 0.; sc.view_settings.view_transform = 'Standard'
    means = {}
    for tag, f in (('before', o.appear - 5), ('hold', o.full + 10)):
        sc.frame_set(f); r.filepath = '/tmp/grid_asset_%s.png' % tag
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(r.filepath); px = list(img.pixels)
        means[tag] = max(max(px[i:i + 3]) for i in range(0, len(px), 4))
        bpy.data.images.remove(img)
    if not (means['hold'] > 0.05 and means['before'] <= 1 / 255.): fails.append(('cycles render', means))
    # layering recipe written (render cost: speed test, not here)
    lay = ga.setup_layers(sc, background_colls=())
    nt = sc.node_tree
    if not (len(sc.view_layers) == 2 and sc.render.film_transparent and nt.nodes.get('Foreground over grid')
            and any(lc.name == ga.PREFIX and lc.exclude for lc in lay['fg'].layer_collection.children)):
        fails.append('setup_layers incomplete')
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=False)
    scene_mb = os.path.getsize(path) / 1e6
    n_obj = len([x for x in bpy.data.objects if not x.library])
    print('BLENDER lib=%s (%.2f MB, built %.1f s) scene=%.2f MB local_objects=%d actions=%d checked=%d '
          'rss_delta_place=%.0f MB cycles_max before=%.5f hold=%.5f' % (ga.LIB_PATH, lib_mb, t_build, scene_mb, n_obj,
                                                                       len(bpy.data.actions), checked, r1 - r0,
                                                                       means['before'], means['hold']))
    for row in width_rows: print('  width probe cam_dist=%s depth=%s r_local=%s want=%s px=%s' % row)
    if scene_mb > 50: fails.append(('scene file over 50 MB', scene_mb))
    for f in fails[:20]: print('  FAIL', f)
    print('SELFTEST BLENDER', 'PASS' if not fails else 'FAIL (%d)' % len(fails))
    sys.exit(1 if fails else 0)


def load(path):
    import bpy
    r0 = rss(); bpy.ops.wm.open_mainfile(filepath=path); bpy.context.scene.frame_set(1500); r1 = rss()
    print('LOAD rss_empty=%.0f MB rss_loaded=%.0f MB loaded_data=%.0f MB' % (r0, r1, r1 - r0))
    ok = r1 - r0 < 80
    print('SELFTEST LOAD', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if '--load' in argv: load(argv[argv.index('--load') + 1])
    elif '--blender' in argv: blender(argv[argv.index('--blender') + 1])
    else:
        fails = pure()[0]; print('SELFTEST PURE', 'PASS' if not fails else 'FAIL'); sys.exit(1 if fails else 0)
