"""Unit 2 · Ravi v1. Applies each change to a copy of Picture-02.blend (Cut 13), timing and verifying each step.
Run: blender -b Picture-02.blend --python-exit-code 1 -P apply_u2v1.py -- OUT.blend LOG.json
All frame numbers are ORIGINAL Cut 13 Unit 2 local frames; the pause step (P) remaps everything last.
Motion grammar (Hadi): sensible physical origin, true ballistic arc (~16 frames, constant sideways speed,
gravity-like vertical, apex above start and landing ON SCREEN), grow from a 3 % dot to 100 % at the apex,
no overshoot, landing on the word frame, existing bounces untouched.
The camera looks straight down from frame 59, so "vertical" on screen is world +Y; the arc is built in
world Y (screen up) plus a real height lift in Z (so the label is airborne and its shadow separates).
"""
import bpy, sys, json, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, LOG = argv[0], argv[1]
sc = bpy.context.scene
FEND = sc.frame_end
log = []
T_FLIGHT = 16
DOT = .03

def ob(n): return bpy.data.objects[n]
def curves(o, path=None):
    ad = o.animation_data
    if not ad or not ad.action: return []
    return [c for c in ad.action.fcurves if path is None or c.data_path == path]

def all_curves():
    out = []
    for act in bpy.data.actions:
        for c in act.fcurves: out.append((act.name, c.data_path, c.array_index, c))
    return out

def snapshot():
    return {(a, p, i): [c.evaluate(f) for f in range(1, FEND + 1)] for a, p, i, c in all_curves()}

def changed(before, after, tol=1e-6):
    d = {}
    for k, v in after.items():
        b = before.get(k)
        if b is None: d[k] = 'new'; continue
        fr = [i + 1 for i, (x, y) in enumerate(zip(b, v)) if abs(x - y) > tol]
        if fr: d[k] = (min(fr), max(fr), len(fr))
    return d

def step(cid, title, fn, allowed):
    before = snapshot()
    t0 = time.perf_counter(); checks = fn(); t1 = time.perf_counter()
    after = snapshot(); d = changed(before, after)
    stray = {str(k): v for k, v in d.items() if not allowed(k)}
    t2 = time.perf_counter()
    ok = all(c[1] for c in checks) and not stray
    e = dict(id=cid, title=title, apply_s=round(t1 - t0, 3), verify_s=round(t2 - t1, 3),
             touched=len(d), stray=stray, checks=[dict(what=c[0], ok=bool(c[1]), detail=c[2] if len(c) > 2 else '') for c in checks], ok=ok)
    log.append(e)
    print('STEP', cid, 'ok' if ok else 'FAIL', e['apply_s'], e['verify_s'], flush=True)
    if not ok: print(json.dumps(e, indent=1, default=str), flush=True)

_CAM = {}
def _cam(f):
    f = min(max(f, 1), 59)            # camera keys live on frames 1-59 only
    if f not in _CAM:
        sc.frame_set(f); _CAM[f] = sc.camera.matrix_world.inverted()
    return _CAM[f]
_cd = bpy.data.objects[sc.camera.name].data
_SC = _cd.lens / _cd.sensor_width
assert _cd.sensor_fit in ('AUTO', 'HORIZONTAL') and abs(_cd.shift_x) < 1e-9 and abs(_cd.shift_y) < 1e-9
def px(p, f):
    c = _cam(f) @ p
    x = .5 + (c.x / -c.z) * _SC
    y = .5 + (c.y / -c.z) * _SC * 1280 / 720
    return x * 1280, (1 - y) * 720
def _selftest():
    for f in (45, 100):
        sc.frame_set(f); v = w2c(sc, sc.camera, Vector((-1, .3, .2)))
        a = px(Vector((-1, .3, .2)), f)
        assert abs(a[0] - v.x * 1280) < .5 and abs(a[1] - (1 - v.y) * 720) < .5, (a, v)
_selftest()

def basis_from_world(o, world, f):
    sc.frame_set(f)
    M = o.parent.matrix_world @ o.matrix_parent_inverse if o.parent else None
    return (M.inverted() @ world) if M else world.copy()

def world_of(o, f):
    sc.frame_set(f); return o.matrix_world.translation.copy()

def descendants_with_fade(o):
    return [x for x in [o, *o.children_recursive] if x.get('dissolves') and not x.get('background')]

def kill_keys(o, path, lo, hi):
    """remove keys with lo <= frame < hi"""
    for c in curves(o, path):
        for k in [k for k in c.keyframe_points if lo - 1e-3 <= k.co.x < hi - 1e-3][::-1]:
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

