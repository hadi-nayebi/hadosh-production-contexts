#!/usr/bin/env python3
"""J0177 / P080: build B086b-B087 (rough pass) into the stretch fragment b086b-087.json.
Generator = data only: writes JSON (glass layer + one space3d world layer + anchored chips/tags + two screen tags, space
s086b, styles, cues, signals) and one muse-polylines/1 data asset; copies chip/tag images made by assets.py. Player generic.

Story (PLN-P062 P080, final_script.json), continuing P079's B086a end state (English + Spanish glass sheets, boat/house
arrows, gold barco/casa arrows, teal translation step), same world coordinates (B082/B083: ball radius 1, arrows from O):
  B086b "How does a model learn steps like this?" step pulses on "steps", then fades; three more arrow pairs join both
        sheets ("many"); the whole Spanish fan turns ~28 deg inside its sheet (the not-yet-learned state). "millions of
        translated sentences": faint sentence strips appear on both sheets, one pair typeset (the boat is small / el barco
        es pequeno), faint links pair them across the gap.
  B086c "Directions are so alike": a dashed ghost of the English fan slides across onto the Spanish sheet: same shape,
        only turned. "each translated pair" link draws, pulses on "pair". "helps line up many at once": the Spanish fan
        turns back as ONE move, all five arrows align with their ghosts at once; five parallel steps draw across the gap.
  B086d "Keep the meaning, change the language": boat halo, a dot rides the step boat->barco, barco halo. "text
        calculator": ink caption + "boat + -> Spanish = barco" row (screen-fixed, top); "translation" under it.
  B086e "Back in concept space": Spanish sheet, gold arrows, steps, captions go; camera pulls back; the ball returns
        around the English arrows; "concept space" caption; "tokens": three token chips on the ball; caption turns into
        "token space".
  B087  camera moves to the boat arrow, chip pulses on "boat"; the arrow's road continues (dashed) to a "boatness" chip;
        "Can a phrase take us there too?": a dotted route with a "?" heads toward boatness and stops short (hand-off to
        B088, which builds the phrase).
Every key is on a voice cue v-<beat> (= placed clip start) + an offset measured on the Ravi take (words.json + waveform
onsets.json), so a time_insert / clone swap only moves the five v- cues. Positions are illustrative (seeded/hand data).
Start state + camera pose/velocity come from P079's build (plans/jobs/J0171-b083-build/build_out.json + its gen params);
re-run this generator if P079's build changes.
"""
import json, math, pathlib, shutil, os, random

HERE = pathlib.Path(__file__).resolve().parent
POL = pathlib.Path.home() / 'workspace/section-zero/polish'
WT = pathlib.Path(os.environ.get('WT', str(POL / 'pipeline/jobs/J0177-p080/wt')))
SC = WT / 'system/scenes'
FRAG = SC / 'section-zero/b086b-087.json'
ROOT = SC / 'section-zero-b001-035.final.json'
ADIR_REL = 'assets/opening/muse/b086b-087'
ADIR = SC / ADIR_REL
ASRC = HERE / 'src'
P079 = POL / 'plans/jobs/J0171-b083-build'
W, H = 1280, 720
SPACE = 's086b'
FILM_LAG = 2.133333
PAR = json.loads(os.environ.get('P080PAR') or ((HERE / 'params.json').read_text() if (HERE / 'params.json').exists() else '{}'))
def PV(k, d): return PAR.get(k, d)
BEATS = ['B086b', 'B086c', 'B086d', 'B086e', 'B087']
ON = json.loads((HERE / 'onsets.json').read_text())
WD = json.loads((HERE / 'words.json').read_text())
def ob(b, k): return ON[f'{b}:{k}']

def T(b, off): return [f'f-{b}', round(off, 3)]
def TV(b, off): return [f'v-{b}', round(off, 3)]

def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, k): return [x * k for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)); return [x / l for x in a]
def lerp(a, b, u): return [a[i] + (b[i] - a[i]) * u for i in range(3)]
def R3(v): return [round(x, 5) for x in v]
def rot(v, axis, deg):
    k = norm(axis); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return add(add(mul(v, c), mul(cross(k, v), s)), mul(k, dot(k, v) * (1 - c)))

class Cam:
    def __init__(s, eye, target, fov=40):
        s.eye = eye; s.view = norm(sub(target, eye)); s.right = norm(cross(s.view, [0, 0, 1])); s.up = cross(s.right, s.view)
        s.f = (H / 2) / math.tan(math.radians(fov) / 2)
    def p(s, P):
        v = sub(P, s.eye); d = dot(v, s.view)
        return (W / 2 + s.f * dot(v, s.right) / d, H / 2 - s.f * dot(v, s.up) / d, d)

def hermite(keys, tangents, tt):
    i = max(k for k in range(len(keys) - 1) if keys[k][0] <= tt + 1e-9) if tt < keys[-1][0] else len(keys) - 2
    ta, tb = keys[i][0], keys[i + 1][0]; h = tb - ta; uu = (tt - ta) / h
    h00, h10, h01, h11 = 2*uu**3 - 3*uu**2 + 1, uu**3 - 2*uu**2 + uu, -2*uu**3 + 3*uu**2, uu**3 - uu**2
    out = []
    for comp in (1, 2):
        p0, p1 = keys[i][comp], keys[i + 1][comp]; m0, m1 = tangents[i][comp - 1], tangents[i + 1][comp - 1]
        out.append([h00 * p0[k] + h10 * h * m0[k] + h01 * p1[k] + h11 * h * m1[k] for k in range(3)])
    return out

def p079_state():
    """P079's camera at its stretch end (pose + velocity) and its geometry, from its build_out.json (P079 spline rules)."""
    bo = json.loads((P079 / 'build_out.json').read_text())
    keys = [(k[0], k[1], k[2]) for k in bo['keys']]
    def tan(i):
        if i == len(keys) - 1:
            return [mul(sub(keys[i][c], keys[i - 1][c]), 0.35 / (keys[i][0] - keys[i - 1][0])) for c in (1, 2)]
        return [mul(sub(keys[i + 1][c], keys[i - 1][c]), 1 / (keys[i + 1][0] - keys[i - 1][0])) for c in (1, 2)]
    tg = [None] + [tan(i) for i in range(1, len(keys))]
    tg[0] = tg[1]
    return bo, keys, tg, (lambda t: hermite(keys, tg, t))

