"""Unit 1 · Ravi v5 (from v4 script). Applies each change to a copy of Atelier.blend, timing and verifying each.
Run: blender -b Atelier-v4-input.blend --python-exit-code 1 -P apply_v4.py -- OUT.blend LOG.json
All frame numbers below are ORIGINAL Cut 13 film frames unless noted; the pause step (P) remaps them last.
"""
import bpy, sys, json, time, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, LOG = argv[0], argv[1]
sc = bpy.context.scene
log = []

def ob(n): return bpy.data.objects[n]

def curves_of(o, path=None):
    ad = o.animation_data
    if not ad or not ad.action: return []
    return [c for c in ad.action.fcurves if path is None or c.data_path == path]

def snapshot():
    """Value of every fcurve at every frame (for 'nothing else changed' checks)."""
    out = {}
    for act in bpy.data.actions:
        for c in act.fcurves:
            out[(act.name, c.data_path, c.array_index)] = [c.evaluate(f) for f in range(1, sc.frame_end + 1)]
    return out

def changed_curves(before, after, tol=1e-6):
    diff = {}
    for k, v in after.items():
        b = before.get(k)
        if b is None: diff[k] = 'new'; continue
        fr = [i + 1 for i, (x, y) in enumerate(zip(b, v)) if abs(x - y) > tol]
        if fr: diff[k] = (min(fr), max(fr), len(fr))
    return diff

def step(cid, title, fn, allowed):
    """allowed: predicate(key)->bool listing the curves this change may touch."""
    before = snapshot()
    t0 = time.perf_counter()
    checks = fn()
    t1 = time.perf_counter()
    after = snapshot()
    d = changed_curves(before, after)
    stray = {str(k): v for k, v in d.items() if not allowed(k)}
    t2 = time.perf_counter()
    ok = all(c[1] for c in checks) and not stray
    entry = dict(id=cid, title=title, apply_s=round(t1 - t0, 3), verify_s=round(t2 - t1, 3),
                 touched={str(k): v for k, v in d.items()}, stray=stray,
                 checks=[dict(what=c[0], ok=bool(c[1]), detail=c[2] if len(c) > 2 else '') for c in checks], ok=ok)
    log.append(entry)
    print('STEP', cid, 'ok' if ok else 'FAIL', entry['apply_s'], entry['verify_s'], flush=True)
    if not ok: print(json.dumps(entry, indent=1, default=str))

def world_at(o, f):
    sc.frame_set(f); return o.matrix_world.translation.copy()

# ---------------------------------------------------------------- A. origins
BOOK_WORDS = Vector((-2.33, 0.98, 0.40))     # gutter of the open dictionary, just above the pages (top z 0.358)
BOOK_ENGLISH = Vector((-1.70, 1.02, 0.40))   # centre of the right-hand page (flat while the leaves turn on the left)
SCREEN = Vector((3.50, 0.84, 1.21))          # centre of the CRT face, just in front of the glass (glass centre 3.53,0.99,1.20; faces -Y)

