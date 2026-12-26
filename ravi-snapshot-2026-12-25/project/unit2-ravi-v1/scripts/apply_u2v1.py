"""Unit 2 · Ravi v1. Applies each change to a copy of Picture-02.blend (Cut 13), timing and verifying each step.
Run: blender -b Picture-02.blend --python-exit-code 1 -P apply_u2v1.py -- OUT.blend LOG.json
All frame numbers are ORIGINAL Cut 13 Unit 2 local frames; the pause step (P) remaps everything last.
Motion grammar (Hadi): sensible physical origin, true ballistic arc (~16 frames, constant sideways speed,
gravity-like vertical, apex above start and landing ON SCREEN), grow from a 3 % dot to 100 % at the apex,
no overshoot, landing on the word frame, existing bounces untouched.
The camera looks straight down from frame 59, so "vertical" on screen is world +Y; the arc is built in
world Y (screen up) plus a real height lift in Z (so the label is airborne and its shadow separates).
"""
import bpy, sys, json, time, os
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import exits as KEXIT
import motion as KIT   # shared motion grammar (same code as Unit 1; see kit/test_unit1_regression.py)
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, LOG = argv[0], argv[1]
sc = bpy.context.scene
FEND = sc.frame_end
log = []
T_FLIGHT = KIT.FLIGHT_FRAMES
DOT = KIT.DOT
UP = Vector((0, 1, .3))   # Unit 2 camera looks straight down: screen-up = world +Y, plus a real height lift (+Z, 0.3 per unit)
EDGE = 6                  # px the whole element must stay inside the frame top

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

FLIGHTS = {}
BOUNCES = {}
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

def design_arc(P0, P1, L, C, corners):
    """Shared rule (kit.solve_arc, identical to Unit 1): smallest gravity whose apex is >= 80 px above launch on
    screen, whole element inside the frame; else the highest arc that fits (reported, met=False)."""
    T = C - L
    def fits(pix, pts):   # every bounding-box corner of the full-size element stays >= EDGE px below the frame top
        return all(-40 < x < 1320 for x, _ in pix) and all(px(p + w, L + i)[1] > EDGE for i, p in enumerate(pts) for w in corners)
    return KIT.solve_arc(P0, P1, T, UP, lambda p, i: px(p, L + i), g0=0.0, g_step=.0005,
                         min_rise_px=KIT.MIN_RISE_PX, fits=fits, min_above_land_px=25)

def fly(objs, origin, S_old, C_old, C, grow=True):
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
    corners = []
    sc.frame_set(C_old)
    for o in objs:
        for x in [o, *o.children_recursive]:
            if x.type in ('MESH', 'FONT', 'CURVE') and not x.get('background') and not x.hide_render:
                corners += [x.matrix_world @ Vector(c) - centre for c in x.bound_box]
    arc = design_arc(origin, centre, L, C, corners)
    A = arc['apex_i']
    kfac = KIT.grow_profile(T_FLIGHT, A, DOT) if grow else [1.0] * (T_FLIGHT + 1)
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
        ('height lift = gravity (2nd diff z constant)', max(d2z) - min(d2z) < 1e-5, 'up vector ' + str(tuple(UP))),
        ('apex above launch on screen (shared rule: >= 80 px, else highest arc that fits)', arc['rise_px'] > 0, '%.1f px above launch; 80 px target %s' % (arc['rise_px'], 'MET' if arc['met'] else 'NOT MET - frame top limits it')),
        ('apex above landing on screen', arc['above_land_px'] >= 25, '%.0f px above landing; apex frame %d' % (arc['above_land_px'], L + A)),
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
    FLIGHTS[objs[0].name] = dict(L=L, C=C, rise_px=round(arc['rise_px'], 1), met=arc['met'], g=arc['g'], top_px=round(top, 1))
    return checks

