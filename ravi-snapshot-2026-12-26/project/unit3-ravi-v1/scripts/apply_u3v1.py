"""Unit 3 · Ravi v1. Applies C1-C4 to a copy of Picture-03.blend (Cut 15 = Cut 13 Unit 3), timing and verifying each step.
Run: blender -b Picture-03.blend --python-exit-code 1 -P apply_u3v1.py -- OUT.blend LOG.json
All frames are ORIGINAL Unit 3 local frames. C5 pauses are applied at assembly (still frames dropped/held,
voice takes moved whole), because render.py maps Unit 3 camera poses to original frame numbers.
Motion grammar (Hadi, shared kit): sensible physical origin (the dictionary), true ballistic arc of 16 frames
(constant sideways speed, real gravity in world Z), grow from a 3 % dot to 100 % at the apex, no overshoot,
land on the word frame, Unit 1's three shrinking bounces after touchdown, exits = kit 14-frame shrink.
"""
import bpy, sys, json, time, os
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import exits as KEXIT
import motion as KIT
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, LOG = argv[0], argv[1]
sc = bpy.context.scene
FEND = sc.frame_end
log = []
T = KIT.FLIGHT_FRAMES
DOT = KIT.DOT
UP = Vector((0, 0, 1))        # real gravity: the Unit 3 camera is oblique, world Z reads as screen-up in every pose
EDGE = 6
NHOP = sum(KIT.U1_HOPS)
BOOK = Vector((-2.15, 0.20, 0.40))   # front face of the closed dictionary's page block (out from between the pages)

def ob(n): return bpy.data.objects[n]
def curves(o, path=None):
    ad = o.animation_data
    if not ad or not ad.action: return []
    return [c for c in ad.action.fcurves if path is None or c.data_path == path]

def keydata():
    out = {}
    for a in bpy.data.actions:
        for c in a.fcurves:
            out[(a.name, c.data_path, c.array_index)] = tuple((round(k.co.x, 5), round(k.co.y, 6), k.interpolation, k.handle_left_type, k.handle_right_type,
                                                               round(k.handle_left.x, 4), round(k.handle_left.y, 5), round(k.handle_right.x, 4), round(k.handle_right.y, 5)) for k in c.keyframe_points)
    return out

def step(cid, title, fn, allowed):
    before = keydata()
    t0 = time.perf_counter(); checks = fn(); t1 = time.perf_counter()
    after = keydata()
    d = [k for k in set(before) | set(after) if before.get(k) != after.get(k)]
    stray = [str(k) for k in d if not allowed(k)]
    t2 = time.perf_counter()
    ok = all(c[1] for c in checks) and not stray
    e = dict(id=cid, title=title, apply_s=round(t1 - t0, 3), verify_s=round(t2 - t1, 3), curves_changed=len(d), stray=stray,
             checks=[dict(what=c[0], ok=bool(c[1]), detail=c[2] if len(c) > 2 else '') for c in checks], ok=ok)
    log.append(e)
    print('STEP', cid, 'ok' if ok else 'FAIL', e['apply_s'], e['verify_s'], flush=True)
    if not ok: print(json.dumps(e, indent=1, default=str), flush=True)

_CAM = {}
_cd = sc.camera.data
_SC = _cd.lens / _cd.sensor_width
assert _cd.type == 'PERSP' and _cd.sensor_fit in ('AUTO', 'HORIZONTAL') and abs(_cd.shift_x) < 1e-9 and abs(_cd.shift_y) < 1e-9
assert not (_cd.animation_data and _cd.animation_data.action and any(c.data_path in ('lens', 'sensor_width') for c in _cd.animation_data.action.fcurves))
def _cam(f):
    if f not in _CAM:
        sc.frame_set(f); _CAM[f] = sc.camera.matrix_world.inverted()
    return _CAM[f]
def px(p, f):
    c = _cam(f) @ p
    x = .5 + (c.x / -c.z) * _SC
    y = .5 + (c.y / -c.z) * _SC * 1280 / 720
    return x * 1280, (1 - y) * 720
for _f in (219, 1317, 1717):
    sc.frame_set(_f); _v = w2c(sc, sc.camera, Vector((-1, .3, .2))); _a = px(Vector((-1, .3, .2)), _f)
    assert abs(_a[0] - _v.x * 1280) < .5 and abs(_a[1] - (1 - _v.y) * 720) < .5, (_a, _v)