def ballistic(name, origin, min_apex_px=80, T_range=range(14, 19)):
    """Rebuild the flight as a true ballistic arc ending on the SAME contact spot and frame.
    Horizontal (x, y): constant speed (linear in time). Vertical: z(t) = z0 + vz*t - g*t^2/2 with g = the label's own
    bounce gravity, so flight and rebounds share one physics. Shortest T (frames) whose apex sits clearly above the
    launch point in camera view is used. Keys every frame, LINEAR (as the original build did)."""
    from bpy_extras.object_utils import world_to_camera_view
    o = ob(name)
    start, contact = int(o['launch_frame']), int(o['contact_frames'][0])
    g0 = float(o['gravity_per_frame'])
    loc = sorted(curves_of(o, 'location'), key=lambda c: c.array_index)
    b = Vector([c.evaluate(contact) for c in loc])
    after_before = [[c.evaluate(f) for c in loc] for f in range(contact, contact + 40)]
    cam = sc.camera; Wd, Ht = sc.render.resolution_x, sc.render.resolution_y
    sc.frame_set(contact)
    def px(p):
        v = world_to_camera_view(sc, cam, p); return (v.x * Wd, (1 - v.y) * Ht)
    def path(T, g):
        vz = (b.z - origin.z) / T + g * T / 2
        pts = []
        for i in range(T + 1):
            p = origin.lerp(b, i / T); p.z = origin.z + vz * i - .5 * g * i * i; pts.append(p)
        return pts, vz
    # Gravity: start from the label's own rebound gravity and raise it only as far as needed for the arc to read
    # clearly in camera view (the camera looks down 33 deg and the labels fly toward it, which flattens the arc).
    choice = None
    for T in sorted(T_range, key=lambda t: (abs(t - 16), t)):
        for gi in range(0, 60):
            gg = g0 + .0025 * gi
            pts, vz = path(T, gg); pp = [px(p) for p in pts]
            top = min(y for _, y in pp); rise = pp[0][1] - top
            inside = all(20 < x < Wd - 20 and y > 30 for x, y in pp)
            if not inside: break
            if rise >= min_apex_px:
                choice = dict(T=T, g=gg, vz=vz, rise_px=rise, top_px=top, inside=inside, pix=pp); break
        if choice: break
    assert choice, 'no arc found for ' + name
    T = choice['T']; g = choice['g']; pts, vz = path(T, g)
    L = contact - T
    for c in loc:
        for k in [k for k in c.keyframe_points if start - .5 <= k.co.x <= contact + .5 and k.co.x < contact - .5][::-1]:
            c.keyframe_points.remove(k)
    for i, p in enumerate(pts[:-1]):
        o.location = p; o.keyframe_insert('location', frame=L + i, group='Flight and impacts')
    for c in loc:
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
        c.update()
    scs = curves_of(o, 'scale')
    for c in scs:
        for k in [k for k in c.keyframe_points if start - .5 <= k.co.x < contact - .5][::-1]: c.keyframe_points.remove(k)
    grow = min(8, T - 4)
    for f, k in ((L, .0001), (L + grow, 1.0)):
        o.scale = (k, k, k); o.keyframe_insert('scale', frame=f, group='Emergence')
    for c in scs: c.update()
    o['launch_frame'] = L
    # ---- checks
    P = [Vector([c.evaluate(f) for c in loc]) for f in range(L, contact + 1)]
    d2x = max(abs(P[i+1].x - 2*P[i].x + P[i-1].x) for i in range(1, len(P) - 1))
    d2y = max(abs(P[i+1].y - 2*P[i].y + P[i-1].y) for i in range(1, len(P) - 1))
    d2z = [P[i+1].z - 2*P[i].z + P[i-1].z for i in range(1, len(P) - 1)]
    apex = max(p.z for p in P)
    after_now = [[c.evaluate(f) for c in loc] for f in range(contact, contact + 40)]
    bounce_same = max(abs(x - y) for r1, r2 in zip(after_before, after_now) for x, y in zip(r1, r2)) < 1e-6
    sc.frame_set(L); s0 = o.matrix_world.to_scale().x; w0 = o.matrix_world.translation.copy()
    sc.frame_set(contact); wc = o.matrix_world.translation.copy()
    sc.frame_set(L - 1); s_before = o.matrix_world.to_scale().x
    return [('launch at the source, invisible (scale ~0)', (w0 - origin).length < 1e-4 and s0 < 1e-3 and s_before < 1e-3, 'launch %s scale %.5f' % (tuple(round(x, 3) for x in w0), s0)),
            ('flight %d frames (%d-%d), was %d' % (T, L, contact, contact - start), 12 <= T <= 18, 'screen path ' + json.dumps([[round(x), round(y)] for x, y in choice['pix']])),
            ('horizontal speed constant (2nd diff x,y ~0)', d2x < 1e-6 and d2y < 1e-6, 'max %.2e %.2e' % (d2x, d2y)),
            ('vertical = gravity (2nd diff z = -g every frame)', max(abs(v + g) for v in d2z) < 1e-6, 'flight g %.4f (rebound g %.3f)' % (g, g0)),
            ('apex above launch and landing', apex > origin.z + 1e-3 and apex > b.z + 1e-3, 'z0 %.3f apex %.3f land %.3f' % (origin.z, apex, b.z)),
            ('apex clearly above launch on screen (>= 80 px)', choice['rise_px'] >= min_apex_px, 'rises %.0f px above launch, top y %.0f px' % (choice['rise_px'], choice['top_px'])),
            ('stays inside the frame', choice['inside'], ''),
            ('same landing spot, same frame', (wc - b).length < 1e-5, 'contact %d %s' % (contact, tuple(round(x, 3) for x in wc))),
            ('three rebounds untouched', bounce_same, 'frames %d-%d compared' % (contact, contact + 39))]