def design_arc(P0, P1, L, C, rise_px, lift=.25, land_px=25, head=0, margin=14):
    """Return world points for frames L..C: x linear, z linear + parabolic lift, y ballistic (screen up)."""
    T = C - L
    for gi in range(0, 400):
        g = .0005 * gi
        vy = (P1.y - P0.y) / T + g * T / 2
        pts = []
        for i in range(T + 1):
            u = i / T
            p = P0.lerp(P1, u)
            p.y = P0.y + vy * i - .5 * g * i * i
            p.z = P0.z + (P1.z - P0.z) * u + lift * 4 * u * (1 - u)
            pts.append(p)
        pp = [px(p, L + i) for i, p in enumerate(pts)]
        top = min(y for _, y in pp); ia = [y for _, y in pp].index(top)
        inside = all(-40 < x < 1320 and y - head > margin for x, y in pp)
        if not inside: break
        if pp[0][1] - top >= rise_px and pp[-1][1] - top >= land_px and 0 < ia < T:
            return dict(pts=pts, pix=pp, g=g, vy=vy, apex_i=ia, rise=pp[0][1] - top, above_land=pp[-1][1] - top, lift=lift)
    raise AssertionError('no arc')

def fly(objs, origin, S_old, C_old, C, rise_px=60, grow=True, fade_first=None, lift=.1):
    """objs move as ONE card (offsets scale with the grow factor). Rest pose = pose at C_old.
    Old float/fade between S_old and C_old is replaced by the ballistic flight L..C (L = C-16)."""
    L = C - T_FLIGHT
    B = {o.name: world_of(o, C_old) for o in objs}
    centre = sum(B.values(), Vector()) / len(objs)
    off = {n: B[n] - centre for n in B}
    rest_basis = {o.name: Vector([c.evaluate(C_old) for c in sorted(curves(o, 'location'), key=lambda c: c.array_index)]) for o in objs}
    after_ref = {o.name: [[c.evaluate(f) for c in curves(o)] for f in range(max(C, C_old) + 1, min(FEND, max(C, C_old) + 60))] for o in objs}
    sc.frame_set(C_old); head = 0
    cy = px(centre, C_old)[1]
    for o in objs:
        for x in [o, *o.children_recursive]:
            if x.type in ('MESH', 'FONT', 'CURVE') and not x.get('background') and not x.hide_render:
                head = max(head, cy - min(px(x.matrix_world @ Vector(c), C_old)[1] for c in x.bound_box))
    print('FLY', [o.name for o in objs], 'head px %.0f' % head, 'launch', px(origin, L), 'land', px(centre, C), flush=True)
    arc = None
    for mg, rp in [(14, r) for r in (rise_px, 18, 14, 10, 7, 5)] + [(2, r) for r in (10, 7, 5, 4)]:
        if rp > rise_px: continue
        try:
            arc = design_arc(origin, centre, L, C, rp, lift=lift, head=head + 2, margin=mg); rise_px = rp; break
        except AssertionError:
            pass
    assert arc, 'no arc keeps the element inside the frame'
    A = arc['apex_i']
    kfac = [DOT + (1 - DOT) * (1 - (1 - min(i, A) / A) ** 2) if grow else 1.0 for i in range(T_FLIGHT + 1)]
    lo, hi = min(S_old, L - 1), max(C, C_old)
    done_fade = set()
    for o in objs:
        kill_keys(o, 'location', lo, hi)
        if grow: kill_keys(o, 'scale', lo, hi)
        if lo < L:   # hold the rest-before pose (scale ~0 / start) until launch
            pass
        for i, p in enumerate(arc['pts']):
            f = L + i
            w = p + off[o.name] * kfac[i]
            key_loc(o, f, basis_from_world(o, w, f) if i < T_FLIGHT else rest_basis[o.name])
            if grow: key_scl(o, f, kfac[i])
        if grow: key_scl(o, L - 1, .0001)
        linear(o, 'location', L, C - 1); linear(o, 'scale', L - 1, C - 1)   # key C keeps its own (bounce) interpolation
        # visibility: replace the alpha fade-in by grow-from-dot (alpha 1 throughout), show from launch
        for x in descendants_with_fade(o):
            if x.name in done_fade: continue
            done_fade.add(x.name)
            seq = list(x['dissolves'])
            trip = [seq[j:j + 3] for j in range(0, len(seq), 3)]
            ent = [t for t in trip if t[2] == 1 and S_old - 3 <= t[0] <= max(C, C_old)]
            if not ent: continue      # its fades belong to later events (glints, glaze colour) - untouched
            first = ent[0][0]
            ca = [c for c in curves(x, 'color') if c.array_index == 3][0]
            for k in ca.keyframe_points:
                if abs(k.co.x - first) < .5: k.co.y = 1.0; k.handle_left.y = 1.0; k.handle_right.y = 1.0
            ca.update()
            hr = curves(x, 'hide_render')[0]
            ks = sorted(hr.keyframe_points, key=lambda k: k.co.x)
            k1 = [k for k in ks if abs(k.co.x - first) < .5][0]; k2 = [k for k in ks if abs(k.co.x - first - 1) < .5][0]
            k1.co.x = L - 1; k1.handle_left.x = L - 1.3; k1.handle_right.x = L - .7
            k2.co.x = L; k2.handle_left.x = L - .3; k2.handle_right.x = L + .3
            hr.update()
            x['dissolves'] = [v for t in trip if t is not ent[0] for v in t]
    # ---- checks
    o0 = objs[0]
    P = [world_of(o0, f) - off[o0.name] * kfac[f - L] for f in range(L, C + 1)]
    d2x = max(abs(P[i + 1].x - 2 * P[i].x + P[i - 1].x) for i in range(1, len(P) - 1))
    d2y = [P[i + 1].y - 2 * P[i].y + P[i - 1].y for i in range(1, len(P) - 1)]
    d2z = [P[i + 1].z - 2 * P[i].z + P[i - 1].z for i in range(1, len(P) - 1)]
    land_ok = all((world_of(o, C) - B[o.name]).length < 1e-4 for o in objs)
    after_ok = all(max([abs(a - b) for r1, r2 in zip(after_ref[o.name], [[c.evaluate(f) for c in curves(o)] for f in range(max(C, C_old) + 1, min(FEND, max(C, C_old) + 60))]) for a, b in zip(r1, r2)] or [0]) < 1e-6 for o in objs)
    sc.frame_set(L - 1); s_before = o0.matrix_world.to_scale().x
    sc.frame_set(L); s0 = o0.matrix_world.to_scale().x / max(1e-9, (o0.parent.matrix_world.to_scale().x if o0.parent else 1))
    vis = sorted({round(c.evaluate(L), 2) for o in objs for x in descendants_with_fade(o) for c in curves(x, 'hide_render') if any(S_old - 3 <= k.co.x <= max(C, C_old) + 1 for k in c.keyframe_points) or abs(c.evaluate(L - 1) - 1) < 1e-6})
    sv = [curves(o0, 'scale')[0].evaluate(f) for f in range(L - 1, C + 1)] if grow else []
    top = 1e9
    for f in range(L, C + 1):
        sc.frame_set(f)
        for o in objs:
            for x in [o, *o.children_recursive]:
                if x.type != 'MESH' and x.type != 'FONT' and x.type != 'CURVE': continue
                if x.get('background') or x.hide_render: continue
                for c in x.bound_box:
                    top = min(top, px(x.matrix_world @ Vector(c), f)[1])
    checks = [
        ('whole element stays inside the frame top (no clipping)', top >= 0, 'highest point %.0f px from the top' % top),
        ('flight %d frames %d-%d (old %d-%d)' % (C - L, L, C, S_old, C_old), C - L == T_FLIGHT, 'screen ' + json.dumps([[round(x), round(y)] for x, y in arc['pix']])),
        ('sideways speed constant (2nd diff x ~0)', d2x < 1e-5, '%.1e' % d2x),
        ('screen-vertical = gravity (2nd diff y constant)', max(d2y) - min(d2y) < 1e-5, 'g %.4f /frame^2' % arc['g']),
        ('height lift = gravity (2nd diff z constant)', max(d2z) - min(d2z) < 1e-5, 'lift %.2f' % arc['lift']),
        ('apex above launch on screen', arc['rise'] >= rise_px - 1e-6, '%.0f px above launch' % arc['rise']),
        ('apex above landing on screen', arc['above_land'] >= 25, '%.0f px above landing; apex frame %d' % (arc['above_land'], L + A)),
        ('same landing spot; lands on frame %d' % C, land_ok, ''),
        ('everything after landing untouched (60 frames)', after_ok, ''),
        ('shown from launch (hidden before)', vis == [] or vis == [0.0], str(vis)),
    ]
    if grow:
        steps = [round(b - a, 4) for a, b in zip(sv[1:A + 1], sv[2:A + 2])]
        checks += [('invisible before launch', sv[0] < 1e-3, '%.4f' % sv[0]),
                   ('starts as a 3 % dot', abs(sv[1] - DOT) < 1e-6, '%.3f' % sv[1]),
                   ('grows every frame to the apex, ease-out', all(s > 0 for s in steps) and steps == sorted(steps, reverse=True), str(steps)),
                   ('100 % at the apex, never above (no overshoot)', abs(sv[A + 1] - 1) < 1e-6 and max(sv) <= 1 + 1e-9, 'max %.4f' % max(sv))]
    return checks