# ===================================================================================================
def build(frag):
    VC = {}
    for r in frag['audio_runs']['voice-b086b-087']:
        VC[{'voice-b086b': 'B086b', 'voice-b086c': 'B086c', 'voice-b086d': 'B086d', 'voice-b086e': 'B086e', 'voice-b087': 'B087'}[r['id']]] = r['time'][0]
    beat_start, beat_end = frag['beats'][0]['start'], frag['beats'][-1]['end']
    bo, k79, tg79, cam79 = p079_state()
    P = bo['pts']
    O, Os = [0, 0, 0], P['os']
    boat, house, barco, casa = P['boat'], P['house'], P['barco'], P['casa']
    d = Os
    u = norm(boat); v = norm(sub(house, mul(u, dot(house, u)))); nE = norm(cross(u, v)); dn = norm(d)
    pts = {k: R3(P[k]) for k in ('o', 'os', 'boat', 'house', 'mid-step')}
    f79 = json.loads(sorted((POL / 'pipeline/jobs').glob('J0171*/wt/system/scenes/section-zero/b083-086a.json'))[0].read_text())
    trt = f79['spaces']['s083']['points']['tr-tag']
    pts['tr-tag'] = R3(trt[-1][1] if isinstance(trt[0][0], list) else trt)
    for i in range(4): pts[f'e{i}'] = R3(P[f'e{i}']); pts[f's{i}'] = R3(P[f's{i}'])
    shE, shS = [P[f'e{i}'] for i in range(4)], [P[f's{i}'] for i in range(4)]
    ins = lambda o, a, b: add(o, add(mul(u, a), mul(v, b)))     # a point inside a sheet (sheet coords a along u, b along v)

    # ---------- English directions: boat, house + three more (seeded, inside the sheet, not crowding boat/house) ----------
    def ab_of(p): return dot(p, u), dot(p, v)
    extra_ab = PV('extra_ab', [[0.62, 0.62], [0.95, -0.24], [0.30, 0.74]])
    E = {'boat': boat, 'house': house}
    for i, (a, b) in enumerate(extra_ab): E[f'x{i}'] = ins(O, a, b)
    names = list(E)
    # ---------- the Spanish fan turns inside its sheet about Os (axis = sheet normal) ----------
    ROT = PV('rot', -28.0)
    out0, out1 = VC['B086b'] + PV('rot_out', [2.15, 3.05])[0], VC['B086b'] + PV('rot_out', [2.15, 3.05])[1]
    back0, back1 = VC['B086c'] + ob('B086c', 'line') - 0.05, VC['B086c'] + ob('B086c', 'line') + 0.95
    def ease(x): return x * x * (3 - 2 * x)
    def dec(x): return 1 - (1 - x) ** 2.2
    def ang(t):
        if t <= out0: return 0.0
        if t < out1: return ROT * dec((t - out0) / (out1 - out0))
        if t <= back0: return ROT
        if t < back1: return ROT * (1 - ease((t - back0) / (back1 - back0)))
        return 0.0
    samp = sorted(set([round(out0 + (out1 - out0) * i / 14, 4) for i in range(15)] + [round(back0 + (back1 - back0) * i / 15, 4) for i in range(16)]))
    def spn(nm):   # track for the Spanish partner of English point nm
        rel = sub(add(E[nm], d), Os)
        keys = []
        for t in samp:
            cue = 'B086b' if t < VC['B086c'] - 0.2 else 'B086c'
            keys.append([TV(cue, t - VC[cue]), R3(add(Os, rot(rel, nE, ang(t)))), 'linear'])
        return keys
    for nm in names:
        pts[f'E-{nm}'] = R3(E[nm]); pts[f'S-{nm}'] = spn(nm)
    pts['barco'] = pts['S-boat']; pts['casa'] = pts['S-house']
    # ghost of the English fan sliding onto the Spanish sheet (B086c "Directions are so alike")
    g0, g1 = VC['B086c'] + PV('ghost', [0.25, 1.35])[0], VC['B086c'] + PV('ghost', [0.25, 1.35])[1]
    pts['G-o'] = [[TV('B086c', g0 - VC['B086c']), R3(O)], [TV('B086c', g1 - VC['B086c']), R3(Os), 'standard']]
    for nm in names:
        pts[f'G-{nm}'] = [[TV('B086c', g0 - VC['B086c']), R3(E[nm])], [TV('B086c', g1 - VC['B086c']), R3(add(E[nm], d)), 'standard']]
    # traveller along the boat->barco step (B086d "change the language")
    c0, c1 = ob('B086d', 'change') - 0.05, ob('B086d', 'language') + 0.25
    pts['rider'] = [[TV('B086d', c0), R3(boat)], [TV('B086d', c1), R3(add(boat, d)), 'standard']]

    # ---------- sentence strips (B086b "millions of translated sentences"): seeded, static on both sheets ----------
    rng = random.Random(86)
    strips = []
    while len(strips) < PV('nstrips', 10):
        a, b = rng.uniform(0.0, 1.05), rng.uniform(-0.22, 0.70)
        if min(math.hypot(a - aa, b - bb) for aa, bb in [ab_of(E[n]) for n in names] + [(0.62, -0.12), (0.62, -0.12)]) < 0.13: continue
        if any(math.hypot(a - s[0], b - s[1]) < 0.16 for s in strips): continue
        strips.append((a, b, rng.uniform(0.07, 0.14)))
    for i, (a, b, L) in enumerate(strips):
        pts[f'stE{i}a'] = R3(ins(O, a, b)); pts[f'stE{i}b'] = R3(ins(O, a + L, b))
        pts[f'stS{i}a'] = R3(ins(Os, a, b)); pts[f'stS{i}b'] = R3(ins(Os, a + L, b))
        pts[f'stE{i}m'] = R3(ins(O, a + L / 2, b)); pts[f'stS{i}m'] = R3(ins(Os, a + L / 2, b))
    sa, sb = PV('sent_ab', [0.62, -0.14])
    pts['sentE'] = R3(ins(O, sa, sb)); pts['sentS'] = R3(ins(Os, sa, sb))

    # ---------- concept / token space (B086e) ----------
    pts['tagC'] = R3(PV('tagC', [0.0, 0.0, 1.22]))
    tok_dirs = PV('tok_dirs', {'water': [-0.15, -0.95, -0.55], 'sail': [-0.95, -0.25, 0.45], 'ness': [-0.35, -0.75, 0.75]})
    for k, dv in tok_dirs.items(): pts[f'tok-{k}'] = R3(norm(dv))
    # ---------- B087: boat road -> boatness, question route ----------
    bness = mul(boat, PV('bness_k', 1.55)); pts['boatness'] = R3(bness)
    q0 = PV('q0', None) or add(mul(v, 0.95), mul(u, 0.05))
    qend = lerp(q0, bness, 0.80)
    ctrl = add(lerp(q0, bness, 0.5), mul(dn, -0.35))
    route = []
    for i in range(18):
        s = i / 17
        q = add(add(mul(q0, (1 - s) ** 2), mul(ctrl, 2 * s * (1 - s))), mul(qend, s * s)); pts[f'q{i}'] = R3(q); route.append(f'q{i}')
    pts['q-start'] = R3(q0)

    # =============================== prims ===============================
    prims, glass_prims, labels, screen = [], [], [], []
    VB = 'B086b'
    # ball (concept space) returns in B086e, dims in B087
    f082 = json.loads((SC / 'section-zero/b082a-082d.json').read_text())
    pr082 = {p['id']: p for p in f082['nodes']['in-film-b082a'][0]['children'][1]['prims']}
    ball = json.loads(json.dumps(pr082['ball'])); ball['id'] = 'b086b-ball'
    ball['tracks'] = {'opacity': [[T('B086e', 0.25), 0], [T('B086e', 1.45), 0.7, 'standard'], [T('B087', 0.2), 0.7], [T('B087', 1.0), 0.38, 'standard']],
                      'lift': 0, 'reduce': PV('ball_n', 700)}
    prims.append(ball)

    # English arrows
    prims.append({'id': 'b086b-boat-arrow', 'kind': 'arrow', 'from': 'o', 'to': 'E-boat', 'style': 'b086b-arrow-direction',
                  'tracks': {'draw': 1, 'scale': {'base': 1, 'add': [{'signal': 'pulse-boat-b087', 'out': 'scale', 'gain': 0.5}]}}})
    house_op = [[T(VB, -0.1), 1], [T('B087', 0.3), 1], [T('B087', 0.9), 0.4, 'standard']]
    prims.append({'id': 'b086b-house-arrow', 'kind': 'arrow', 'from': 'o', 'to': 'E-house', 'style': 'b086b-arrow-direction', 'tracks': {'draw': 1, 'opacity': house_op}})
    xin = (ob(VB, 'learn') + 0.95, ob(VB, 'learn') + 1.35)                    # three more pairs join, one event
    xE_op = [[T(VB, xin[0]), 0], [T(VB, xin[1]), 1, 'standard'], [T('B086e', 0.3), 1], [T('B086e', 0.9), 0, 'standard']]
    for i in range(len(extra_ab)):
        prims.append({'id': f'b086b-x{i}-arrow', 'kind': 'arrow', 'from': 'o', 'to': f'E-x{i}', 'style': 'b086b-arrow-thin', 'tracks': {'draw': 1, 'opacity': xE_op}})
    # Spanish arrows (gold) + extras; all go in B086e
    sp_out = [[T('B086e', 0.0), 1], [T('B086e', 0.7), 0, 'standard']]
    for nm in ('boat', 'house'):
        prims.append({'id': f'b086b-S{nm}-arrow', 'kind': 'arrow', 'from': 'os', 'to': f'S-{nm}', 'style': 'b086b-arrow-gold', 'tracks': {'draw': 1, 'opacity': sp_out}})
    xS_op = [[T(VB, xin[0]), 0], [T(VB, xin[1]), 1, 'standard'], [T('B086e', 0.0), 1], [T('B086e', 0.7), 0, 'standard']]
    for i in range(len(extra_ab)):
        prims.append({'id': f'b086b-Sx{i}-arrow', 'kind': 'arrow', 'from': 'os', 'to': f'S-x{i}', 'style': 'b086b-arrow-gold-thin', 'tracks': {'draw': 1, 'opacity': xS_op}})
    prims.append({'id': 'b086b-barco-dot', 'kind': 'points', 'names': ['barco'], 'mode': 'dots', 'dotPx': 7, 'fill': '#8a6414',
                  'ring': {'color': '#fbf4dc', 'width': 2}, 'widthMode': 'depth', 'kMin': .6, 'kMax': 1.6, 'tracks': {'opacity': sp_out}})
    # the translation step (from B086a) + its copy at house->casa: pulse on "steps", then go before the fan turns
    st_fade = (ob(VB, 'steps') + 0.55, ob(VB, 'steps') + 0.95)
    prims.append({'id': 'b086b-step', 'kind': 'arrow', 'from': 'E-boat', 'to': [round(x, 5) for x in add(boat, d)], 'style': 'b086b-step', 'pivot': 'center',
                  'tracks': {'opacity': [[T(VB, st_fade[0]), 1], [T(VB, st_fade[1]), 0, 'standard']],
                             'scale': {'base': 1, 'add': [{'signal': 'pulse-step-b086b', 'out': 'scale', 'gain': 1}]}}})
    prims.append({'id': 'b086b-step-copy', 'kind': 'arrow', 'from': 'E-house', 'to': R3(add(house, d)), 'style': 'b086b-step',
                  'tracks': {'opacity': [[T(VB, st_fade[0]), 1], [T(VB, st_fade[1]), 0, 'standard']]}})
    prims.append({'id': 'b086b-right', 'kind': 'rightAngle', 'at': 'E-boat', 'axes': [R3(dn), R3(mul(u, -1))], 'size': 0.07,
                  'style': 'b086b-right', 'tracks': {'opacity': [[T(VB, 0.1), 0.35], [T(VB, 0.5), 0, 'standard']]}})
    # sentence strips + their faint pair links (one group event each)
    mi, tr, se = ob(VB, 'millions'), ob(VB, 'translated'), ob(VB, 'sentences?')
    strip_op = [[T(VB, mi - 0.05), 0], [T(VB, mi + 0.4), 0.85, 'standard'], [T('B086c', ob('B086c', 'line')), 0.85], [T('B086c', ob('B086c', 'once') + 0.3), 0, 'standard']]
    link_op = [[T(VB, se + 0.05), 0], [T(VB, se + 0.45), 0.6, 'standard'], [T('B086c', ob('B086c', 'line')), 0.6], [T('B086c', ob('B086c', 'once') + 0.3), 0, 'standard']]
    for i in range(len(strips)):
        for side in 'ES':
            prims.append({'id': f'b086b-st{side}{i}', 'kind': 'line', 'from': f'st{side}{i}a', 'to': f'st{side}{i}b', 'style': 'b086b-strip', 'tracks': {'opacity': strip_op}})
        prims.append({'id': f'b086b-stL{i}', 'kind': 'line', 'from': f'stE{i}m', 'to': f'stS{i}m', 'style': 'b086b-strip-link', 'tracks': {'opacity': link_op}})
    # the typeset pair + its link (pulse on "pair")
    pa = ob('B086c', 'pair')
    prims.append({'id': 'b086b-pair-link', 'kind': 'line', 'from': 'sentE', 'to': 'sentS', 'style': 'b086b-pair-link', 'pivot': 'center',
                  'tracks': {'draw': [[T('B086c', ob('B086c', 'each') - 0.05), 0], [T('B086c', ob('B086c', 'each') + 0.5), 1, 'decelerate']],
                             'opacity': [[T('B086c', ob('B086c', 'once') + 0.1), 1], [T('B086c', ob('B086c', 'once') + 0.5), 0, 'standard']],
                             'scale': {'base': 1, 'add': [{'signal': 'pulse-pair-b086c', 'out': 'scale', 'gain': 1}]}}})
    # ghost fan
    ghost_op = [[T('B086c', g0 - VC['B086c'] - 0.05), 0], [T('B086c', g0 - VC['B086c'] + 0.2), 0.9, 'standard'],
                [T('B086c', ob('B086c', 'once') + 0.15), 0.9], [T('B086c', ob('B086c', 'once') + 0.55), 0, 'standard']]
    for nm in names:
        prims.append({'id': f'b086b-ghost-{nm}', 'kind': 'arrow', 'from': 'G-o', 'to': f'G-{nm}', 'style': 'b086b-ghost', 'tracks': {'opacity': ghost_op}})
    # five parallel steps after the fan lines up (one event, same start: "at once")
    s0 = ob('B086c', 'once') - 0.05
    dim_d = [[T('B086d', 0.1), 1], [T('B086d', 0.5), 0.35, 'standard']]
    for nm in names:
        main = nm == 'boat'
        op = [[T('B086c', s0), 1]] + ([] if main else dim_d) + [[T('B086e', 0.0), 1 if main else 0.35], [T('B086e', 0.6), 0, 'standard']]
        prims.append({'id': f'b086b-step2-{nm}', 'kind': 'arrow', 'from': f'E-{nm}', 'to': R3(add(E[nm], d)),
                      'style': 'b086b-step' if nm in ('boat', 'house') else 'b086b-step-thin',
                      'tracks': {'draw': [[T('B086c', s0), 0], [T('B086c', s0 + 0.45), 1, 'decelerate']], 'opacity': op}})
    prims.append({'id': 'b086b-rider', 'kind': 'points', 'names': ['rider'], 'mode': 'dots', 'dotPx': 9, 'fill': '#1f5458',
                  'ring': {'color': '#fbf4dc', 'width': 2.5}, 'widthMode': 'depth', 'kMin': .6, 'kMax': 1.6,
                  'tracks': {'opacity': [[T('B086d', c0 - 0.15), 0], [T('B086d', c0), 1, 'standard'], [T('B086d', c1 + 0.1), 1], [T('B086d', c1 + 0.45), 0, 'standard']]}})
    # B087: the boat road continues to boatness; dotted question route
    bn = ob('B087', 'boatness')
    prims.append({'id': 'b086b-road', 'kind': 'arrow', 'from': 'E-boat', 'to': 'boatness', 'style': 'b086b-road',
                  'tracks': {'draw': [[T('B087', ob('B087', 'points') + 0.05), 0], [T('B087', bn + 0.05), 1, ['bezier', 0.3, 0.0, 0.3, 1.0]]]}})
    ph = ob('B087', 'phrase')
    prims.append({'id': 'b086b-route', 'kind': 'polyline', 'points': route, 'style': 'b086b-route',
                  'tracks': {'draw': [[T('B087', ph - 0.05), 0], [T('B087', ob('B087', 'there') + 0.35), 1, 'decelerate']]}})

    # glass sheets + halos (own canvas behind)
    def halo(c, r=0.11, n=36):
        return [R3(add(c, add(mul(u, r * math.cos(2 * math.pi * i / n)), mul(v, r * 0.8 * math.sin(2 * math.pi * i / n))))) for i in range(n)]
    fills = {'sheetE': [R3(p) for p in shE], 'sheetS': [R3(p) for p in shS], 'haloB': halo(boat), 'haloS': halo(add(boat, d))}
    poly = {'format': 'muse-polylines/1', 'sets': {'glass': [[R3(p) for p in shE + [shE[0]]], [R3(p) for p in shS + [shS[0]]]]}, 'fills': {'glass': fills}}
    sheetE_op = [[T(VB, -0.1), 0.42], [T('B086e', 0.6), 0.42], [T('B086e', 1.5), 0, 'standard']]
    sheetS_op = [[T(VB, -0.1), 0.40], [T('B086e', 0.0), 0.40], [T('B086e', 0.8), 0, 'standard']]
    km, ln = ob('B086d', 'keep'), ob('B086d', 'language')
    haloB_op = [[T(VB, -0.1), 0.3], [T('B086d', km - 0.05), 0.3], [T('B086d', km + 0.35), 0.85, 'standard'], [T('B086e', 0.0), 0.85], [T('B086e', 0.7), 0, 'standard']]
    haloS_op = [[T(VB, -0.1), 0.3], [T(VB, 1.5), 0.3], [T(VB, 2.0), 0, 'standard'], [T('B086d', ln + 0.1), 0], [T('B086d', ln + 0.45), 0.85, 'standard'],
                [T('B086e', 0.0), 0.85], [T('B086e', 0.7), 0, 'standard']]
    ops = {'sheetE': sheetE_op, 'sheetS': sheetS_op, 'haloB': haloB_op, 'haloS': haloS_op}
    cols = {'sheetE': ('#e9efe9', 8), 'sheetS': ('#efe7d2', 8), 'haloB': ('#fbf4dc', 18), 'haloS': ('#fbf4dc', 18)}
    glass_prims.append({'id': 'b086b-glass', 'kind': 'polylineSet', 'asset': 'b086b-glass', 'set': 'glass',
                        'fills': {k: {'color': cols[k][0], 'glow': cols[k][1], 'tracks': {'opacity': ops[k]}} for k in fills}})
    for nm, op in (('E', sheetE_op), ('S', sheetS_op)):
        glass_prims.append({'id': f'b086b-edge{nm}', 'kind': 'polyline', 'points': [f'{nm.lower()}{i}' for i in (0, 1, 2, 3, 0)],
                            'style': 'b086b-glass-edge', 'tracks': {'opacity': op}})

    # =============================== chips / tags ===============================
    f082n = {n['id']: n for n in f082['nodes']['in-film-b082a'][0]['children'] if n.get('type') == 'image'}
    off_b = tuple(f082n['b082-lab-end-boat']['anchor']['offset']); off_h = tuple(PV('off_house', f082n['b082-lab-end-house']['anchor']['offset']))
    boat_scale = {'base': 1, 'add': [{'signal': 'pulse-boat-b087', 'out': 'scale', 'gain': 1}]}
    labels.append(('boat', 'E-boat', 'J0177-chip-boat', off_b, 66, [[T(VB, -0.1), 1]], boat_scale, True))
    labels.append(('house', 'E-house', 'J0177-chip-house', off_h, 66, house_op, None, True))
    labels.append(('barco', 'barco', 'J0177-chip-barco', tuple(PV('off_barco', (110, 50))), 66, sp_out, None, True))
    labels.append(('casa', 'casa', 'J0177-chip-casa', tuple(PV('off_casa', (100, -30))), 66, sp_out, None, True))
    sent_out = [[T('B086c', ob('B086c', 'languages')), 1], [T('B086c', ob('B086c', 'languages') + 0.4), 0.55, 'standard'],
                [T('B086c', ob('B086c', 'each') - 0.1), 0.55], [T('B086c', ob('B086c', 'each') + 0.25), 1, 'standard'],
                [T('B086c', ob('B086c', 'once') + 0.1), 1], [T('B086c', ob('B086c', 'once') + 0.5), 0, 'standard']]
    labels.append(('sent-en', 'sentE', 'J0177-chip-sent-en', tuple(PV('off_sentE', (0, 34))), 54, [[T(VB, tr - 0.45), 0], [T(VB, tr - 0.15), 1, 'standard']] + sent_out, None, False))
    labels.append(('sent-es', 'sentS', 'J0177-chip-sent-es', tuple(PV('off_sentS', (0, 34))), 54, [[T(VB, se - 0.05), 0], [T(VB, se + 0.25), 1, 'standard']] + sent_out, None, False))
    tk = ob('B086e', 'tokens')
    tok_op = [[T('B086e', tk - 0.1), 0], [T('B086e', tk + 0.25), 1, 'standard'], [T('B087', 0.0), 1], [T('B087', 0.5), 0, 'standard']]
    for k in tok_dirs: labels.append((f'tok-{k}', f'tok-{k}', f'J0177-chip-{k}', (0, 0), 56, tok_op, None, False))
    labels.append(('boatness', 'boatness', 'J0177-chip-boatness', tuple(PV('off_bness', (0, -44))), 66, [[T('B087', bn - 0.1), 0], [T('B087', bn + 0.2), 1, 'standard']], None, False))
    # English/Spanish ink tags are already gone at B086a's end (P079 fades them at B086a start); the translation tag
    # is visible there at P079's 'tr-tag' point, offset (0, 50): it continues, then goes with the step.
    tags = [('translation-b086a', 'tr-tag', 'J0177-tag-translation', tuple(PV('off_tr', (0, -175))), 64, [[T(VB, -0.1), 1], [T(VB, st_fade[0]), 1], [T(VB, st_fade[1]), 0, 'standard']]),
            ('concept', 'tagC', 'J0177-tag-concept-space', (0, 0), 70, [[T('B086e', ob('B086e', 'concept') - 0.05), 0], [T('B086e', ob('B086e', 'concept') + 0.3), 1, 'standard'],
                                                                       [T('B086e', ob('B086e', 'token') - 0.30), 1], [T('B086e', ob('B086e', 'token') - 0.05), 0, 'standard']]),  # sequential swap (J0185: crossfade showed ghost letters)
            ('token', 'tagC', 'J0177-tag-token-space', (0, 0), 70, [[T('B086e', ob('B086e', 'token') - 0.05), 0], [T('B086e', ob('B086e', 'token') + 0.25), 1, 'standard'],
                                                                   [T('B087', 0.6), 1], [T('B087', 1.1), 0, 'standard']]),
            ('question', 'q-start', 'J0177-tag-question', tuple(PV('off_q', (-26, -30))), 70, [[T('B087', ob('B087', 'there') - 0.1), 0], [T('B087', ob('B087', 'there') + 0.25), 1, 'standard']])]
    tc, ca, tl = ob('B086d', 'text'), ob('B086d', 'calculator'), ob('B086d', 'translation')
    calc_out = [[T('B086e', -0.1), 1], [T('B086e', 0.4), 0, 'standard']]
    screen.append(('text-calculator', 'J0177-tag-text-calculator', (640, PV('y_calc', 70)), 72, [[T('B086d', tc - 0.05), 0], [T('B086d', tc + 0.3), 1, 'standard']] + calc_out, None))
    screen.append(('calc-row', 'J0177-tag-calc-row', (640, PV('y_row', 138)), 64, [[T('B086d', ca - 0.05), 0], [T('B086d', ca + 0.3), 1, 'standard']] + calc_out, None))
    screen.append(('translation', 'J0177-tag-translation', (640, PV('y_tr', 200)), 62, [[T('B086d', tl - 0.1), 0], [T('B086d', tl + 0.2), 1, 'standard']] + calc_out, None))

    # =============================== camera ===============================
    t_start = beat_start
    e0, tg0 = cam79(t_start)
    i79 = max(k for k in range(len(k79) - 1) if k79[k][0] <= t_start)
    # velocity at t_start from P079's Hermite (finite difference)
    ea, ta_ = cam79(t_start - 0.02); vel_e = mul(sub(e0, ea), 1 / 0.02); vel_t = mul(sub(tg0, ta_), 1 / 0.02)
    def look(center, from_dir, dist): return add(center, mul(norm(from_dir), dist)), center
    Sb, Sh = add(boat, d), add(house, d)
    cAll = mul(add(add(add(boat, Sb), add(house, Sh)), add(O, Os)), 1 / 6)
    view_wide = PV('vw', [-0.95, 0.15, 0.55])     # coefficients on (dn, u, z): from the English side, a little above
    def vdir(c): return add(add(mul(dn, c[0]), mul(u, c[1])), [0, 0, c[2]])
    e1, t1 = look(cAll, vdir(PV('v1', [-0.9, 0.55, 0.45])), PV('dist1', 2.7))
    e2, t2 = look(cAll, vdir(PV('v2', [-0.95, 0.35, 0.55])), PV('dist2', 2.75))
    e3, t3 = look(cAll, vdir(PV('v3', [-0.85, 0.15, 0.6])), PV('dist3', 2.8))
    mb = mul(add(boat, Sb), 0.5)
    e4, t4 = look(add(mb, PV('d4c', [0, 0, 0.12])), vdir(PV('v4', [-0.85, 0.35, 0.5])), PV('dist4', 2.25))
    e5, t5 = look(add(mb, PV('d5c', [0, 0, 0.14])), vdir(PV('v5', [-0.9, 0.45, 0.5])), PV('dist5', 2.2))
    cB = mul(add(boat, house), 0.35)
    e6, t6 = look(cB, vdir(PV('v6', [-1.0, 0.25, 0.4])), PV('dist6', 3.5))
    e7, t7 = look(cB, vdir(PV('v7', [-1.0, 0.1, 0.45])), PV('dist7', 3.4))
    cN = lerp(boat, bness, 0.35)
    e8, t8 = look(cN, vdir(PV('v8', [-1.0, 0.15, 0.35])), PV('dist8', 2.3))
    e9, t9 = look(cN, vdir(PV('v9', [-1.0, 0.05, 0.38])), PV('dist9', 2.25))
    end = beat_end
    keys = [(t_start, e0, tg0), (VC['B086b'] + 2.8, e1, t1), (VC['B086c'] + 1.6, e2, t2), (VC['B086c'] + 4.8, e3, t3),
            (VC['B086d'] + 2.0, e4, t4), (VC['B086d'] + 4.6, e5, t5), (VC['B086e'] + 2.6, e6, t6), (VC['B086e'] + 5.0, e7, t7),
            (VC['B087'] + 2.2, e8, t8), (end, e9, t9)]
    def tanf(i):
        if i == 0: return [vel_e, vel_t]
        if i == len(keys) - 1: return [mul(sub(keys[i][c], keys[i - 1][c]), 0.35 / (keys[i][0] - keys[i - 1][0])) for c in (1, 2)]
        return [mul(sub(keys[i + 1][c], keys[i - 1][c]), 1 / (keys[i + 1][0] - keys[i - 1][0])) for c in (1, 2)]
    tgs = [tanf(i) for i in range(len(keys))]
    n = int((end - t_start) * 8) + 1
    eye_k, tgt_k, samples = [], [], []
    for s in range(n + 1):
        tt = t_start + (end - t_start) * s / n
        e, tg = hermite(keys, tgs, tt)
        if math.sqrt(dot(e, e)) < 1.5: e = mul(norm(e), 1.5)
        samples.append((tt, e, tg))
        eye_k.append([TV('B086b', round(tt - VC['B086b'], 4)), R3(e), 'linear']); tgt_k.append([TV('B086b', round(tt - VC['B086b'], 4)), R3(tg), 'linear'])
    camera = {'mode': 'lookat', 'fovY': 40, 'tracks': {'eye': eye_k, 'target': tgt_k}}

    # signals: peak ~20 ms before the waveform onset (attack 0.12 => at = onset - 0.14), scene time
    sig, cues = {}, {}
    def pulse(name, b, word, mention, onset=None):
        on = ob(b, word) if onset is None else onset
        cues[f'say-{name}'] = [f'v-{b}', round(on, 3)]
        sig[f'pulse-{name}'] = {'type': 'pulse', 'at': [f'v-{b}', round(on - 0.14, 3)], 'amount': 0.1, 'attack': 0.12, 'release': 0.25, 'mention': mention}
    st_on = [w for w in WD['B086b'] if w[0].startswith('steps')][0][1]
    pulse('step-b086b', 'B086b', 'steps', 'B086b "steps" (the teal step arrow)', onset=round(st_on, 3))
    pulse('pair-b086c', 'B086c', 'pair', 'B086c "pair" (the link between the typeset sentence pair)')
    pulse('boat-b087', 'B087', 'boat', 'B087 "boat" (chip + arrow)')
    return dict(VC=VC, prims=prims, glass=glass_prims, labels=labels, tags=tags, screen=screen, pts=pts, poly=poly, camera=camera,
                sig=sig, cues=cues, samples=samples, beat_start=beat_start, beat_end=beat_end, names=names)