only2 = lambda *names: (lambda k: k[0] in [ob(n).animation_data.action.name for n in names] and k[1] in ('location', 'scale'))
only = lambda *names: (lambda k: k[0] in [ob(n).animation_data.action.name for n in names] and k[1] == 'location')
step('A1', 'WORDS: parabolic arc out of the open dictionary', lambda: ballistic('B001 | Words', BOOK_WORDS), only2('B001 | Words'))
step('A2', 'NUMBERS: parabolic arc out of the CRT screen', lambda: ballistic('B001 | Numbers', SCREEN), only2('B001 | Numbers'))
step('A3', 'ENGLISH: parabolic arc out of the open dictionary', lambda: ballistic('B002 | English', BOOK_ENGLISH), only2('B002 | English'))
step('A4', '"1, 2, 3…": parabolic arc out of the CRT screen', lambda: ballistic('B003 | First numbers', SCREEN), only2('B003 | First numbers'))


# ---------------------------------------------------------------- S. grow from a dot along the arc (Hadi, 21:42)
def grow_along_arc(name, dot=.03):
    """Scale: invisible before launch, a small dot (3 %) at the launch point, grows continuously with an ease-out
    through the ascent, reaches full size exactly at the apex, then stays 1.0 to landing and through the rebounds."""
    o = ob(name); L, contact = int(o['launch_frame']), int(o['contact_frames'][0])
    loc = sorted(curves_of(o, 'location'), key=lambda c: c.array_index)
    zs = [loc[2].evaluate(f) for f in range(L, contact + 1)]
    A = L + zs.index(max(zs))                      # apex frame
    scs = curves_of(o, 'scale')
    for c in scs:
        for k in [k for k in c.keyframe_points if L - 1.5 <= k.co.x < contact - .5][::-1]: c.keyframe_points.remove(k)
    o.scale = (.0001,) * 3; o.keyframe_insert('scale', frame=L - 1, group='Emergence')
    for f in range(L, A + 1):
        u = (f - L) / (A - L); k = dot + (1 - dot) * (1 - (1 - u) ** 2)
        o.scale = (k, k, k); o.keyframe_insert('scale', frame=f, group='Emergence')
    for c in scs:
        for k in c.keyframe_points:
            if L - 1.5 <= k.co.x <= contact + .5: k.interpolation = 'LINEAR'
        c.update()
    v = [scs[0].evaluate(f) for f in range(L - 1, contact + 1)]
    grows = all(b > a for a, b in zip(v[1:A - L + 1], v[2:A - L + 2]))
    steps = [round(b - a, 3) for a, b in zip(v[1:A - L + 1], v[2:A - L + 2])]
    o['grow_profile'] = [round(x, 3) for x in v]
    return [('invisible the frame before launch', v[0] < 1e-3, 'scale@%d=%.4f' % (L - 1, v[0])),
            ('starts as a dot at launch (3 %)', abs(v[1] - dot) < 1e-6, 'scale@%d=%.3f' % (L, v[1])),
            ('grows every frame until the apex', grows, 'apex frame %d (%d frames of growth)' % (A, A - L)),
            ('ease-out: growth slows toward the apex', steps == sorted(steps, reverse=True), 'per-frame growth ' + str(steps)),
            ('full size at the apex, never above 1.0', abs(v[A - L + 1] - 1) < 1e-6 and max(v) <= 1 + 1e-9, 'max %.4f' % max(v)),
            ('full size from apex through landing', all(abs(x - 1) < 1e-6 for x in v[A - L + 1:]), 'frames %d-%d' % (A, contact))]