def acts(*names): return [ob(n).animation_data.action.name for n in names]
def allow_card(*names):
    A = set(acts(*names))
    F = set()
    for n in names:
        for x in descendants_with_fade(ob(n)): F.add(x.animation_data.action.name)
    return lambda k: (k[0] in A and k[1] in ('location', 'scale')) or (k[0] in F and k[1] in ('color', 'hide_render'))

# ---------------------------------------------------------------- origins
sc.frame_set(100)
BOOK = Vector((-2.36, 0.05, 0.45))     # front edge of the closed dictionary, out from between the pages (cover top z .71)
BOOK_LOW = Vector((-2.30, 0.04, 0.22))  # lower in the page block: used for the tall galleon cards so the arc's apex fits under the frame top
print('BOOK on screen at frame 100:', px(BOOK, 100), 'frame 45:', px(BOOK, 45))
FOUR = world_of(ob('Numeral | 4'), 180)   # the printed 4 on the number line

# A. word labels out of the dictionary (words come from the book, as in Unit 1)
ID = [('canoe', 50, 54, 64, 68, 57), ('yacht', 84, 88, 98, 102, 92), ('galleon', 117, 121, 131, 135, 126)]
for k, sa, sp_, ca, cp, C in ID:
    names = ('ID | print ' + k, 'ID | %s plaque' % k)
    step('A-ID-' + k, '"%s" card (sticker + label) arcs out of the dictionary, grows from a dot, lands on "%s" (F%d)' % (k, k, C),
         lambda names=names, sa=sa, cp=cp, C=C: fly([ob(n) for n in names], BOOK, sa, cp, C, rise_px=25),
         allow_card(*names))