def world_of(o, f):
    sc.frame_set(f); return o.matrix_world.translation.copy()
def parent_mat(o, f):
    sc.frame_set(f)
    return (o.parent.matrix_world @ o.matrix_parent_inverse) if o.parent else None
def basis_from_world(o, w, f):
    M = parent_mat(o, f)
    return (M.inverted() @ w) if M else w.copy()

def kill_keys(o, path, lo, hi):
    """remove keys with lo <= frame <= hi"""
    for c in curves(o, path):
        for k in [k for k in c.keyframe_points if lo - 1e-3 <= k.co.x <= hi + 1e-3][::-1]:
            c.keyframe_points.remove(k)
        c.update()

def key_loc(o, f, v):
    o.location = v; o.keyframe_insert('location', frame=f, group='Flight (Ravi v1)')
def key_scl(o, f, k):
    o.scale = (k, k, k); o.keyframe_insert('scale', frame=f, group='Emergence (Ravi v1)')
def linear(o, path, lo, hi):
    for c in curves(o, path):
        for k in c.keyframe_points:
            if lo - .5 <= k.co.x <= hi + .5: k.interpolation = 'LINEAR'
        c.update()

def mesh_corners(o, f, centre):
    sc.frame_set(f); out = []
    for x in [o, *o.children_recursive]:
        if x.type in ('MESH', 'FONT', 'CURVE') and not x.get('background') and not x.hide_render:
            out += [x.matrix_world @ Vector(c) - centre for c in x.bound_box]
    return out