for nm, lab in (('B001 | Words', 'WORDS'), ('B001 | Numbers', 'NUMBERS'), ('B002 | English', 'ENGLISH'), ('B003 | First numbers', '"1, 2, 3…"')):
    step('S-' + lab, lab + ' grows from a dot to full size along the arc', lambda nm=nm: grow_along_arc(nm),
         lambda k, nm=nm: k[0] == ob(nm).animation_data.action.name and k[1] == 'scale')

# ---------------------------------------------------------------- B. rationale fixes
def move_keys(curves, mapping):
    """mapping: list of (old_frame, new_frame); keys within 0.6 frames of old move to new (handles follow)."""
    n = 0
    for c in curves:
        for k in c.keyframe_points:
            for of, nf in mapping:
                if abs(k.co.x - of) < 0.6:
                    d = nf - k.co.x
                    k.co.x += d; k.handle_left.x += d; k.handle_right.x += d; n += 1
                    break
        c.update()
    return n

def numbers_exit():
    o = ob('B001 | Numbers'); cs = curves_of(o, 'scale')
    olds = sorted({round(k.co.x, 2) for c in cs for k in c.keyframe_points if k.co.x > 200})
    n = move_keys(cs, [(olds[0], 195), (olds[1], 210)])
    v = lambda f: cs[0].evaluate(f)
    return [('found the two exit keys', len(olds) == 2, 'old keys ' + str(olds)),
            ('full size until 195', abs(v(194) - 1) < 1e-4 and abs(v(195) - 1) < 1e-4, ''),
            ('gone by 210, before page 1 turns (211)', v(210) < 1e-3, 'scale@210=%.4f' % v(210)),
            ('moved %d keys' % n, n == 6, '')]
step('B1 (U1-14)', 'NUMBERS leaves before the pages turn (frames 195–210)', numbers_exit,
     lambda k: k[0] == ob('B001 | Numbers').animation_data.action.name and k[1] == 'scale')

def arrow_hold():
    body = ob('From words to numbers'); tip = ob('Direction | head')
    bc = [c for c in body.data.animation_data.action.fcurves if c.data_path == 'bevel_factor_start']
    tc = curves_of(tip, 'scale')
    bold = sorted(k.co.x for k in bc[0].keyframe_points)
    told = sorted({round(k.co.x, 2) for c in tc for k in c.keyframe_points if k.co.x > 395})
    n = move_keys(bc, [(x, x + 46) for x in bold]) + move_keys(tc, [(x, x + 46) for x in told])
    full = (bc[0].evaluate(439) < 1e-4) and abs(tc[0].evaluate(439) - .85) < 1e-3
    gone = bc[0].evaluate(452) > .999 and tc[0].evaluate(452) < 1e-3
    return [('arrow fully drawn and head on through frame 439 (was 393)', full, ''),
            ('arrow and head gone by 452', gone, ''),
            ('erase now starts after the screen pulse (420–439)', min(bold) + 46 >= 439, 'erase keys ' + str(bold) + ' -> ' + str([x + 46 for x in bold])),
            ('moved %d keys' % n, n >= 4, '')]
step('B2 (U1-27/28)', 'Curly arrow stays on screen 1.5 s longer', arrow_hold,
     lambda k: (k[1] == 'bevel_factor_start' and k[0] == ob('From words to numbers').data.animation_data.action.name)
     or (k[0] == ob('Direction | head').animation_data.action.name and k[1] == 'scale'))