TRADE = [('galleon', 703, 720, 724), ('yacht', 738, 755, 754), ('canoe', 788, 805, 805)]
for k, s0, c0, C in TRADE:
    n = 'B013 | Card ' + k
    step('A-TR-' + k, '"%s" trade card arcs out of the dictionary, grows from a dot, lands F%d' % (k, C),
         lambda n=n, k=k, s0=s0, c0=c0, C=C: fly([ob(n)], BOOK_LOW if k == 'galleon' else BOOK, s0, c0, C, rise_px=25), allow_card(n))
RANK = [('canoe', 1541, 1558), ('yacht', 1563, 1580), ('galleon', 1585, 1602)]
for k, s0, c0 in RANK:
    n = 'Rank | ' + k
    step('A-RK-' + k, '"%s" size-order card arcs out of the dictionary, grows from a dot, lands F%d (unchanged)' % (k, c0),
         lambda n=n, k=k, s0=s0, c0=c0: fly([ob(n)], BOOK_LOW if k == 'galleon' else BOOK, s0, c0, c0, rise_px=25), allow_card(n))
step('A-ERA', '"c. 1600" era ticket arcs out of the dictionary, grows from a dot, lands on "era" (F1792)',
     lambda: fly([ob('B017 | Era ticket')], BOOK, 1752, 1769, 1792, rise_px=50), allow_card('B017 | Era ticket'))

# B. the "4" counter pops out of the printed 4 and lands under the line on "four" (F196, bounce kept)
cnt = ob('B010 | Carry the four')
def counter_in():
    return fly([cnt], FOUR, 175, 196, 196, rise_px=40, lift=.2)
step('B-4-in', 'Counter "4" hops out of the printed 4, grows from a dot, lands F196 on "four"; tap-bounce 196-217 kept',
     counter_in, lambda k: k[0] == cnt.animation_data.action.name and k[1] in ('location', 'scale'))
def counter_hop():
    start = world_of(cnt, 312)
    return fly([cnt], start, 313, 357, 357, rise_px=30, grow=False, lift=.2)
step('B-4-hop', 'Counter "4" hops to the yacht label as one ballistic arc (16 frames, was a 45-frame slide), lands F357',
     counter_hop, lambda k: k[0] == cnt.animation_data.action.name and k[1] == 'location')