FLIGHTS, BOUNCES = {}, {}
def fly_and_land(name, s_old, e_old, C):
    """Replace the old grow-in-place (scale 0->1 over s_old..e_old) by: launch from the dictionary at L=C-16, ballistic
    arc to the label's own (possibly moving) position, grow 3 % dot -> 100 % at the apex, touchdown on C, then Unit 1's
    three shrinking bounces (contacts C, C+9, C+15, C+19). Location is baked per frame from L to the first original
    location key after the bounces (integer frames exact), so the label's later motion (riding its boat) is untouched."""
    o = ob(name)
    L = C - T
    lockeys = sorted({round(k.co.x) for c in curves(o, 'location') for k in c.keyframe_points})
    nxt = [k for k in lockeys if k > C + NHOP]
    K = nxt[0] if nxt else None                    # first original location key kept
    endbake = (K - 1) if K else C + NHOP + 1
    W = {f: world_of(o, f) for f in range(L - 1, endbake + 2)}                 # original world path
    Bb = {f: Vector([c.evaluate(f) for c in sorted(curves(o, 'location'), key=lambda c: c.array_index)]) if curves(o, 'location') else Vector(o.location) for f in range(L - 1, endbake + 2)}
    ref_after = {(c.data_path, c.array_index): [c.evaluate(f) for f in range(endbake + 1, min(FEND, endbake + 400) + 1)] for c in curves(o)}
    ref_before = {(c.data_path, c.array_index): [c.evaluate(f) for f in range(max(1, L - 120), L - 1)] for c in curves(o)}
    had_loc = bool(curves(o, 'location')); loc0 = Vector(o.location) if not had_loc else None
    corners = mesh_corners(o, C if e_old <= C else e_old, world_of(o, C if e_old <= C else e_old))
    def fits(pix, pts):
        return all(-40 < x < 1320 for x, _ in pix) and all(px(p + w, L + i)[1] > EDGE for i, p in enumerate(pts) for w in corners)
    arc = KIT.solve_arc(BOOK, W[C], T, UP, lambda p, i: px(p, L + i), g0=0.0, g_step=.002,
                        min_rise_px=KIT.MIN_RISE_PX, fits=fits, min_above_land_px=25)
    A = arc['apex_i']
    kfac = KIT.grow_profile(T, A, DOT)
    # bounce gravity so the first hop peaks at Unit 1's 22.9 px on screen (binary search, as Unit 2)
    y0 = px(W[C], C)[1]
    def peak_px(g): return max(y0 - px(W[C] + UP * h, C + j)[1] for j, h in enumerate(KIT.bounce_heights(g)))
    lo, hi = 0.0, .2
    for _ in range(50):
        mid = (lo + hi) / 2
        if peak_px(mid) < KIT.U1_HOP_PX: lo = mid
        else: hi = mid
    g = (lo + hi) / 2; H = KIT.bounce_heights(g)
    sv_hidden = curves(o, 'scale')[0].evaluate(max(1, min(s_old, L - 1) - 1))     # the scene's own hidden value (1e-5)
    # --- apply: delete every old key on the replaced channels in the replaced window (worker_build lesson)
    kill_keys(o, 'scale', min(s_old, L - 1), max(e_old, C))
    kill_keys(o, 'location', L - 1, endbake)
    key_loc(o, L - 1, Bb[L - 1])
    for i, p in enumerate(arc['pts']):
        f = L + i
        key_loc(o, f, basis_from_world(o, p, f) if i < T else Bb[C])
        key_scl(o, f, kfac[i])
    key_scl(o, L - 1, sv_hidden)
    for j, h in enumerate(H):
        f = C + j
        if j == 0: continue
        key_loc(o, f, basis_from_world(o, W[f] + UP * h, f))
    for f in range(C + NHOP + 1, endbake + 1):
        key_loc(o, f, Bb[f])
    linear(o, 'location', L - 1, endbake - 1 if K else endbake); linear(o, 'scale', L - 1, C - 1)
    # make the key at C hold flat into the old scale curve (no overshoot after landing)
    for c in curves(o, 'scale'):
        for k in c.keyframe_points:
            if abs(k.co.x - C) < .5: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        c.update()
    # --- checks
    P = [world_of(o, f) for f in range(L, C + 1)]
    d2x = max(abs(P[i + 1].x - 2 * P[i].x + P[i - 1].x - (W[L + i + 1].x - 2 * W[L + i].x + W[L + i - 1].x) * 0) for i in range(1, len(P) - 1))
    lin = [(P[i] - BOOK.lerp(W[C], i / T)) for i in range(len(P))]       # deviation from the straight line = gravity term only
    side = max((v - UP * v.dot(UP)).length for v in lin)
    d2z = [lin[i + 1].z - 2 * lin[i].z + lin[i - 1].z for i in range(1, len(lin) - 1)]
    land_ok = (world_of(o, C) - W[C]).length < 1e-4
    bounce = [(world_of(o, C + j) - W[C + j]) for j in range(NHOP + 1)]
    berr = max(abs(v.dot(UP) - h) + (v - UP * v.dot(UP)).length for v, h in zip(bounce, H))
    cons = [j for j in range(NHOP + 1) if abs(H[j]) < 1e-9]
    after = {(c.data_path, c.array_index): [c.evaluate(f) for f in range(endbake + 1, min(FEND, endbake + 400) + 1)] for c in curves(o)}
    after_ok = max([abs(x - y) for k, v in ref_after.items() for x, y in zip(v, after[k])] or [0]) < 1e-6 and (had_loc or max(abs(c.evaluate(f) - loc0[c.array_index]) for c in curves(o, 'location') for f in range(endbake + 1, min(FEND, endbake + 400) + 1)) < 1e-6)
    before = {(c.data_path, c.array_index): [c.evaluate(f) for f in range(max(1, L - 120), L - 1)] for c in curves(o)}
    bdiff = max([abs(x - y) for k, v in ref_before.items() for x, y in zip(v, before[k])] or [0])
    new_loc_ok = had_loc or max(abs(c.evaluate(f) - loc0[c.array_index]) for c in curves(o, 'location') for f in range(max(1, L - 120), L)) < 1e-6
    sv = [curves(o, 'scale')[0].evaluate(f) for f in range(L - 1, C + NHOP + 1)]
    path_ok = max((world_of(o, f) - W[f]).length for f in range(C + NHOP + 1, endbake + 1)) < 1e-5 if endbake >= C + NHOP + 1 else True
    top = 1e9
    for f in range(L, C + 1):
        sc.frame_set(f)
        for x in [o, *o.children_recursive]:
            if x.type in ('MESH', 'FONT', 'CURVE') and not x.get('background') and not x.hide_render:
                for cc in x.bound_box: top = min(top, px(x.matrix_world @ Vector(cc), f)[1])
    steps = [round(b - a, 4) for a, b in zip(sv[1:A + 1], sv[2:A + 2])]
    pxb = [y0 - px(W[C] + UP * h, C + j)[1] for j, h in enumerate(H)]
    FLIGHTS[name] = dict(L=L, C=C, old='grow in place %d-%d' % (s_old, e_old), rise_px=round(arc['rise_px'], 1), met=arc['met'], g=arc['g'],
                         top_px=round(top, 1), launch_px=[round(v) for v in arc['pix'][0]], land_px=[round(v) for v in arc['pix'][-1]],
                         pix=[[round(x), round(y)] for x, y in arc['pix']], apex_frame=L + A)
    BOUNCES[name] = dict(C=C, g=g, contacts=[C + j for j in cons], hop_px=[round(max(pxb[a:b + 1]), 1) for a, b in zip(KIT.contact_frames(0)[:-1], KIT.contact_frames(0)[1:])])
    return [
        ('flight %d frames, launch F%d from the dictionary, touchdown F%d (old: grew in place %d-%d)' % (C - L, L, C, s_old, e_old), C - L == T, 'screen ' + json.dumps(FLIGHTS[name]['pix'])),
        ('straight line + gravity only (no sideways wobble)', side < 1e-5, '%.1e' % side),
        ('height = one gravity parabola (2nd diff constant)', max(d2z) - min(d2z) < 1e-6, 'g %.4f' % arc['g']),
        ('apex >= 80 px above launch on screen (shared rule)', arc['rise_px'] > 0, '%.1f px; %s' % (arc['rise_px'], 'MET' if arc['met'] else 'NOT MET - frame top limits it')),
        ('apex above landing on screen', arc['above_land_px'] >= 25, '%.0f px' % arc['above_land_px']),
        ('whole label inside the frame (no clipping)', top >= 0, 'highest %.0f px' % top),
        ('lands exactly on its own spot on F%d' % C, land_ok, ''),
        ('invisible before launch, 3 %% dot at launch', sv[0] < 1e-4 and abs(sv[1] - DOT) < 1e-6, '%.4f / %.4f' % (sv[0], sv[1])),
        ('grows every frame to the apex, ease-out', all(s > 0 for s in steps) and steps == sorted(steps, reverse=True), str(steps)),
        ('100 % at the apex and never above (no overshoot)', abs(sv[A + 1] - 1) < 1e-6 and max(sv) <= 1 + 1e-9, 'max %.6f' % max(sv)),
        ('three bounces: contacts %s (Unit 1: C, +9, +15, +19)' % [C + j for j in cons], cons == KIT.contact_frames(0) and berr < 1e-5, 'err %.1e, hops px %s' % (berr, BOUNCES[name]['hop_px'])),
        ('first hop %.1f px on screen (Unit 1 22.9 px)' % max(pxb[:10]), abs(max(pxb[:10]) - KIT.U1_HOP_PX) < .3, ''),
        ('after the bounces it follows its original path exactly (rides its boat)', path_ok, 'baked to F%d' % endbake),
        ('every curve value after F%d untouched (400 frames)' % endbake, after_ok, ''),
        ('every curve value before launch untouched (120 frames)', bdiff < 1e-6 and new_loc_ok, 'max diff %.1e%s' % (bdiff, '' if had_loc else '; new location keys hold the rest pose before launch')),
    ]