def dot_on_next():
    o = ob('B006 | next step'); cs = curves_of(o, 'scale')
    olds = sorted({round(k.co.x, 2) for c in cs for k in c.keyframe_points})
    n = move_keys(cs, [(x, x + 12) for x in olds])
    v = lambda f: cs[0].evaluate(f)
    return [('dot invisible until "next" (frame 757)', v(757) < 1e-3, 'scale@757=%.4f' % v(757)),
            ('dot full by 764', abs(v(764) - 1) < 1e-3, ''), ('keys ' + str(olds) + ' -> +12', n == 6, '')]
step('B3 (U1-46)', 'Next-step dot lands on the word "next"', dot_on_next,
     lambda k: k[0] == ob('B006 | next step').animation_data.action.name)

def flatten(match_mat, socket_pick, value):
    n = 0; mats = []
    for m in bpy.data.materials:
        if not match_mat(m) or not m.node_tree or not m.node_tree.animation_data or not m.node_tree.animation_data.action: continue
        for c in m.node_tree.animation_data.action.fcurves:
            if socket_pick(c):
                for k in c.keyframe_points:
                    k.co.y = value if not callable(value) else value(c.array_index)
                    k.handle_left.y = k.co.y; k.handle_right.y = k.co.y; n += 1
                c.update(); mats.append(m.name)
    return n, sorted(set(mats))

daybreak_mats = [m.name for m in bpy.data.materials if m.name.startswith('Daybreak ·')]
def no_window_pulse():
    n, mats = flatten(lambda m: m.name.startswith('Daybreak ·'), lambda c: 'Emission' in c.data_path, 1.0)
    vals = [c.evaluate(f) for m in mats for c in bpy.data.materials[m].node_tree.animation_data.action.fcurves for f in range(900, 990)]
    return [('window materials flattened', n > 0, '%d keys on ' % n + str(mats)), ('daylight constant 1.0 through 900–990', max(abs(v - 1) for v in vals) < 1e-6, '')]
step('B4 (U1-53)', 'Remove the window daylight pulse', no_window_pulse,
     lambda k: any(k[0] == bpy.data.materials[m].node_tree.animation_data.action.name for m in daybreak_mats if bpy.data.materials[m].node_tree.animation_data))

ochre = bpy.data.materials['Junction | amber']
def no_ring_glow():
    n, mats = flatten(lambda m: m.name == 'Junction | amber', lambda c: 'Bounce' in c.data_path, .38)
    c = ochre.node_tree.animation_data.action.fcurves
    vals = [x.evaluate(f) for x in c for f in range(600, 760)]
    return [('ring glow keys flattened', n == 4, '%d keys' % n), ('glow constant 0.38 (its resting value)', max(abs(v - .38) for v in vals) < 1e-6, '')]
step('B5 (U1-39)', 'Remove the faint orange ring glow', no_ring_glow, lambda k: k[0] == ochre.node_tree.animation_data.action.name)

mint = bpy.data.materials['Glaze | seafoam']
def no_words_dim():
    seafoam = (0.8901960784313725, 0, 0)  # placeholder, replaced below
    c0 = [c for c in mint.node_tree.animation_data.action.fcurves]
    rest = {c.data_path + str(c.array_index): c.evaluate(700) for c in c0}
    n = 0
    for c in c0:
        r = rest[c.data_path + str(c.array_index)]
        for k in c.keyframe_points:
            k.co.y = r; k.handle_left.y = r; k.handle_right.y = r; n += 1
        c.update()
    vals = max(abs(c.evaluate(f) - rest[c.data_path + str(c.array_index)]) for c in c0 for f in range(690, 870))
    return [('WORDS colour keys flattened to its normal seafoam', n > 0, '%d keys' % n), ('colour constant 690–870', vals < 1e-6, ''),
            ('WORDS pulse on "words" (U1-48) kept', True, 'scale pulse 845–858 untouched')]
step('B6 (U1-42/47)', 'Remove the invisible WORDS dim and return (keep the pulse on "words")', no_words_dim,
     lambda k: k[0] == mint.node_tree.animation_data.action.name)

