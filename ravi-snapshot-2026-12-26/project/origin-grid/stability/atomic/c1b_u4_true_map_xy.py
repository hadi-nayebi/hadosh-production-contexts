"""C1b (H100/H99): Unit 4 map boats at their TRUE data positions, matching Unit 3 C1.

Unit 3 C1 moved canoe, kayak, speedboat, houseboat and hovercraft from maproom.radial() (bent so the
arrows LOOK equal from one 30-degree camera) to true_xy() = length*(cos a, sin a). Unit 4 opens on the
same map (spatial.prior keeps Unit 3's end state) and spatial.py / speedstudy.py key everything that
hangs off those points: the 3-D arrows (a/b/c), the pins, the active words (speedboat/houseboat), the
plumb lines, the fine leaders, the speed-study coordinate plate/lift/footprint, and the cutter, whose
point is the houseboat's point turned +0.148 rad at the same radius.

Method (no rebuild; v2..v4c scene patches stay):
  * every key is mapped to its ORIGINAL build frame through the scene's own pause map (scene['retime'],
    kit/retime_scene.order_from_pauses), so the build formulas apply;
  * each changed channel gets  new = old + F(new XY, fo) - F(old XY, fo)  with F the exact build formula
    (spatial.liftword / depth_width / depth_witness, speedstudy.plate3 / example / projection). Keys that
    the build wrote are then exactly F(new XY); keys the re-timer inserted inside pause windows (values
    interpolated from formula keys) carry the same correction;
  * the build formula is PROVEN on the old scene first: every key at a build frame must equal F(old XY)
    within 2e-4 (else the script stops and saves nothing).
Asserts after: Unit 4 f1 pins/arrows == Unit 3 C1 NEW to 1e-6 (the 3->4 join); every pin at its true XY
on every key; cutter point = houseboat point turned 0.148 at radius 0.8.

ORDER: run C1b FIRST on a copy of v4c, then C2 (cutter model onto the cutter tip; it reads the pin, so it
lands on the NEW tip) and C3 (word lanes) on C1b's output. C1b refuses a scene where C2 already ran.
  flock -w 900 /home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock \
    ~/workspace/tools/blender-4.3.2/blender -b -t 2 unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v4c.blend \
    --python origin-grid/stability/atomic/c1b_u4_true_map_xy.py -- \
    --out unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-C1b.blend
Never saves over v4c. Writes <out>.c1b.json.
"""
import sys, json, re
from math import radians, cos, sin, atan2, hypot, pi

# ---------------------------------------------------------------- data (maproom / spatial / speedstudy)
Cc = cos(.457)
def radial(angle, projected):
    a = radians(angle); d = 5.49 - Cc * .038
    w = projected * d / (5.49 - projected * sin(a) * sin(.457) / Cc)
    return (w * cos(a), w * sin(a) / Cc)
def true_xy(angle, length):
    a = radians(angle); return (length * cos(a), length * sin(a))
SPEC = {'canoe': (149, 1.01), 'kayak': (141, 1.01), 'speedboat': (-61, .800), 'houseboat': (-69, .800),
        'hovercraft': (-31, 1.43)}
def with_cutter(xy):
    xy = dict(xy); hx, hy = xy['houseboat']; hh = hypot(hx, hy); ang = atan2(hy, hx) + .148
    xy['cutter'] = (hh * cos(ang), hh * sin(ang)); return xy
OLD = with_cutter({k: radial(*v) for k, v in SPEC.items()})
NEW = with_cutter({k: true_xy(*v) for k, v in SPEC.items()})
BOATS = list(OLD)

S8, C8 = sin(8 * pi / 180), cos(8 * pi / 180)
D = 6.28; TARGET_Z = 1.384
VIEW = radians(82); ORIGIN = 1.30; LOW = .036
Z = dict(longship=1.075, kayak=.560, canoe=.256, coracle=-.219, runabout=-.382, speedboat=1.024, trireme=-.375,
         carrack=.766, galleon=.323, yacht=.178, hovercraft=-.122, houseboat=-.62, cutter=-.59)