# ---------------------------------------------------------------- P. pauses (picture side; voice takes move by the same amounts)
PAUSES = [  # (after frame P, delta frames, why)
    (575, +13, 'B012->B013 after "...meanings of the words?" 1.18 s -> 1.62 s (question)'),
    (772, +16, 'B013->B014 after "...twice a yacht?" 1.08 s -> 1.61 s (rhetorical question)'),
    (1020, +16, 'B014->B015 after "...about canoes?" 1.07 s -> 1.61 s (rhetorical question)'),
    (1355, -70, 'B015->B016 section shift 3.83 s -> 1.50 s (removes a 2.3 s still hold)'),
    (1900, -9, 'B017->B018 after "...to show that?" 1.89 s -> 1.59 s (question)'),
    (2182, +15, 'B018->B019 "...about size." -> "So one number..." 0.70 s -> 1.20 s (summary / idea shift)'),
    (2445, -5, 'B019->B020 idea shift 1.67 s -> 1.50 s'),
    (2700, -10, 'B020->B021 after "...independently?" 1.94 s -> 1.60 s (rhetorical question)'),
]
def pauses():
    allc = [c for _, _, _, c in all_curves()]
    checks = []
    # freeze automatic handles first so moving neighbours cannot reshape any existing motion
    for c in allc:
        for k in c.keyframe_points:
            if k.handle_left_type in ('AUTO', 'AUTO_CLAMPED', 'VECTOR'): k.handle_left_type = 'FREE'
            if k.handle_right_type in ('AUTO', 'AUTO_CLAMPED', 'VECTOR'): k.handle_right_type = 'FREE'
    def still(a, b):
        return all(abs(c.evaluate(f) - c.evaluate(a)) < 1e-7 for c in allc for f in range(a, b + 1))
    for P, d, why in sorted(PAUSES, reverse=True):
        if d > 0:
            ok = still(P, P + 1)
            for c in allc:
                for k in c.keyframe_points:
                    if k.co.x > P + .5:
                        k.co.x += d; k.handle_left.x += d; k.handle_right.x += d
                c.update()
        else:
            n = -d
            ok = still(P, P + n + 1)
            for c in allc:
                for k in [k for k in c.keyframe_points if P + .5 < k.co.x < P + n + .5][::-1]:
                    c.keyframe_points.remove(k)
                for k in c.keyframe_points:
                    if k.co.x > P + n + .5:
                        k.co.x += d; k.handle_left.x += d; k.handle_right.x += d
                c.update()
        for m in sc.timeline_markers:
            if m.frame > P: m.frame += d
        checks.append(('%+d frames after F%d: %s' % (d, P, why), ok, 'still across the edit point' if ok else 'MOTION at edit point'))
    sc.frame_end = FEND + sum(d for _, d, _ in PAUSES)
    checks.append(('new length %d frames (%+d)' % (sc.frame_end, sc.frame_end - FEND), True, ''))
    return checks

def remap(f):
    for P, d, _ in sorted(PAUSES):
        pass
    g = f
    for P, d, _ in sorted(PAUSES):
        if f > P:
            if d < 0 and f <= P - d: return None
            g += d
    return g

before_p = snapshot()
t0 = time.perf_counter(); pchecks = pauses(); t1 = time.perf_counter()
# verify: every curve, every old frame that survives, equals the new curve at the remapped frame
bad = []
cur = {(a, p, i): c for a, p, i, c in all_curves()}
for k, vals in before_p.items():
    c = cur[k]
    for f in range(1, FEND + 1):
        g = remap(f)
        if g is None: continue
        if abs(c.evaluate(g) - vals[f - 1]) > 1e-6: bad.append((str(k), f, g)); break
t2 = time.perf_counter()
pchecks.append(('every curve value preserved under the remap (all surviving frames)', not bad, str(bad[:5])))
mk = {m.name: m.frame for m in sc.timeline_markers}
pchecks.append(('markers', True, json.dumps(mk)))
log.append(dict(id='P', title='Pauses to researched values (picture keys remapped)', apply_s=round(t1 - t0, 3), verify_s=round(t2 - t1, 3),
                checks=[dict(what=c[0], ok=bool(c[1]), detail=c[2]) for c in pchecks], ok=all(c[1] for c in pchecks)))
print('STEP P', 'ok' if log[-1]['ok'] else 'FAIL', log[-1]['apply_s'], log[-1]['verify_s'], flush=True)
if not log[-1]['ok']: print(json.dumps(log[-1], indent=1))

sc['Edit status'] = 'Ravi v1 (review)'
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
json.dump(dict(steps=log, pauses=PAUSES, frame_end=sc.frame_end), open(LOG, 'w'), indent=1, default=str)
print('SAVED', OUT, sc.frame_end, 'ALL OK' if all(e['ok'] for e in log) else 'SOME FAILED')