def land_bounces(objs, C):
    """Unit 1's landing (kit.bounce_heights): contacts C, C+9, C+15, C+19, one gravity, heights 1 : .444 : .198.
    Height along UP; gravity chosen so the first hop peaks at Unit 1's measured 22.9 px on screen."""
    N = sum(KIT.U1_HOPS)
    rest = {o.name: world_of(o, C) for o in objs}
    centre = sum(rest.values(), Vector()) / len(objs)
    static = all((world_of(o, f) - rest[o.name]).length < 1e-6 for o in objs for f in range(C, C + N + 1))
    after_ref = {o.name: [[c.evaluate(f) for c in curves(o)] for f in range(C + N + 1, min(FEND, C + N + 60))] for o in objs}
    y0 = px(centre, C)[1]
    def peak_px(g):
        return max(y0 - px(centre + UP * h, C + j)[1] for j, h in enumerate(KIT.bounce_heights(g)))
    lo, hi = 0.0, .05
    for _ in range(60):
        mid = (lo + hi) / 2
        if peak_px(mid) < KIT.U1_HOP_PX: lo = mid
        else: hi = mid
    g = (lo + hi) / 2
    H = KIT.bounce_heights(g)
    for o in objs:
        for j, h in enumerate(H):
            f = C + j
            key_loc(o, f, basis_from_world(o, rest[o.name] + UP * h, f))
        linear(o, 'location', C, C + N - 1)
    # checks
    o0 = objs[0]
    got = [(world_of(o0, C + j) - rest[o0.name]) for j in range(N + 1)]
    hs = [v.y / UP.y for v in got]
    err = max(abs(a - b) for a, b in zip(hs, H))
    along = max((v - UP * (v.y / UP.y)).length for v in got)
    cons = [j for j in range(N + 1) if abs(hs[j]) < 1e-6]
    pk = [max(hs[a:b + 1]) for a, b in zip(KIT.contact_frames(0)[:-1], KIT.contact_frames(0)[1:])]
    after_ok = all(max([abs(a - b) for r1, r2 in zip(after_ref[o.name], [[c.evaluate(f) for c in curves(o)] for f in range(C + N + 1, min(FEND, C + N + 60))]) for a, b in zip(r1, r2)] or [0]) < 1e-6 for o in objs)
    pxpk = [y0 - px(centre + UP * h, C + j)[1] for j, h in enumerate(H)]
    BOUNCES[o0.name] = dict(C=C, g=g, hop_px=[round(max(pxpk[a:b + 1]), 1) for a, b in zip(KIT.contact_frames(0)[:-1], KIT.contact_frames(0)[1:])])
    return [('card was at rest through the bounce window (nothing else moves it)', static, 'frames %d-%d' % (C, C + N)),
            ('touches down on frames %s (Unit 1: C, +9, +15, +19)' % [C + j for j in cons], cons == KIT.contact_frames(0), ''),
            ('each hop is a gravity parabola (matches kit within 1e-6)', err < 1e-6 and along < 1e-6, 'err %.1e' % err),
            ('hop peaks shrink 10g : 4.5g : 2g, as Unit 1 (one gravity)', all(abs(a - b * g) < 1e-6 for a, b in zip(pk, (10, 4.5, 2))), str([round(x, 4) for x in pk])),
            ('first hop %.1f px on screen (Unit 1 measured 22.9 px)' % max(pxpk[:10]), abs(max(pxpk[:10]) - KIT.U1_HOP_PX) < .2, 'hops px %s' % BOUNCES[o0.name]['hop_px']),
            ('everything after the last contact untouched (60 frames)', after_ok, '')]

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
         lambda names=names, sa=sa, cp=cp, C=C: fly([ob(n) for n in names], BOOK, sa, cp, C),
         allow_card(*names))
TRADE = [('galleon', 703, 720, 724), ('yacht', 738, 755, 754), ('canoe', 788, 805, 793)]   # canoe has no word cue; lands 12 frames earlier so its 19-frame landing ends before the trade starts at F812
for k, s0, c0, C in TRADE:
    n = 'B013 | Card ' + k
    step('A-TR-' + k, '"%s" trade card arcs out of the dictionary, grows from a dot, lands F%d' % (k, C),
         lambda n=n, k=k, s0=s0, c0=c0, C=C: fly([ob(n)], BOOK_LOW if k == 'galleon' else BOOK, s0, c0, C), allow_card(n))
RANK = [('canoe', 1541, 1558), ('yacht', 1563, 1580), ('galleon', 1585, 1602)]
for k, s0, c0 in RANK:
    n = 'Rank | ' + k
    step('A-RK-' + k, '"%s" size-order card arcs out of the dictionary, grows from a dot, lands F%d (unchanged)' % (k, c0),
         lambda n=n, k=k, s0=s0, c0=c0: fly([ob(n)], BOOK_LOW if k == 'galleon' else BOOK, s0, c0, c0), allow_card(n))
step('A-ERA', '"c. 1600" era ticket arcs out of the dictionary, grows from a dot, lands on "era" (F1792)',
     lambda: fly([ob('B017 | Era ticket')], BOOK, 1752, 1769, 1792), allow_card('B017 | Era ticket'))

# B. the "4" counter pops out of the printed 4 and lands under the line on "four" (F196, bounce kept)
cnt = ob('B010 | Carry the four')
def counter_in():
    return fly([cnt], FOUR, 175, 196, 196)
step('B-4-in', 'Counter "4" hops out of the printed 4, grows from a dot, lands F196 on "four"; tap-bounce 196-217 kept',
     counter_in, lambda k: k[0] == cnt.animation_data.action.name and k[1] in ('location', 'scale'))