WORD = dict(longship=(-.77, 1.125), kayak=(-1.22, .741), canoe=(-1.501, .414), coracle=(-1.665, -.183),
            runabout=(-1.884, -.555), speedboat=(.852, 1.175), trireme=(.838, -.409), carrack=(1.415, .871),
            galleon=(1.855, .442), yacht=(2.014, .102), hovercraft=(1.866, -.282), houseboat=(.423, -1.016),
            cutter=(.944, -.71))
CLIMB = ('runabout', 'coracle', 'canoe', 'kayak', 'longship', 'carrack', 'galleon', 'yacht', 'hovercraft',
         'trireme', 'cutter')
ACTIVE = ('houseboat', 'speedboat')

def eased(f, a, b):
    u = min(1., max(0., (f - a) / (b - a))); return u * u * (3. - 2. * u)
def mease(v): return v * v * v * (10 + v * (6 * v - 15))
def lift(f):
    t = min(1., max(0., (f - 128) / 62)); return LOW + (ORIGIN - LOW) * t * t * (3. - 2. * t)
def height(f, k):
    extra = .768 * eased(f, 213, 240) + .256 * eased(f, 330, 368) if k == 'speedboat' else -.62 * eased(f, 264, 302)
    return lift(f) + extra
def departure(k): return 530 + 5 * CLIMB.index(k)
def at(f, k):
    z = lift(f) + .004 * (1 - eased(f, 1, 66))
    if k in ACTIVE: return z + height(f, k) - lift(f)
    b = departure(k); return z + Z[k] * eased(f, b, b + 32)
def projected(x, y, z):
    w = D / (D + C8 * y - S8 * (z - 1.30)); return (x * w, (S8 * y + C8 * (z - 1.3)) * w)
def position(x, y, s):
    return (s * x, s * y * S8 - D * C8 * (1 - s), 1.30 + s * y * C8 + D * S8 * (1 - s))
def norm(v):
    n = (v[0] ** 2 + v[1] ** 2 + v[2] ** 2) ** .5; return (v[0] / n, v[1] / n, v[2] / n)
def depth_width(k, f, xy):
    x, y = xy[k]; dz = at(f, k) - lift(f)
    facing = sum(a * b for a, b in zip(norm((x, y, dz)), (0., -C8, S8)))
    gain = eased(f, 492, 585) * facing * (.46 if facing > 0 else .34)
    return 1. + gain, 1. + .52 * gain

def loop_frames(k):
    fr = [1, 36, 66, 97] + list(range(128, 191, 2)) + [213, 240, 264, 302, 330, 368, 517, 616] + list(range(492, 618, 4)) + [585, 616]
    fr += (list(range(213, 241, 2)) + list(range(264, 303, 2)) + list(range(330, 369, 2))) if k in ACTIVE else list(range(departure(k), departure(k) + 33))
    return sorted(set(fr))

def arrow(k, f, xy):
    """spatial.liftword loop values at build frame f (f>1, or any f for the cutter)."""
    x, y = xy[k]; origin = lift(f) + .004 * (1 - eased(f, 1, 66)); z = at(f, k)
    length = ((x * x + y * y + (z - origin) ** 2)) ** .5
    w, h = depth_width(k, f, xy)
    return {('a', 'rotation_euler'): (0, -atan2(z - origin, hypot(x, y)), atan2(y, x)),
            ('b', 'scale'): (length - .091, w, w), ('c', 'scale'): (1., h, h),
            ('c', 'location'): (length - .096, 0, 0), ('dot', 'location'): (x, y, z - .005),
            ('a', 'location'): (0, 0, origin)}