def styles():
    brown = {'strokes': [{'color': '#5f3e16', 'width': 6, 'cap': 'butt'}, {'color': '#a67e4c', 'width': 1.6, 'dy': -0.9}],
             'head': {'shape': 'triangle', 'length': 16, 'width': 13, 'fill': '#7a542c', 'stroke': {'color': '#5f3e16', 'width': 1}}}
    gold = {'strokes': [{'color': '#7a5410', 'width': 6, 'cap': 'butt'}, {'color': '#d8b25a', 'width': 1.6, 'dy': -0.9}],
            'head': {'shape': 'triangle', 'length': 16, 'width': 13, 'fill': '#946a1c', 'stroke': {'color': '#7a5410', 'width': 1}}}
    return {
        'b086b-arrow-direction': brown,
        'b086b-arrow-thin': {'strokes': [{'color': '#604e2d', 'width': 3.2, 'cap': 'butt'}], 'head': {'shape': 'triangle', 'length': 12, 'width': 9, 'fill': '#584424', 'stroke': {'color': '#584424', 'width': 1}}},
        'b086b-arrow-gold': gold,
        'b086b-arrow-gold-thin': {'strokes': [{'color': '#7a5410', 'width': 3.2, 'cap': 'butt'}], 'head': {'shape': 'triangle', 'length': 12, 'width': 9, 'fill': '#946a1c', 'stroke': {'color': '#7a5410', 'width': 1}}},
        'b086b-step': {'strokes': [{'color': '#e9e2cc', 'width': 10, 'cap': 'round', 'opacity': .5, 'blur': 3}, {'color': '#1f5458', 'width': 5, 'cap': 'butt'}],
                       'head': {'shape': 'triangle', 'length': 18, 'width': 15, 'fill': '#1f5458', 'stroke': {'color': '#1f5458', 'width': 1}}},
        'b086b-step-thin': {'strokes': [{'color': '#2b6266', 'width': 3, 'cap': 'butt'}], 'head': {'shape': 'triangle', 'length': 12, 'width': 9, 'fill': '#2b6266', 'stroke': {'color': '#2b6266', 'width': 1}}},
        'b086b-ghost': {'strokes': [{'color': '#3f2a10', 'width': 2.2, 'dash': '7 5', 'opacity': .85}], 'head': {'shape': 'open', 'length': 12, 'width': 10, 'stroke': {'color': '#3f2a10', 'width': 2}}},
        'b086b-strip': {'strokes': [{'color': '#6b5a40', 'width': 3.4, 'cap': 'round', 'opacity': .9}]},
        'b086b-strip-link': {'strokes': [{'color': '#6b6a5c', 'width': 1.3, 'dash': '3 4', 'opacity': .9}]},
        'b086b-pair-link': {'strokes': [{'color': '#e9e2cc', 'width': 7, 'cap': 'round', 'opacity': .5, 'blur': 2}, {'color': '#1f5458', 'width': 2.6, 'dash': '8 5'}]},
        'b086b-road': {'strokes': [{'color': '#5f3e16', 'width': 4.5, 'cap': 'butt', 'dash': '12 7'}],
                       'head': {'shape': 'triangle', 'length': 16, 'width': 13, 'fill': '#7a542c', 'stroke': {'color': '#5f3e16', 'width': 1}}},
        'b086b-route': {'strokes': [{'color': '#4a4a40', 'width': 3, 'cap': 'round', 'dash': '2 8'}]},
        'b086b-glass-edge': {'strokes': [{'color': '#f6f2e6', 'width': 2.4, 'cap': 'round', 'opacity': .9}, {'color': '#6b6a5c', 'width': 1.1, 'dy': 1.4, 'opacity': .8}]},
        'b086b-right': {'strokes': [{'color': '#1f5458', 'width': 2}]},
        'b086b-leader': {'strokes': [{'color': '#585442', 'width': 1.5, 'dash': '6 4'}]},
    }