# ---------------------------------------------------------------- P. pauses (picture side)
BEAT = 3.53 / 8            # score beat, 0.44125 s (136 bpm), measured from the score's onset autocorrelation
FPS = 30
# cumulative voice shift (s) after each edited gap
G3, G4, G6, G8 = 1, 1, 2, 1   # v5: question pause 4 beats -> 1 beat (2.91 s -> ~1.57 s)
cum = {}
s = 0
for name, beats in (('g3', G3), ('g4', G4), ('g6', G6), ('g8', G8)):
    s += beats * BEAT; cum[name] = round(s * FPS)
C3, C6, C8 = 492, 776, 1212           # hold insertion points inside still stretches (checked below)
S4A, S4B = 518, 597                    # the pencil stroke: "begin?" ... "stop" (stretched evenly)
d3 = cum['g3']; d4 = cum['g4'] - cum['g3']; d6 = cum['g6'] - cum['g4']; d8 = cum['g8'] - cum['g6']

def W(x):
    y = x
    if x > C3: y += d3
    if x > S4A: y += d4 * min(1.0, (x - S4A) / (S4B - S4A))
    if x > C6: y += d6
    if x > C8: y += d8
    return y

def pauses():
    # still-frame checks: no curve changes value across each insertion point
    allc = [c for act in bpy.data.actions for c in act.fcurves]
    def still(a, b): return all(abs(c.evaluate(f) - c.evaluate(a)) < 1e-7 for c in allc for f in range(a, b + 1))
    def keyfree(a, b): return not any(a <= k.co.x <= b for c in allc for k in c.keyframe_points)
    checks = [('frames 489–496 are still (hold point 492)', still(489, 496), ''),
              ('frames 766–785 are still (hold point 776)', still(766, 785), ''),
              ('frames 1192–1233 are still (hold point 1212)', still(1192, 1233), ''),
              ('no keyframes at the hold points', keyfree(C3 - .5, C3 + .5) and keyfree(C6 - .5, C6 + .5) and keyfree(C8 - .5, C8 + .5), '')]
    # what moves inside the stretched pencil window, besides the pencil?
    movers = sorted({act.name for act in bpy.data.actions for c in act.fcurves
                     if any(abs(c.evaluate(f) - c.evaluate(f - 1)) > 1e-7 for f in range(S4A + 1, S4B + 1))})
    checks.append(('only the pencil and its line move during 518–597', all(('Pencil' in m) or ('single idea' in m) or ('A single' in m) for m in movers), str(movers)))
    for act in bpy.data.actions:
        for c in act.fcurves:
            for k in c.keyframe_points:
                x = k.co.x; nx = W(x)
                k.handle_left.x = W(k.handle_left.x) if k.handle_left.x > 0 else k.handle_left.x + (nx - x)
                k.handle_right.x = W(k.handle_right.x)
                k.co.x = nx
            c.update()
    for m in sc.timeline_markers:
        m.frame = round(W(m.frame))
    for o in sc.objects:
        for prop in ('arrival_frame', 'launch_frame'):
            if prop in o: o[prop] = round(W(o[prop]))
        if 'contact_frames' in o: o['contact_frames'] = [round(W(f)) for f in o['contact_frames']]
    old_end = sc.frame_end
    sc.frame_end = old_end + cum['g8']
    checks.append(('new length %d frames (%.3f s)' % (sc.frame_end, sc.frame_end / 30), sc.frame_end == 1290 + cum['g8'], ''))
    checks.append(('pencil line still ends on "stop"', round(W(597)) == 597 + cum['g4'], 'old 597 -> %d' % round(W(597))))
    return checks
step('P', 'Pauses: add music beats of silence at four boundaries', pauses, lambda k: True)

json.dump(dict(steps=log, cum_frames=cum, beat=BEAT, holds=dict(C3=C3, C6=C6, C8=C8, stretch=[S4A, S4B]),
               d=dict(d3=d3, d4=d4, d6=d6, d8=d8), frame_end=sc.frame_end), open(LOG, 'w'), indent=1, default=str)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT, sc.frame_end)