def arrow_hold(k, xy):
    last = loop_frames(k)[-1]
    length = arrow(k, last, xy)[('b', 'scale')][0] + .091
    w, _ = depth_width(k, 616, xy)
    sel = min(1.63, 1.28 * w) if k in ('houseboat', 'cutter') else max(.64, .84 * w)
    return {901: (length - .091, w, w), 940: (length - .091, sel, sel)}
def arrow_f1(k, xy, old_vals):
    """Inherited Unit 3 end state (2-D arrow on the plane): yaw, shaft length, head distance, pin XY."""
    x, y = xy[k]; r = hypot(x, y)
    return {('a', 'rotation_euler'): (old_vals[('a', 'rotation_euler')][0], old_vals[('a', 'rotation_euler')][1], atan2(y, x)),
            ('b', 'scale'): (r - .091, old_vals[('b', 'scale')][1], old_vals[('b', 'scale')][2]),
            ('c', 'location'): (r - .096, old_vals[('c', 'location')][1], old_vals[('c', 'location')][2]),
            ('dot', 'location'): (x, y, old_vals[('dot', 'location')][2])}

def word_start(k, f, xy):
    x, y = xy[k]; sx = 1.597; sy = projected(x, y, at(f, k))[1]
    if k == 'speedboat': sy += .180 * (1 - eased(f, 213, 240))
    else: sx = -.23 + 1.10 * eased(f, 203, 253); sy -= .376
    sy = max(-1.244 if k == 'speedboat' else -1.566, sy)
    st = position(sx, sy, .745)
    if k == 'houseboat':
        zfac = 1. - .30 * eased(f, 55, 97) * (1 - eased(f, 490, 516))
        eye = (0, -D * C8, TARGET_Z + D * S8)
        st = tuple(e + (s - e) * zfac for e, s in zip(eye, st))
    return st
def word_frames(k):
    fr = list(range(1, 98, 4)) + [97] + list(range(128, 191, 2)) + list(range(203, 261, 2)) + [240] + list(range(264, 303, 2)) + list(range(330, 369, 2))
    if k == 'houseboat': fr += list(range(98, 129, 2)) + [128, 490] + list(range(492, 517, 2))
    return sorted(set(fr))
def word_delta(k, f):
    """slide(f) * (start_new - start_old); 516 = start(last loop frame); 603 = WORD end (no XY)."""
    if f >= 603: return (0., 0., 0.)
    last = word_frames(k)[-1]
    ff = min(f, 516); src = last if f >= 516 else ff
    s = 1. if f >= 516 else eased(ff, 16, 87)
    a, b = word_start(k, src, NEW), word_start(k, src, OLD)
    return tuple(s * (p - q) for p, q in zip(a, b))
def word_old(k, f, orig):
    s = eased(f, 16, 87); st = word_start(k, f, OLD)
    return tuple(o + (p - o) * s for o, p in zip(orig, st))

def leader(k, xy, slotw):
    x, y = xy[k]; tip = projected(x, y, 1.30 + Z[k]); dx, dy = WORD[k][0] - tip[0], WORD[k][1] - tip[1]
    t = max(.001, 1 - min(slotw * .5 / max(.0001, abs(dx)), .094 / max(.0001, abs(dy))))
    a0 = (x, y, Z[k] + 1.30)
    endp = position(tip[0] + t * dx, tip[1] + t * dy, .751) if t > .10 else None
    return t, a0, endp

def base(n): return re.sub(r'\.\d{3}$', '', n)