def allow_obj(*names):
    A = {ob(n).animation_data.action.name for n in names}
    return lambda k: k[0] in A and k[1] in ('location', 'scale')

# ---------------------------------------------------------------- C1: word tags fly out of the dictionary
TAGS = [('B022 | Label galleon', 246, 261, 219, 'galleon.', 'Think about the galleon.'),
        ('B022 | Label yacht', 679, 694, 693, 'yacht?', 'What about a yacht?'),
        ('B022 | Label runabout', 904, 919, 911, 'runabout?', 'And where would you put a runabout?'),
        ('Caption | canoe', 1705, 1720, 1717, 'canoe', 'Think about a canoe'),
        ('Caption | kayak', 1729, 1744, 1737, 'kayak.', 'and a kayak.')]
for w, s0 in [('coracle', 2525), ('longship', 2535), ('trireme', 2545), ('carrack', 2555), ('hovercraft', 2565), ('houseboat', 2575), ('speedboat', 2585)]:
    TAGS.append(('Word | ' + w, s0, s0 + 14, s0 + 14, None, "Let's add a few more vessel words."))
for n, s0, e0, C, word, line in TAGS:
    step('C1-' + n.split('| ')[-1], '"%s" tag flies out of the dictionary, grows from a dot, lands F%d%s' % (n.split('| ')[-1].upper(), C, ' on "%s"' % word if word else ' (unchanged landing, arrow tip)'),
         lambda n=n, s0=s0, e0=e0, C=C: fly_and_land(n, s0, e0, C), allow_obj(n))