def counter_hop():
    start = world_of(cnt, 312)
    return fly([cnt], start, 313, 357, 357, grow=False)
step('B-4-hop', 'Counter "4" hops to the yacht label as one ballistic arc (16 frames, was a 45-frame slide), lands F357',
     counter_hop, lambda k: k[0] == cnt.animation_data.action.name and k[1] == 'location')

# L. Unit 1 landing: three shrinking rebounds after touchdown, on every flying card (parent follow-up 00:27)
LAND = [(('ID | print canoe', 'ID | canoe plaque'), 57), (('ID | print yacht', 'ID | yacht plaque'), 92), (('ID | print galleon', 'ID | galleon plaque'), 126),
        (('B013 | Card galleon',), 724), (('B013 | Card yacht',), 754), (('B013 | Card canoe',), 793),
        (('Rank | canoe',), 1558), (('Rank | yacht',), 1580), (('Rank | galleon',), 1602), (('B017 | Era ticket',), 1792)]
for names, C in LAND:
    step('L-' + names[0].split('| ')[-1].replace(' ', '-'), '%s lands with Unit 1\'s three shrinking bounces (F%d-%d)' % (names[0], C, C + sum(KIT.U1_HOPS)),
         lambda names=names, C=C: land_bounces([ob(n) for n in names], C),
         lambda k, A=set(acts(*names)): k[0] in A and k[1] == 'location')

# ---------------------------------------------------------------- X. exits per asset (Hadi, Dec 23 00:46)
EXITS = []
OUTSIDE = {}
KEEP_TO = {}
def shrink_exit(assets, a, b, why):
    """Replace the group alpha fade (a..b) by Unit 1's shrink (14 frames, ease in-out) on each asset, about its own
    origin. Alpha held at 1 (the fade is removed from the dissolve list); hide at the old fade end is kept."""
    S, E = KIT.shrink_window(a, b)
    objs = [ob(n) for n in assets]
    touched = []
    later_ok = True
    keyed = []
    for o in objs:
        sc.frame_set(S); s0 = Vector(o.scale)
        if o.matrix_world.to_scale().x > 1e-3:
            assert max(s0) - min(s0) < 1e-6, 'non-uniform scale on ' + o.name
            if o.animation_data and o.animation_data.action:
                kill_keys(o, 'scale', S + .5, E + .5)
            sc_before = [[c.evaluate(f) for f in range(1, FEND + 1)] for c in curves(o, 'scale')]
            saved = {(c.array_index, round(k.co.x, 3)): (k.interpolation, k.handle_left_type, k.handle_right_type, tuple(k.handle_left), tuple(k.handle_right))
                     for c in curves(o, 'scale') for k in c.keyframe_points}
            KEXIT.exit_shrink(o, S, KIT.U1_SHRINK_FRAMES, full=s0.x)    # shared kit helper (Unit 1 exit)
            for c in curves(o, 'scale'):   # the kit re-types every scale key; restore the keys outside this exit
                for k in c.keyframe_points:
                    v = saved.get((c.array_index, round(k.co.x, 3)))
                    if v and not (abs(k.co.x - S) < .5 or abs(k.co.x - E) < .5):
                        k.interpolation, k.handle_left_type, k.handle_right_type = v[:3]; k.handle_left, k.handle_right = v[3], v[4]
                c.update()
            sc_after = [[c.evaluate(f) for f in range(1, FEND + 1)] for c in curves(o, 'scale')]
            outside = [abs(x - y) for b1, a1 in zip(sc_before, sc_after) for f, (x, y) in enumerate(zip(b1, a1), 1) if f < S - 1]
            OUTSIDE[o.name] = max(outside or [0])
            keyed.append(o)
        for x in [o, *o.children_recursive]:
            if not x.get('dissolves') or x.get('background'): continue
            seq = list(x['dissolves']); trip = [seq[j:j + 3] for j in range(0, len(seq), 3)]
            ex = [t for t in trip if a - 3 <= t[0] <= b + 3 and t[2] == 0]
            if not ex: continue
            t = ex[0]
            ca = [c for c in curves(x, 'color') if c.array_index == 3][0]
            for k in ca.keyframe_points:
                if abs(k.co.x - t[1]) < .5: k.co.y = 1.0; k.handle_left.y = 1.0; k.handle_right.y = 1.0
            ca.update()
            x['dissolves'] = [v for tt in trip if tt is not t for v in tt]
            touched.append(x.name)
    # checks
    vis = []
    for f in range(a, b + 1):
        sc.frame_set(f)
        for n in touched:
            x = ob(n); al = [c for c in curves(x, 'color') if c.array_index == 3][0].evaluate(f)
            if not x.hide_render and abs(al - 1) > 1e-6: vis.append((n, f, round(al, 3)))
    prof = []
    for o in keyed:
        c = curves(o, 'scale')[0]; v = [c.evaluate(f) for f in range(S, E + 1)]
        prof.append(all(y <= x0 + 1e-9 for x0, y in zip(v, v[1:])) and v[-1] < 1e-6)
    hid = all(ob(n).hide_render for n in touched for _ in [sc.frame_set(b + 1)])
    EXITS.append(dict(assets=list(assets), cut13_exit='fade %d-%d' % (a, b), v1_exit='shrink %d-%d' % (S, E), reason=why, fade_objects=len(touched)))
    return [('shrinks 1 -> 0 over %d frames (Unit 1), F%d-%d, ease in-out' % (E - S, S, E), all(prof) and E - S == KIT.U1_SHRINK_FRAMES, '%d assets shrink (%d already gone)' % (len(prof), len(objs) - len(prof))),
            ('no alpha fade left: fully opaque until hidden', not vis, str(vis[:3])),
            ('hidden after the old fade end as before', hid, '%d objects' % len(touched)),
            ('gone before it is hidden (shrink ends <= old fade end)', E <= b, ''),
            ('scale untouched outside the exit (all earlier motion kept)', all(OUTSIDE[o.name] < 1e-6 for o in keyed), str({o.name: OUTSIDE[o.name] for o in keyed if OUTSIDE[o.name] >= 1e-6}))]