def main():
    frag = json.loads(FRAG.read_text())
    audio_before = json.dumps(frag['audio_runs'], sort_keys=True)
    B = build(frag)
    VC = B['VC']
    from PIL import Image
    ADIR.mkdir(parents=True, exist_ok=True)
    (ADIR / 'J0177-b086b-glass.json').write_text(json.dumps(B['poly']))
    assets = {k: v for k, v in frag.get('assets', {}).items() if k.startswith('ravi-')}
    assets['b086b-glass'] = {'src': f'{ADIR_REL}/J0177-b086b-glass.json', 'why': 'glass language sheets + idea halos (muse-polylines/1, J0177; same sheets as B083-B086a)'}
    def add_img(key):
        shutil.copyfile(ASRC / f'{key}.webp', ADIR / f'{key}.webp')
        assets[key] = {'src': f'{ADIR_REL}/{key}.webp', 'why': 'word chip / ink tag for B086b-B087 (J0177 assets.py: B031 chip plate, ink tags no plate)'}
        return Image.open(ADIR / f'{key}.webp').size
    lab_nodes, lprims = [], []
    for lid, pt, asset, (ox, oy), h, op, scale, leader in B['labels']:
        w0, h0 = add_img(asset); w = round(w0 * h / h0, 1); nid = f'b086b-lab-{lid}'
        tr = {'opacity': op}
        if scale: tr['scale'] = scale
        lab_nodes.append({'id': nid, 'type': 'image', 'asset': asset, 'box': [0, 0, w, h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': [ox, oy]}, 'tracks': tr,
                          'why': 'word chip anchored to its point (leader to arrow tips)'})
        if leader:
            fx = 0.5 - 0.5 * math.copysign(1, ox) * (abs(ox) > abs(oy)); fy = 0.5 - 0.5 * math.copysign(1, oy) * (abs(oy) >= abs(ox))
            lprims.append({'id': f'{nid}-ld', 'kind': 'leader', 'from': pt, 'to': {'node': nid, 'attach': [fx, fy]}, 'style': 'b086b-leader', 'tracks': {'opacity': op}})
    for lid, pt, asset, off, h, op in B['tags']:
        w0, h0 = add_img(asset)
        lab_nodes.append({'id': f'b086b-tag-{lid}', 'type': 'image', 'asset': asset, 'box': [0, 0, round(w0 * h / h0, 1), h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': list(off)}, 'tracks': {'opacity': op},
                          'why': 'ink caption (no plate) anchored in the space'})
    for lid, asset, (cx, cy), h, op, scale in B['screen']:
        w0, h0 = add_img(asset); w = round(w0 * h / h0, 1)
        tr = {'opacity': op}
        if scale: tr['scale'] = scale
        lab_nodes.append({'id': f'b086b-cap-{lid}', 'type': 'image', 'asset': asset, 'box': [round(cx - w / 2, 1), round(cy - h / 2, 1), w, h], 'origin': [0.5, 0.5],
                          'tracks': tr, 'why': 'the text calculator, named: screen-fixed ink caption above the space (no plate)'})
    film = {'id': 'b086b-film', 'type': 'group', 'time': ['b086b-in', 'b086b-out'],
            'why': 'B086b-B087 (PLN-P062 P080): learned from translated text, fans line up, text calculator named, token space, boat -> boatness; rough pass',
            'children': [{'id': 'b086b-bg', 'type': 'path', 'box': [0, 0, W, H], 'path': {'d': f'M0 0H{W}V{H}H0Z', 'fill': {'color': '#bcaf9b'}, 'strokes': []},
                          'why': 'same beige stage as B082-B086a: first frame continues B086a\'s last frame (same geometry, camera pose and velocity)'},
                         {'id': 'b086b-glass-layer', 'type': 'space3d', 'space': SPACE, 'box': [0, 0, W, H], 'prims': B['glass'],
                          'why': 'glass sheets + halos on their own canvas behind the arrows'},
                         {'id': 'b086b-world', 'type': 'space3d', 'space': SPACE, 'box': [0, 0, W, H], 'prims': B['prims'] + lprims,
                          'why': 'ball, arrows, strips, ghosts, steps, road, route, leaders'}] + lab_nodes}
    LAG = FILM_LAG
    cues = {'b086b-in': ['v-B086b', round(B['beat_start'] - VC['B086b'] - LAG, 4)], 'b086b-out': ['v-B087', round(B['beat_end'] - VC['B087'] - LAG, 4)]}
    for b in BEATS: cues[f'v-{b}'] = VC[b]; cues[f'f-{b}'] = [f'v-{b}', -LAG]
    cues.update(B['cues'])
    frag['nodes'] = {'in-film-b086b': [film]}
    frag['spaces'] = {SPACE: {'camera': B['camera'], 'points': B['pts']}}
    frag['styles'] = styles(); frag['assets'] = assets; frag['cues'] = cues; frag['signals'] = B['sig']
    vis = {'B086b': 'Continues B086a; step pulses on "steps" and goes; three more arrow pairs join; the Spanish fan turns ~28 deg in its sheet (not yet learned); sentence strips + one typeset pair (the boat is small / el barco es pequeno) on "millions of translated sentences".',
           'B086c': 'Dashed ghost of the English fan slides onto the Spanish sheet (same shape, only turned); pair link draws and pulses on "pair"; the Spanish fan turns back as one move on "line up many at once"; five parallel steps draw.',
           'B086d': 'Boat halo on "keep the meaning", a dot rides the step to barco on "change the language"; "text calculator" + "boat + -> Spanish = barco" ink at the top; "translation" under it.',
           'B086e': 'Spanish sheet, steps and captions go; camera pulls back; the ball returns (concept space caption); three token chips on "tokens"; caption becomes "token space".',
           'B087': 'Camera to the boat arrow, pulse on "boat"; its road continues dashed to a "boatness" chip; a dotted route with "?" heads toward boatness and stops short (B088 builds the phrase).'}
    ost = {'B086b': ['boat', 'house', 'barco', 'casa', 'English', 'Spanish', 'the boat is small', 'el barco es pequeño'],
           'B086c': ['the boat is small', 'el barco es pequeño', 'boat', 'barco'], 'B086d': ['text calculator', 'boat + → Spanish = barco', 'translation'],
           'B086e': ['concept space', 'water', 'sail', 'ness', 'token space', 'boat', 'house'], 'B087': ['boat', 'boatness', '?']}
    for bt in frag['beats']:
        b = bt['id']
        bt['written']['on_screen_text'] = ost[b]; bt['written']['on_screen_text_note'] = 'chips / ink tags (images) anchored to space points or screen-fixed (J0177)'
        bt['visual']['notes'] = vis[b] + ' Rough pass (P080/J0177).'
        bt['visual']['layers'] = [{'layer': 'b086b-film', 'why': vis[b]}]
    frag['stretch']['build'] = 'J0177 (P080) rough pass: gen plans/jobs/J0177-p080/gen_b086b.py (+assets.py, words.json, onsets.json); start state from P079 build_out.json'
    assert json.dumps(frag['audio_runs'], sort_keys=True) == audio_before
    FRAG.write_text(json.dumps(frag, indent=1, ensure_ascii=False) + '\n')
    root = json.loads(ROOT.read_text())
    ch = root['root']['children']; inc = {'$include': 'section-zero/b086b-087.json#/nodes/in-film-b086b'}
    if inc not in ch:
        idx = None
        for key in ('section-zero/b083-086a.json#/nodes/in-film-b083', 'section-zero/b082a-082d.json#/nodes/in-film-b082a'):
            idx = next((i for i, c in enumerate(ch) if c == {'$include': key}), None)
            if idx is not None: break
        ch.insert((idx if idx is not None else len(ch) - 1) + 1, inc)
    for key in ('spaces', 'styles'):
        lst = root.setdefault(key, {}).setdefault('$include', []); ref = f'section-zero/b086b-087.json#/{key}'
        if ref not in lst: lst.append(ref)
    ROOT.write_text(json.dumps(root, indent=1, ensure_ascii=False) + '\n')
    json.dump({'VC': VC, 'samples': [[s[0], R3(s[1]), R3(s[2])] for s in B['samples']]}, open(HERE / 'build_out.json', 'w'))
    print('ok', len(B['prims']), 'prims', len(lab_nodes), 'labels', 'cam keys', len(B['camera']['tracks']['eye']))

if __name__ == '__main__':
    main()