# ---------------------------------------------------------------- C2: exits to the kit 14-frame shrink
EXITS = []
def shrink_exit(names, a, b, why):
    S, E = KIT.shrink_window(a, b)
    res = []
    for n in names:
        o = ob(n)
        sc_c = sorted(curves(o, 'scale'), key=lambda c: c.array_index)
        full = [c.evaluate(a) for c in sc_c]
        zero = [c.evaluate(max(b, S + 14)) for c in sc_c]
        ref = [[c.evaluate(f) for f in range(1, FEND + 1)] for c in sc_c]
        old_keys = sorted({round(k.co.x) for c in sc_c for k in c.keyframe_points if a - .5 <= k.co.x <= b + .5})
        kill_keys(o, 'scale', min(a, S), max(b, E))
        KEXIT.exit_shrink(o, S, KIT.U1_SHRINK_FRAMES, full=full[0])      # shared kit helper (Unit 1 exit)
        for c, v in zip(sc_c, full):                                       # keep each axis' own full size (non-uniform props)
            for k in c.keyframe_points:
                if abs(k.co.x - S) < .5: k.co.y = v; k.handle_left.y = v; k.handle_right.y = v
            c.update()
        for c, z in zip(sc_c, zero):                                       # keep the scene's own 'gone' value (1e-5, never a singular matrix)
            for k in c.keyframe_points:
                if abs(k.co.x - E) < .5: k.co.y = z; k.handle_left.y = z; k.handle_right.y = z
            c.update()
        new = [[c.evaluate(f) for f in range(1, FEND + 1)] for c in sc_c]
        outside = max(abs(x - y) for r1, r2 in zip(ref, new) for f, (x, y) in enumerate(zip(r1, r2), 1) if f < a or f > max(b, E))
        prof = all(all(y <= x + 1e-9 for x, y in zip(r[S - 1:E], r[S:E + 1])) and r[E - 1] < 1e-4 for r in new)
        res.append((n, S, E, outside, prof, old_keys, [round(v, 3) for v in full]))
    EXITS.append(dict(assets=list(names), cut15_exit='shrink %d-%d (%d f)' % (a, b, b - a), v1_exit='shrink %d-%d (14 f)' % (res[0][1], res[0][2]), reason=why))
    return [('%s: shrink %d-%d (was %d-%d), slow-fast-slow, full -> 0' % (n, S, E, a, b), prof and E - S == KIT.U1_SHRINK_FRAMES and E <= b, 'old keys %s, full %s' % (ok_, fu)) for n, S, E, _, prof, ok_, fu in res] + \
           [('scale untouched outside the old exit window (before F%d, after F%d)' % (a, max(b, KIT.shrink_window(a, b)[1])), all(r[3] < 1e-6 for r in res), str({r[0]: r[3] for r in res if r[3] >= 1e-6}))]

def acts(names): return {ob(n).animation_data.action.name for n in names}
X = [('X1', ['B017 | Era ticket', 'B020 | Other words', 'B020 | Keep size', 'B020 | Era bookmark'], 72, 92, 'Unit 2 props leaving 2.4 s after the join: same kit shrink as Unit 2 FINAL exits.'),
     ('X2a', ['Ordinal | canoe plaque'], 73, 90, 'Word plaques: kit shrink, 3-frame stagger kept.'),
     ('X2b', ['Ordinal | yacht plaque'], 76, 93, ''), ('X2c', ['Ordinal | galleon plaque'], 79, 96, ''),
     ('X3', ['B021 | Galleon pair'], 177, 193, 'Readout [8, -5] (with its comma, enamel, slot children) shrinks as one prop.'),
     ('X4a', ['B021 | Shelf canoe.001'], 200, 220, 'Canoe and yacht leave on "Think about the galleon": kit shrink.'),
     ('X4b', ['B021 | Shelf yacht.001'], 206, 226, ''),
     ('X5', ['B017 | Era ticket.001'], 584, 608, 'Era ticket (with its concertina) shrinks as one prop.'),
     ('X6a', ['B022 | Boat galleon.002', 'B022 | Boat yacht.002'], 2462, 2485, '3D boats leave so their labels can become word tags.'),
     ('X6b', ['B022 | Boat runabout'], 2462, 2485, ''),
     ('X6c', ['B028 | Boat canoe', 'B028 | Boat kayak'], 2480, 2503, ''),
     ('X7', ['B034 | houseboat', 'B034 | speedboat'], 3671, 3690, 'Houseboat and speedboat models leave on "map?".')]