def acts_tree(names):
    out = set()
    for n in names:
        for x in [ob(n), *ob(n).children_recursive]:
            if x.animation_data and x.animation_data.action: out.add(x.animation_data.action.name)
    return out
XLIST = [
 ('X1', ['Assignment | canoe', 'Assignment | yacht', 'Assignment | galleon', 'B010 | Carry the four', 'Name tag | brass eye', 'Name tag | linen loop', 'B010 | Match the lookup'], 419, 455,
  'Word ID cards, counter "4" and name tag are single props that arrived by growing from a dot: shrinking back mirrors the entrance, and matches Unit 1 (words, numbers, card all shrink).'),
 ('X2', ['B013 | Card canoe'], 1037, 1063, 'Single word card leaving alone: shrink, same as the word cards before and after it.'),
 ('X3', ['B013 | Card yacht', 'B013 | Card galleon', 'B015 | anything plaque', 'B015 | Composing tip'], 1228, 1260, 'Word cards and their plaque: shrink, consistent with X1 and X2 (no mixing within a few seconds).'),
 ('X4', ['B013 | Folding rule', 'B015 | 4 to 8'], 1434, 1469, 'The folding rule with its "twice" tag and ink link is one solid prop: it shrinks as one piece into its centre; the "4 to 8" bracket shrinks into its own base.'),
 ('X5', ['B016 | Right means larger'], 1704, 1721, 'The arrow grew out of its tail; it shrinks back into its tail (Unit 1 diagram precedent: shrink).'),
 ('X6', ['B019 | Recall the tag'], 2269, 2281, 'Tag and its hook: shrink, because the stops right beside it shrink at the same moment (F2277): one exit type, not two.'),
 ('X7', ['B016 | Qualitative size'], 2464, 2481, 'The "smaller - SIZE - larger" guide grew in from 0 (F1600-1619); it shrinks back the same way, like Unit 1 words.'),
]
for xid, names, a, b, why in XLIST:
    step(xid, 'Exit by shrink (was fade %d-%d): %s' % (a, b, ', '.join(names)), lambda names=names, a=a, b=b, why=why: shrink_exit(names, a, b, why),
         lambda k, A=acts_tree(names), names=names: (k[0] in A and k[1] in ('scale', 'color', 'hide_render')) or (k[1] == 'scale' and k[0] in [n + 'Action' for n in names]))

# ---------------------------------------------------------------- P. pauses (picture side; voice takes move by the same amounts)
PAUSES = [  # (after frame P, delta frames, why)
    (575, +13, 'B012->B013 after "...meanings of the words?" 1.18 s -> 1.62 s (question)'),
    (775, +16, 'B013->B014 after "...twice a yacht?" 1.08 s -> 1.61 s (rhetorical question)'),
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
json.dump(dict(steps=log, pauses=PAUSES, frame_end=sc.frame_end, flights=FLIGHTS, bounces=BOUNCES, exits=EXITS), open(LOG, 'w'), indent=1, default=str)
print('SAVED', OUT, sc.frame_end, 'ALL OK' if all(e['ok'] for e in log) else 'SOME FAILED')