def main():
    import bpy
    from mathutils import Vector
    sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = argv[argv.index('--out') + 1]
    src = bpy.data.filepath
    assert out != src and 'v4c.blend' not in out and 'Picture-04-Ravi-v4' not in out.split('/')[-1], 'refuse to overwrite a delivered v4* scene'
    O = bpy.data.objects; sc = bpy.context.scene
    assert 'v5-C.blend' not in src and not src.endswith('-C2.blend'), 'C2 already applied to this scene: run C1b first, then C2, then C3'
    # ---- pause map: scene frame -> original build frame
    prop = json.loads(sc.get('retime', 'null') or 'null'); assert prop, "scene has no 'retime' property"
    pauses = prop['pauses'] if isinstance(prop, dict) else prop
    n_orig = prop['orig_frames']
    from retime_scene import order_from_pauses
    order, _ = order_from_pauses(n_orig, pauses)
    log = dict(pauses=pauses, n_orig=n_orig, scene_frames=sc.frame_end, OLD=OLD, NEW=NEW, proved=0, carried=0,
               channels=[], statics=[], flags=[])
    assert len(order) == sc.frame_end, f'pause map gives {len(order)} frames, scene {sc.frame_end}'
    def fo_of(x):
        i = int(round(x)); assert abs(x - i) < 1e-4, f'fractional key {x}'
        return order[min(max(i, 1), len(order)) - 1]
    slots = {}
    txt = open('/home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/work/project/opening/maproom.py').read()
    for k, v in re.findall(r"'(\w+)':\(\s*[-\d.]+\s*,\s*[-\d.]+\s*,\s*([-\d.]+)\s*\)", txt): slots[k] = float(v)
    slots['cutter'] = .615

    def act(ob):
        ad = ob.animation_data; return ad.action if ad and ad.action else None

    def patch(ob, path, Fnew, Fold, prove_frames, tol=2e-4):
        """new = old + Fnew(fo) - Fold(fo) per key; keys at prove_frames must equal Fold(fo)."""
        a = act(ob); n = 0
        for i in range(3):
            c = a.fcurves.find(path, index=i) if a else None
            if c is None: continue
            for kp in c.keyframe_points:
                fo = fo_of(kp.co[0]); fn, fd = Fnew(fo), Fold(fo)
                if fn is None: continue
                if fo in prove_frames:
                    assert abs(kp.co[1] - fd[i]) <= tol, (ob.name, path, i, kp.co[0], fo, kp.co[1], fd[i])
                    log['proved'] += 1
                else: log['carried'] += 1
                d = fn[i] - fd[i]
                kp.co[1] += d; kp.handle_left[1] += d; kp.handle_right[1] += d; n += 1
            c.update()
        log['channels'].append([ob.name, path, n])

    for k in BOATS:
        objs = {r: O['%s | %s' % (t, k)] for r, t in (('a', 'Vector'), ('b', 'Length'), ('c', 'Head'), ('dot', 'Map pin'))}
        lf = set(loop_frames(k)); hold = arrow_hold(k, NEW); hold_o = arrow_hold(k, OLD)
        f1_old = {}
        for r, path in (('a', 'rotation_euler'), ('b', 'scale'), ('c', 'location'), ('dot', 'location')):
            a = act(objs[r])
            f1_old[(r, path)] = tuple((a.fcurves.find(path, index=i).evaluate(1.0) if a and a.fcurves.find(path, index=i)
                                       else getattr(objs[r], path)[i]) for i in range(3))
        if k != 'cutter':   # the 3->4 join: f1 is Unit 3's end state at the OLD point
            ox, oy = OLD[k]
            assert abs(f1_old[('dot', 'location')][0] - ox) < 2e-4 and abs(f1_old[('dot', 'location')][1] - oy) < 2e-4, (k, f1_old[('dot', 'location')])
            assert abs(f1_old[('a', 'rotation_euler')][2] - atan2(oy, ox)) < 2e-4, (k, 'yaw f1')
        for r, path in (('a', 'rotation_euler'), ('b', 'scale'), ('c', 'scale'), ('c', 'location'), ('dot', 'location'), ('a', 'location')):
            def F(xy, fo, r=r, path=path, k=k):
                if fo == 1 and k != 'cutter':
                    v = arrow_f1(k, xy, f1_old).get((r, path)); return v
                if (r, path) == ('b', 'scale') and fo in (901, 940): return (hold if xy is NEW else hold_o)[fo]
                if fo > 617: return None
                return arrow(k, fo, xy)[(r, path)]
            patch(objs[r], path, lambda fo, F=F: F(NEW, fo), lambda fo, F=F: F(OLD, fo),
                  lf | {901, 940})
        # statics / words / leaders
        if k in ACTIVE:
            w = O['Word | ' + k]; a = act(w)
            # C1f: the build's word origin is NOT the scene's f1 value for the speedboat: v4c holds
            # Unit 3's end state (0.933, -0.926) on f1-13 (fo < 16, where eased(16, 87) = 0), and the
            # build slide starts from the authored word spot. Back-solve the build origin exactly from
            # the first key inside the slide: key = o + (start - o) * s  ->  o = (key - start*s) / (1 - s).
            cs = [a.fcurves.find('location', index=i) for i in range(3)]
            k0 = next(kp for kp in cs[0].keyframe_points if 16 < fo_of(kp.co[0]) < 87)
            f0 = k0.co[0]; fo0 = fo_of(f0); s0 = eased(fo0, 16, 87); st0 = word_start(k, fo0, OLD)
            orig = tuple((cs[i].evaluate(f0) - st0[i] * s0) / (1 - s0) for i in range(3))
            pre = [tuple(cs[i].evaluate(kp.co[0]) for i in range(3)) for kp in cs[0].keyframe_points if fo_of(kp.co[0]) < 16]
            assert all(max(abs(p - q) for p, q in zip(v, pre[0])) < 1e-6 for v in pre), (k, 'pre-slide keys are not one hold')
            jump = max(abs(p - q) for p, q in zip(pre[0], orig)) if pre else 0.
            log.setdefault('word_pre_hold', {})[k] = dict(hold=pre[0] if pre else None, build_origin=orig, max_axis_diff=jump)
            if jump > 1e-4:
                log['flags'].append(f'{k} word: f1-13 hold {tuple(round(v, 4) for v in pre[0])} differs from the build slide origin '
                                    f'{tuple(round(v, 4) for v in orig)} by {jump:.3f} u (pre-existing in v4c; unchanged by C1b, delta is 0 there)')
            wf = {f for f in word_frames(k) if f >= 16}   # f<16: delta is exactly 0, keys untouched
            patch(w, 'location', lambda fo, k=k, orig=orig: tuple(p + q for p, q in zip(word_old(k, fo, orig), word_delta(k, fo))) if fo < 516 else None,
                  lambda fo, k=k, orig=orig: word_old(k, fo, orig) if fo < 516 else None, wf)
            # 516 (start of last loop frame) and 603 (end): explicit
            for c in [a.fcurves.find('location', index=i) for i in range(3)]:
                for kp in c.keyframe_points:
                    fo = fo_of(kp.co[0])
                    if 516 <= fo < 603:
                        d = word_delta(k, fo)[c.array_index]; kp.co[1] += d; kp.handle_left[1] += d; kp.handle_right[1] += d
                c.update()
        else:
            vp = O.get('B039 | Vertical projection ' + k)
            if vp is not None:
                assert abs(vp.location.x - OLD[k][0]) < 2e-4 and abs(vp.location.y - OLD[k][1]) < 2e-4, (vp.name, tuple(vp.location))
                vp.location.x, vp.location.y = NEW[k]; log['statics'].append(vp.name)
        arm = O.get('B039 | Fine leader ' + k)
        to, a0o, eo = leader(k, OLD, slots.get(k, .615)); tn, a0n, en = leader(k, NEW, slots.get(k, .615))
        if arm is not None:
            assert eo is not None, (k, 'leader exists but old t<=.10')
            assert (Vector(arm.location) - Vector(a0o)).length < 2e-4, (arm.name, tuple(arm.location), a0o)
            if en is None:
                log['flags'].append(f'{k}: fine leader would not be built at the true point (t={tn:.3f}); hidden')
                arm.scale = (1e-5,) * 3
            else:
                rod = [c for c in arm.children if base(c.name).startswith('Filament')][0]
                vo = Vector(eo) - Vector(a0o); vn = Vector(en) - Vector(a0n)
                assert (rod.location - vo / 2).length < 2e-4, (rod.name, 'rod centre')
                arm.location = a0n; rod.location = vn / 2
                rod.rotation_euler = vn.to_track_quat('Z', 'Y').to_euler(); rod.scale.z *= vn.length / vo.length
                log['statics'].append(arm.name)
        elif en is not None and eo is None:
            log['flags'].append(f'{k}: the true point would add a fine leader the build did not make')

    # speed study (speedstudy.py): coordinate plate path, lift examples, footprint
    plate = O['B036 | Speedboat coordinates']; assert act(plate), 'plate has no keys'
    pf = set(list(range(9, 99)) + list(range(128, 191)) + list(range(213, 241)) + list(range(330, 369)))
    def plate_y(xy, fo):
        t = eased(fo, 60, 98); low = -1.112 - .114 * eased(fo, 16, 44); return low + (xy['speedboat'][1] - low) * t
    a = act(plate); c = a.fcurves.find('location', index=1)
    for kp in c.keyframe_points:
        fo = fo_of(kp.co[0])
        if fo in pf: assert abs(kp.co[1] - plate_y(OLD, fo)) < 2e-4, ('plate', kp.co[0], fo); log['proved'] += 1
        d = plate_y(NEW, fo) - plate_y(OLD, fo); kp.co[1] += d; kp.handle_left[1] += d; kp.handle_right[1] += d
    c.update()
    for k in ACTIVE:
        lift_ob = O['B037 | Lift ' + k]; a = act(lift_ob); oy, ny = OLD[k][1], NEW[k][1]
        c = a.fcurves.find('location', index=1) if a else None
        if c:
            for kp in c.keyframe_points:
                assert abs(kp.co[1] - oy) < 2e-4, (lift_ob.name, kp.co[0]); kp.co[1] = kp.handle_left[1] = kp.handle_right[1] = ny
            c.update()
        if abs(lift_ob.location.y - oy) < 2e-4: lift_ob.location.y = ny
    foot = O['B038 | Size and history stay fixed']
    assert abs(foot.location.x - OLD['speedboat'][0]) < 2e-4 and abs(foot.location.y - OLD['speedboat'][1]) < 2e-4
    foot.location.x, foot.location.y = NEW['speedboat']

    # ---- asserts after
    for k in BOATS:
        pin = O['Map pin | ' + k]; a = act(pin)
        for i in (0, 1):
            c = a.fcurves.find('location', index=i)
            for kp in c.keyframe_points:
                assert abs(kp.co[1] - NEW[k][i]) < 1e-6, ('pin off true XY', k, kp.co[0], i, kp.co[1])
        if k != 'cutter':
            assert abs(O['Head | ' + k].animation_data.action.fcurves.find('location', index=0).evaluate(1.0) - (hypot(*NEW[k]) - .096)) < 1e-6, (k, 'f1 head')
    hx, hy = NEW['houseboat']; cx, cy = NEW['cutter']
    assert abs(hypot(cx, cy) - .8) < 1e-9 and abs(atan2(cy, cx) - atan2(hy, hx) - .148) < 1e-9
    # changed window: frames where any moved pin is visible (world scale), sampled every 10 frames
    vis = []
    for f in range(1, sc.frame_end + 1, 10):
        sc.frame_set(f)
        if any(O['Map pin | ' + k].matrix_world.to_scale().length > 1e-3 for k in BOATS): vis.append(f)
    log['window_scene_frames'] = [min(vis), min(sc.frame_end, max(vis) + 9)] if vis else None
    log['asserts'] = 'PASS'
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
    json.dump(log, open(out + '.c1b.json', 'w'), indent=1)
    print('C1b PASS', json.dumps({'proved': log['proved'], 'carried': log['carried'], 'statics': len(log['statics']),
                                   'window': log['window_scene_frames'], 'flags': log['flags']}))

if __name__ == '__main__':
    main()