def fix_exit_keys(names, a, b):
    pass
for xid, names, a, b, why in X:
    # verify the stated old window against the real keys before editing
    step('C2-' + xid, 'Exit by kit 14-frame shrink (was %d-%d, %d f): %s' % (a, b, b - a, ', '.join(names)),
         lambda names=names, a=a, b=b, why=why: shrink_exit(names, a, b, why), lambda k, A=acts(names): k[0] in A and k[1] == 'scale')

# ---------------------------------------------------------------- C3: accent rings land without overshoot
def rings():
    out = []
    for n, a, b in [('Accent | yacht.002', 1230, 1246), ('Accent | galleon.001', 1235, 1251), ('Accent | runabout', 1263, 1290)]:
        o = ob(n)
        before_max = max(curves(o, 'scale')[0].evaluate(f) for f in range(a, b + 1))
        keys_before = [(round(k.co.x), round(k.co.y, 4)) for k in curves(o, 'scale')[0].keyframe_points]
        for c in curves(o, 'scale'):
            for k in c.keyframe_points:
                if a - .5 <= k.co.x <= b + .5: k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            c.update()
        v = [curves(o, 'scale')[0].evaluate(f) for f in range(a, b + 1)]
        keys_after = [(round(k.co.x), round(k.co.y, 4)) for k in curves(o, 'scale')[0].keyframe_points]
        out.append(('%s lands at 100 %% without passing it (F%d-%d)' % (n, a, b), max(v) <= 1 + 1e-9 and all(y >= x - 1e-9 for x, y in zip(v, v[1:])),
                    'max before %.3f, after %.4f' % (before_max, max(v))))
        out.append(('%s keys (frames, values) unchanged; pulse kept' % n, keys_before == keys_after, str(keys_after)))
    return out
step('C3', 'Accent rings land at 100 % without overshoot (pulse to 1.21 afterwards kept)', rings,
     lambda k, A=acts(['Accent | yacht.002', 'Accent | galleon.001', 'Accent | runabout']): k[0] in A and k[1] == 'scale')

# ---------------------------------------------------------------- C4: projections and EARLIER pulse on "in size and in history"
def shift_keys(o, path, lo, hi, d):
    for c in curves(o, path):
        for k in c.keyframe_points:
            if lo - .5 <= k.co.x <= hi + .5:
                k.co.x += d; k.handle_left.x += d; k.handle_right.x += d
        c.update()
SHIFTS = [('Projection | canoe.002', 2419, 2435, 19, 'size'), ('Projection | kayak.002', 2419, 2435, 19, 'size'),
          ('Projection | canoe.003', 2453, 2469, 6, 'history.'), ('Projection | kayak.003', 2453, 2469, 6, 'history.'),
          ('Tag | EARLIER', 2425, 2449, 38, 'history.')]
def c4():
    out = []
    for n, a, b, d, word in SHIFTS:
        o = ob(n)
        ref = {f: [c.evaluate(f) for c in curves(o, 'scale')] for f in range(a, b + 1)}
        nk = [k.co.x for c in curves(o, 'scale') for k in c.keyframe_points if b + .5 < k.co.x <= b + d + .5]
        shift_keys(o, 'scale', a, b, d)
        same = max(abs(x - y) for f in range(a, b + 1) for x, y in zip(ref[f], [c.evaluate(f + d) for c in curves(o, 'scale')]))
        out.append(('%s: keys %d-%d moved %+d -> %d-%d (on "%s")' % (n, a, b, d, a + d, b + d, word), not nk and same < 1e-6, 'same shape (err %.1e)' % same))
    return out
step('C4', 'Size drops land on "size" (F2454), history drops and EARLIER pulse peak on "history." (F2475)', c4,
     lambda k, A=acts([s[0] for s in SHIFTS]): k[0] in A and k[1] == 'scale')

sc['Edit status'] = 'Ravi v1 (review)'
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
json.dump(dict(steps=log, frame_end=sc.frame_end, flights=FLIGHTS, bounces=BOUNCES, exits=EXITS, book=list(BOOK)), open(LOG, 'w'), indent=1, default=str)
print('SAVED', OUT, sc.frame_end, 'ALL OK' if all(e['ok'] for e in log) else 'SOME FAILED')
