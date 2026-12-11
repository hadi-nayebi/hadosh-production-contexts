#!/usr/bin/env python3
"""J0189 / P081: build B088-B092b (rough pass) into the stretch fragment b088-092b.json.
Generator = data only (JSON + one polylines asset + chip/tag images from assets.py). Player generic.

Continues J0177's B087 end state (same space coordinates, read from J0177's fragment at run time): dimmed ball, boat arrow
+ chip, house arrow + chip (dim), dashed road boat -> boatness + chip, dotted "?" route stopping short of boatness.
  B088  "A vessel made to travel on water." the phrase is written word by word at the top as it is read (ink, no plate).
        "Each word brings its own direction": four word arrows (vessel, made, travel, water) draw from the origin as ONE
        event, chips at their tips.
  B089  "Together": the four arrows slide head-to-tail into one chain (one eased move). "point back toward the same idea":
        the phrase arrow (teal) draws from the origin to the chain's end, landing close to boatness; the "?" route goes.
  B092  "definition": chain + top phrase give way to one chip at the phrase arrow's tip. Pulse on "boat" (boat chip),
        "Boatness" (boatness chip). "the two arrows land close": camera eases in, a small teal bracket joins the tips.
  B092a "Dictionaries go in circles": a loop of three chips (vessel -> ship -> craft -> vessel) draws as one event beside
        the pair; a dot runs round it on "explained with other words". "each explanation should point where its word
        points": the loop goes, the house arrow returns and its definition arrow (teal dashed) lands beside it.
  B092b "Different words, same meaning": house pair dims; "about twelve thousand directions": a panel of two coordinate
        rows (boatness / definition, first 64 of ~12,000, nearly equal); "point nearly the same way": the camera turns
        until the two arrows nearly overlap.
Keys: space camera/points on voice cues v-<beat> (film clock), node tracks on f-<beat> = v - 2.1333 (node clock), offsets
measured on the placed Ravi takes (words.json + waveform onsets.json). A time_insert or clone swap moves only the v- cues.
Re-run after J0177 (b086b-087) changes its end state (it reads that fragment).
"""
import json, math, pathlib, shutil, os

HERE = pathlib.Path(__file__).resolve().parent
POL = pathlib.Path.home() / 'workspace/section-zero/polish'
WT = pathlib.Path(os.environ.get('WT', str(POL / 'pipeline/jobs/J0189-p081/wt')))
SC = WT / 'system/scenes'
FRAG = SC / 'section-zero/b088-092b.json'
ROOT = SC / 'section-zero-b001-035.final.json'
J0177 = pathlib.Path(os.environ.get('J0177FRAG', str(POL / 'pipeline/jobs/J0177-p080/wt/system/scenes/section-zero/b086b-087.json')))
B082 = SC / 'section-zero/b082a-082d.json'
ADIR_REL = 'assets/opening/muse/b088-092b'
ADIR = SC / ADIR_REL
ASRC = HERE / 'src'
W, H = 1280, 720
SPACE = 's088'
LAG = 2.133333
PAR = json.loads((HERE / 'params.json').read_text()) if (HERE / 'params.json').exists() else {}
def PV(k, d): return PAR.get(k, d)
BEATS = ['B088', 'B089', 'B092', 'B092a', 'B092b']
ON = json.loads((HERE / 'onsets.json').read_text())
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
def rotz(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return [v[0]*c - v[1]*s, v[0]*s + v[1]*c, v[2]]

def hermite(keys, tangents, tt):
    i = max(k for k in range(len(keys) - 1) if keys[k][0] <= tt + 1e-9) if tt < keys[-1][0] else len(keys) - 2
    ta, tb = keys[i][0], keys[i + 1][0]; h = tb - ta; uu = (tt - ta) / h
    h00, h10, h01, h11 = 2*uu**3 - 3*uu**2 + 1, uu**3 - 2*uu**2 + uu, -2*uu**3 + 3*uu**2, uu**3 - uu**2
    out = []
    for comp in (1, 2):
        p0, p1 = keys[i][comp], keys[i + 1][comp]; m0, m1 = tangents[i][comp - 1], tangents[i + 1][comp - 1]
        out.append([h00 * p0[k] + h10 * h * m0[k] + h01 * p1[k] + h11 * h * m1[k] for k in range(3)])
    return out

def j0177_state():
    f = json.loads(J0177.read_text())
    sp = f['spaces']['s086b']; cues = f['cues']
    def tv(c): return cues[c[0]] + c[1]
    ek, tk = sp['camera']['tracks']['eye'], sp['camera']['tracks']['target']
    e1, e0 = ek[-1], ek[-2]; t1, t0 = tk[-1], tk[-2]
    dt = tv(e1[0]) - tv(e0[0])
    P = sp['points']
    def last(v): return v[-1][1] if isinstance(v[0], list) and isinstance(v[0][0], list) else v
    pts = {k: last(v) for k, v in P.items()}
    return dict(end_t=tv(e1[0]), eye=e1[1], tgt=t1[1], veye=mul(sub(e1[1], e0[1]), 1 / dt), vtgt=mul(sub(t1[1], t0[1]), 1 / dt),
                pts=pts, frag=f)

def build(frag):
    VC = {}
    for r in frag['audio_runs']['voice-b088-092b']:
        VC[{'voice-b088': 'B088', 'voice-b089': 'B089', 'voice-b092': 'B092', 'voice-b092a': 'B092a', 'voice-b092b': 'B092b'}[r['id']]] = r['time'][0]
    bstart, bend = frag['beats'][0]['start'], frag['beats'][-1]['end']
    S = j0177_state()
    assert abs(S['end_t'] - bstart) < 0.05, ('J0177 camera end != B088 start', S['end_t'], bstart)
    P0 = S['pts']
    O = [0, 0, 0]; boat, house, bness = P0['boat'], P0['house'], P0['boatness']
    route = [f'q{i}' for i in range(18)]
    # screen basis of the start camera (word arrows spread across the picture plane, not along the view)
    view = norm(sub(S['tgt'], S['eye'])); r = norm(cross(view, [0, 0, 1])); up = cross(r, view)
    pts = {'o': O, 'boat': R3(boat), 'house': R3(house), 'boatness': R3(bness), 'q-start': R3(P0['q-start'])}
    for q in route: pts[q] = R3(P0[q])
    # ---------- word vectors: sum = definition tip D, close to boatness (not on it) ----------
    dl = PV('delta', [0.06, -0.13]); D = add(bness, add(mul(r, dl[0]), mul(up, dl[1])))
    spread = PV('spread', {'vessel': [-0.42, 0.34], 'made': [0.46, 0.40], 'travel': [0.36, -0.42], 'water': [-0.40, -0.32]})
    words = list(spread)
    sa = sum(v[0] for v in spread.values()) / 4; sb = sum(v[1] for v in spread.values()) / 4
    Wv = {w: add(mul(D, 0.25), add(mul(r, a - sa), mul(up, b - sb))) for w, (a, b) in spread.items()}
    # chain: tails slide to the running sum (one eased move on "Together")
    c0, c1 = ob('B089', 'together') + 0.05, ob('B089', 'together') + 1.05
    cum = O
    for w in words:
        pts[f'w-{w}-t'] = [[TV('B089', c0), R3(O)], [TV('B089', c1), R3(cum), 'standard']]
        pts[f'w-{w}'] = [[TV('B089', c0), R3(Wv[w])], [TV('B089', c1), R3(add(cum, Wv[w])), 'standard']]
        cum = add(cum, Wv[w])
    pts['D'] = R3(D)
    # bracket between the two tips (bulges away from the origin a little)
    mid = mul(add(D, bness), 0.5); bulge = mul(norm(mid), PV('bulge', 0.09))
    br = []
    for i in range(11):
        s = i / 10; q = add(lerp(D, bness, s), mul(bulge, 4 * s * (1 - s)))
        pts[f'br{i}'] = R3(q); br.append(f'br{i}')
    # ---------- dictionary loop beside the pair ----------
    lc = PV('loop', [0.95, 0.55]); LR = PV('loop_r', 0.42)
    Cl = add(mid, add(mul(r, lc[0]), mul(up, lc[1])))
    def onring(deg): return add(Cl, add(mul(r, LR * math.cos(math.radians(deg))), mul(up, LR * math.sin(math.radians(deg)))))
    ring_words = [('vessel', 90), ('ship', 210), ('craft', 330)]
    for w, a in ring_words: pts[f'ring-{w}'] = R3(onring(a))
    arcs = []
    for k, (w, a) in enumerate(ring_words):          # arc from word k to word k+1 (clockwise on screen), gaps at the chips
        a0, a1 = a + 28, a + 120 - 28
        names = []
        for i in range(9):
            nm = f'arc{k}-{i}'; pts[nm] = R3(onring(a0 + (a1 - a0) * i / 8)); names.append(nm)
        arcs.append(names)
    # dot running once round the loop on "explained with other words"
    r0, r1 = ob('B092a', 'explained') - 0.1, ob('B092a', 'words') + 0.35
    pts['loop-dot'] = [[TV('B092a', r0 + (r1 - r0) * i / 24), R3(onring(90 + 360 * i / 24)), 'linear'] for i in range(25)]
    # ---------- house definition ----------
    hd = PV('hdelta', [-0.10, 0.10]); Hd = add(house, add(mul(r, hd[0]), mul(up, hd[1]))); pts['Hd'] = R3(Hd)

    prims, labels, screen = [], [], []
    VB = 'B088'
    # ball (from B082a, as in J0177), stays dim
    f082 = json.loads(B082.read_text())
    pr082 = {p['id']: p for p in f082['nodes']['in-film-b082a'][0]['children'][1]['prims']}
    ball = json.loads(json.dumps(pr082['ball'])); ball['id'] = 'b088-ball'
    ball['tracks'] = {'opacity': [[T(VB, -0.2), 0.38], [T('B092a', 0.0), 0.38], [T('B092a', 0.8), 0.24, 'standard']], 'lift': 0, 'reduce': PV('ball_n', 700)}
    prims.append(ball)
    # continuing items
    prims.append({'id': 'b088-boat-arrow', 'kind': 'arrow', 'from': 'o', 'to': 'boat', 'style': 'b088-arrow-direction', 'tracks': {'draw': 1}})
    prims.append({'id': 'b088-road', 'kind': 'arrow', 'from': 'boat', 'to': 'boatness', 'style': 'b088-road', 'tracks': {'draw': 1}})
    pb = ob('B089', 'point')
    route_op = [[T('B089', pb - 0.05), 1], [T('B089', pb + 0.45), 0, 'standard']]
    prims.append({'id': 'b088-route', 'kind': 'polyline', 'points': route, 'style': 'b088-route', 'tracks': {'draw': 1, 'opacity': route_op}})
    # house: dim (as B087 ends), gone while the loop shows, back for the house definition, dim again in B092b
    hx = ob('B092a', 'each')
    house_op = [[T(VB, -0.2), 0.4], [T('B092', ob('B092', 'related') - 0.3), 0.4], [T('B092', ob('B092', 'related') + 0.3), 0.15, 'standard'],
                [T('B092a', hx - 0.1), 0.15], [T('B092a', hx + 0.4), 1, 'standard'], [T('B092b', 0.1), 1], [T('B092b', 0.6), 0.3, 'standard']]
    prims.append({'id': 'b088-house-arrow', 'kind': 'arrow', 'from': 'o', 'to': 'house', 'style': 'b088-arrow-direction', 'tracks': {'draw': 1, 'opacity': house_op}})
    # word arrows: draw as one event on "Each word", chain on "Together", go on "definition"
    ew = ob('B088', 'each')
    dfn = ob('B092', 'definition')
    w_op = [[T('B092', dfn - 0.25), 1], [T('B092', dfn + 0.35), 0, 'standard']]
    w_dim = [[T('B089', ob('B089', 'idea') - 0.05), 1], [T('B089', ob('B089', 'idea') + 0.4), 0.55, 'standard'],
             [T('B092', dfn - 0.25), 0.55], [T('B092', dfn + 0.35), 0, 'standard']]
    for w in words:
        prims.append({'id': f'b088-w-{w}', 'kind': 'arrow', 'from': f'w-{w}-t', 'to': f'w-{w}', 'style': 'b088-arrow-word',
                      'tracks': {'draw': [[T(VB, ew - 0.05), 0], [T(VB, ew + 0.6), 1, 'decelerate']], 'opacity': w_dim}})
    # phrase / definition arrow (teal)
    prims.append({'id': 'b088-def-arrow', 'kind': 'arrow', 'from': 'o', 'to': 'D', 'style': 'b088-arrow-def',
                  'tracks': {'draw': [[T('B089', pb - 0.05), 0], [T('B089', ob('B089', 'same')), 1, 'decelerate']]}})
    ld = ob('B092', 'land')
    prims.append({'id': 'b088-bracket', 'kind': 'polyline', 'points': br, 'style': 'b088-bracket',
                  'tracks': {'draw': [[T('B092', ld - 0.05), 0], [T('B092', ld + 0.45), 1, 'decelerate']],
                             'opacity': [[T('B092a', 0.0), 1], [T('B092a', 0.5), 0.5, 'standard'], [T('B092b', ob('B092b', 'nearly') - 0.2), 0.5], [T('B092b', ob('B092b', 'nearly') + 0.3), 0, 'standard']]}})
    # loop
    dc = ob('B092a', 'dictionaries')
    loop_op = [[T('B092a', hx - 0.2), 1], [T('B092a', hx + 0.35), 0, 'standard']]
    for k, names in enumerate(arcs):
        prims.append({'id': f'b088-arc{k}', 'kind': 'polyline', 'points': names, 'style': 'b088-loop',
                      'tracks': {'draw': [[T('B092a', dc), 0], [T('B092a', ob('B092a', 'circles') + 0.3), 1, 'standard']], 'opacity': loop_op}})
        a, b2 = names[-2], names[-1]
        prims.append({'id': f'b088-arc{k}-head', 'kind': 'arrow', 'from': a, 'to': b2, 'style': 'b088-loop-head',
                      'tracks': {'opacity': [[T('B092a', ob('B092a', 'circles') + 0.15), 0], [T('B092a', ob('B092a', 'circles') + 0.35), 1, 'standard']] + loop_op[:1] + loop_op[1:]}})
    prims.append({'id': 'b088-loop-dot', 'kind': 'points', 'names': ['loop-dot'], 'mode': 'dots', 'dotPx': 9, 'fill': '#1f5458',
                  'ring': {'color': '#fbf4dc', 'width': 2.5}, 'widthMode': 'depth', 'kMin': .6, 'kMax': 1.6,
                  'tracks': {'opacity': [[T('B092a', r0 - 0.15), 0], [T('B092a', r0), 1, 'standard'], [T('B092a', r1), 1], [T('B092a', r1 + 0.3), 0, 'standard']]}})
    # house definition arrow
    pw = ob('B092a', 'point')
    hdef_op = [[T('B092b', 0.1), 1], [T('B092b', 0.6), 0.3, 'standard']]
    prims.append({'id': 'b088-hdef-arrow', 'kind': 'arrow', 'from': 'o', 'to': 'Hd', 'style': 'b088-arrow-def-thin',
                  'tracks': {'draw': [[T('B092a', pw - 0.05), 0], [T('B092a', ob('B092a', 'points') + 0.1), 1, 'decelerate']], 'opacity': hdef_op}})

    # ---------- chips (anchored, with leaders) ----------
    labels.append(('boat', 'boat', 'J0189-chip-boat', tuple(PV('off_boat', (-96, 40))), 66,
                   [[T(VB, -0.2), 1], [T('B092a', hx - 0.1), 1], [T('B092a', hx + 0.3), 0.6, 'standard']], 'pulse-boat-b092', True))
    labels.append(('house', 'house', 'J0189-chip-house', tuple(PV('off_house', (0, -40))), 66, house_op, None, True))
    labels.append(('boatness', 'boatness', 'J0189-chip-boatness', tuple(PV('off_bness', (0, -44))), 66, [[T(VB, -0.2), 1]], 'pulse-boatness-b092', False))
    wch_op = [[T(VB, ew + 0.2), 0], [T(VB, ew + 0.6), 1, 'standard']] + w_dim[:]
    wch_op = [[T(VB, ew + 0.2), 0], [T(VB, ew + 0.6), 1, 'standard'], [T('B092', dfn - 0.25), 1], [T('B092', dfn + 0.35), 0, 'standard']]
    woff = PV('off_words', {'vessel': [-70, -26], 'made': [70, -26], 'travel': [70, 26], 'water': [-70, 26]})
    for w in words: labels.append((f'w-{w}', f'w-{w}', f'J0189-chip-{w}', tuple(woff[w]), PV('h_word', 54), wch_op, None, False))  # J0200 verify: h_word 54 -> 60 px so chip cap >= 27
    labels.append(('definition', 'D', 'J0189-tag-definition', tuple(PV('off_def', (0, 46))), 118,
                   [[T('B092', dfn - 0.05), 0], [T('B092', dfn + 0.35), 1, 'standard']], None, False))
    loop_in = [[T('B092a', dc - 0.05), 0], [T('B092a', dc + 0.3), 1, 'standard']] + loop_op
    for w, a in ring_words: labels.append((f'ring-{w}', f'ring-{w}', f'J0189-chip-{w}', (0, 0), PV('h_word', 54), loop_in, None, False))
    labels.append(('house-def', 'Hd', 'J0189-tag-house-def', tuple(PV('off_hdef', (0, -40))), 118,
                   [[T('B092a', ob('B092a', 'where') - 0.05), 0], [T('B092a', ob('B092a', 'where') + 0.3), 1, 'standard']] + hdef_op, None, False))
    tags = [('question', 'q-start', 'J0189-tag-question', tuple(PV('off_q', (-26, -30))), 70, route_op)]

    # ---------- top phrase, written as it is read (screen-fixed ink, no plate) ----------
    wtimes = {'a': ob('B088', 'vessel') - 0.17, 'vessel': ob('B088', 'vessel'), 'made': ob('B088', 'made'), 'to': ob('B088', 'made') + 0.4,
              'travel': ob('B088', 'travel'), 'on': ob('B088', 'travel') + 0.38, 'water': ob('B088', 'water')}
    phrase_out = [[T('B092', dfn - 0.05), 1], [T('B092', dfn + 0.4), 0, 'standard']]
    screen.append(('phrase', [(w, f'J0189-tag-w-{w}', wtimes[w]) for w in ('a', 'vessel', 'made', 'to', 'travel', 'on', 'water')], PV('y_phrase', 64), 72, phrase_out))
    # bars panel
    ab = ob('B092b', 'about')
    panel = ('bars', 'J0189-bars', PV('panel', [640, 588, 860]), [[T('B092b', ab - 0.1), 0], [T('B092b', ab + 0.3), 1, 'standard']])

    # ---------- camera (continues J0177: pose + velocity at B088 start; views near its last direction) ----------
    e0, t0 = S['eye'], S['tgt']; fd0 = sub(e0, t0); d0 = math.sqrt(dot(fd0, fd0)); fd0 = norm(fd0)
    def look(c, rz, dz, dist):
        fd = norm(add(rotz(fd0, rz), [0, 0, dz])); return add(c, mul(fd, dist)), c
    chainC = mul(add(D, mul(D, 0.0)), 0.5)
    k = [(bstart, e0, t0)]
    def key(t, c, rz, dz, dist): e, tg = look(c, rz, dz, dist); k.append((t, e, tg))
    cp = PV('cam', {})
    def C(nm, dflt): return cp.get(nm, dflt)
    key(VC['B088'] + 3.0, mul(D, 0.5), *C('k1', [4, 0.0, 2.8]))
    key(VC['B089'] + 1.6, mul(D, 0.55), *C('k2', [8, 0.03, 2.9]))
    key(VC['B092'] + 3.0, lerp(mul(D, 0.6), mid, 0.5), *C('k3', [10, 0.04, 2.7]))
    key(VC['B092'] + 6.8, lerp(mid, mul(D, 0.6), 0.3), *C('k4', [12, 0.05, 2.25]))
    key(VC['B092a'] + 2.6, lerp(mid, Cl, 0.45), *C('k5', [13, 0.06, 3.0]))
    key(VC['B092a'] + 6.4, lerp(mul(add(D, Hd), 0.4), mid, 0.3), *C('k6', [12, 0.07, 2.8]))
    key(VC['B092b'] + 2.4, lerp(mid, O, 0.45), *C('k7', [8, 0.06, 2.9]))
    key(bend, lerp(mid, O, 0.5), *C('k8', [2, 0.03, 3.0]))
    def tanf(i):
        if i == 0: return [S['veye'], S['vtgt']]
        if i == len(k) - 1: return [mul(sub(k[i][c], k[i - 1][c]), 0.35 / (k[i][0] - k[i - 1][0])) for c in (1, 2)]
        return [mul(sub(k[i + 1][c], k[i - 1][c]), 1 / (k[i + 1][0] - k[i - 1][0])) for c in (1, 2)]
    tgs = [tanf(i) for i in range(len(k))]
    n = int((bend - bstart) * 8) + 1
    eye_k, tgt_k, samples = [], [], []
    for s in range(n + 1):
        tt = bstart + (bend - bstart) * s / n
        e, tg = hermite(k, tgs, tt)
        if math.sqrt(dot(e, e)) < 1.5: e = mul(norm(e), 1.5)
        samples.append((tt, e, tg))
        cue = max((b for b in BEATS if VC[b] - 0.1 <= tt), key=lambda b: VC[b], default='B088')
        eye_k.append([TV(cue, round(tt - VC[cue], 4)), R3(e), 'linear']); tgt_k.append([TV(cue, round(tt - VC[cue], 4)), R3(tg), 'linear'])
    camera = {'mode': 'lookat', 'fovY': 40, 'tracks': {'eye': eye_k, 'target': tgt_k}}

    sig, cues = {}, {}
    def pulse(name, b, word, mention):
        on = ob(b, word); cues[f'say-{name}'] = [f'v-{b}', round(on, 3)]
        sig[f'pulse-{name}'] = {'type': 'pulse', 'at': [f'v-{b}', round(on - 0.14, 3)], 'amount': 0.1, 'attack': 0.12, 'release': 0.25, 'mention': mention}
    pulse('boat-b092', 'B092', 'boat', 'B092 "boat" (boat chip)')
    pulse('boatness-b092', 'B092', 'boatness', 'B092 "Boatness" (boatness chip)')
    return dict(VC=VC, prims=prims, labels=labels, tags=tags, screen=screen, panel=panel, pts=pts, camera=camera, sig=sig, cues=cues,
                samples=samples, bstart=bstart, bend=bend, words=words)

def styles():
    brown = {'strokes': [{'color': '#5f3e16', 'width': 6, 'cap': 'butt'}, {'color': '#a67e4c', 'width': 1.6, 'dy': -0.9}],
             'head': {'shape': 'triangle', 'length': 16, 'width': 13, 'fill': '#7a542c', 'stroke': {'color': '#5f3e16', 'width': 1}}}
    teal = {'strokes': [{'color': '#e9e2cc', 'width': 10, 'cap': 'round', 'opacity': .45, 'blur': 3}, {'color': '#1f5458', 'width': 6, 'cap': 'butt'}, {'color': '#4f8c8f', 'width': 1.6, 'dy': -0.9}],
            'head': {'shape': 'triangle', 'length': 18, 'width': 15, 'fill': '#1f5458', 'stroke': {'color': '#163f42', 'width': 1}}}
    return {
        'b088-arrow-direction': brown,
        'b088-arrow-word': {'strokes': [{'color': '#604e2d', 'width': 3.6, 'cap': 'butt'}], 'head': {'shape': 'triangle', 'length': 13, 'width': 10, 'fill': '#584424', 'stroke': {'color': '#584424', 'width': 1}}},
        'b088-arrow-def': teal,
        'b088-arrow-def-thin': {'strokes': [{'color': '#1f5458', 'width': 3.2, 'cap': 'butt', 'dash': '10 6'}], 'head': {'shape': 'triangle', 'length': 13, 'width': 10, 'fill': '#1f5458', 'stroke': {'color': '#1f5458', 'width': 1}}},
        'b088-road': {'strokes': [{'color': '#5f3e16', 'width': 4.5, 'cap': 'butt', 'dash': '12 7'}],
                      'head': {'shape': 'triangle', 'length': 16, 'width': 13, 'fill': '#7a542c', 'stroke': {'color': '#5f3e16', 'width': 1}}},
        'b088-route': {'strokes': [{'color': '#4a4a40', 'width': 3, 'cap': 'round', 'dash': '2 8'}]},
        'b088-bracket': {'strokes': [{'color': '#e9e2cc', 'width': 8, 'cap': 'round', 'opacity': .5, 'blur': 2}, {'color': '#1f5458', 'width': 3, 'cap': 'round'}]},
        'b088-loop': {'strokes': [{'color': '#3f3a2c', 'width': 3, 'cap': 'round', 'dash': '9 6'}]},
        'b088-loop-head': {'strokes': [{'color': '#3f3a2c', 'width': 0.5}], 'head': {'shape': 'triangle', 'length': 14, 'width': 11, 'fill': '#3f3a2c', 'stroke': {'color': '#3f3a2c', 'width': 1}}},
        'b088-leader': {'strokes': [{'color': '#585442', 'width': 1.5, 'dash': '6 4'}]},
    }

def main():
    frag = json.loads(FRAG.read_text())
    audio_before = json.dumps(frag['audio_runs'], sort_keys=True)
    B = build(frag); VC = B['VC']
    from PIL import Image
    if ADIR.exists(): shutil.rmtree(ADIR)
    ADIR.mkdir(parents=True)
    assets = {k: v for k, v in frag.get('assets', {}).items() if k.startswith('ravi-')}
    def add_img(key):
        shutil.copyfile(ASRC / f'{key}.webp', ADIR / f'{key}.webp')
        assets[key] = {'src': f'{ADIR_REL}/{key}.webp', 'why': 'chip / ink word / panel for B088-B092b (J0189 assets.py: B031 chip plate, ink no plate)'}
        return Image.open(ADIR / f'{key}.webp').size
    lab_nodes, lprims = [], []
    for lid, pt, asset, (ox, oy), h, op, sg, leader in B['labels']:
        w0, h0 = add_img(asset); w = round(w0 * h / h0, 1); nid = f'b088-lab-{lid}'
        tr = {'opacity': op}
        if sg: tr['scale'] = {'base': 1, 'add': [{'signal': sg, 'out': 'scale', 'gain': 1}]}
        lab_nodes.append({'id': nid, 'type': 'image', 'asset': asset, 'box': [0, 0, w, h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': [ox, oy]}, 'tracks': tr, 'why': 'word chip anchored to its point'})
        if leader:
            fx = 0.5 - 0.5 * math.copysign(1, ox) * (abs(ox) > abs(oy)); fy = 0.5 - 0.5 * math.copysign(1, oy) * (abs(oy) >= abs(ox))
            lprims.append({'id': f'{nid}-ld', 'kind': 'leader', 'from': pt, 'to': {'node': nid, 'attach': [fx, fy]}, 'style': 'b088-leader', 'tracks': {'opacity': op}})
    for lid, pt, asset, off, h, op in B['tags']:
        w0, h0 = add_img(asset)
        lab_nodes.append({'id': f'b088-tag-{lid}', 'type': 'image', 'asset': asset, 'box': [0, 0, round(w0 * h / h0, 1), h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': list(off)}, 'tracks': {'opacity': op}, 'why': 'ink "?" continuing B087'})
    for lid, items, cy, h, out in B['screen']:
        sizes = [add_img(a) for _, a, _ in items]; ws = [round(s[0] * h / s[1], 1) for s in sizes]
        gap = 0.0; total = sum(ws) + gap * (len(ws) - 1); x = 640 - total / 2
        for (w, a, t), wd in zip(items, ws):
            lab_nodes.append({'id': f'b088-{lid}-{w}', 'type': 'image', 'asset': a, 'box': [round(x, 1), round(cy - h / 2, 1), wd, h], 'origin': [0.5, 0.5],
                              'tracks': {'opacity': [[T('B088', t - 0.05), 0], [T('B088', t + 0.18), 1, 'standard']] + out},
                              'why': 'the definition written word by word as it is read (screen-fixed ink, no plate)'})
            x += wd + gap
    lid, a, (cx, cy, pw), op = B['panel']
    w0, h0 = add_img(a); ph = round(h0 * pw / w0, 1)
    lab_nodes.append({'id': 'b088-panel', 'type': 'image', 'asset': a, 'box': [round(cx - pw / 2, 1), round(cy - ph / 2, 1), pw, ph], 'origin': [0.5, 0.5],
                      'tracks': {'opacity': op}, 'why': 'two coordinate rows (boatness / definition): first 64 of ~12,000, nearly equal (seeded, illustrative)'})
    film = {'id': 'b088-film', 'type': 'group', 'time': ['b088-in', 'b088-out'],
            'why': 'B088-B092b (PLN-P062 P081): word directions add into the phrase direction, lands near boatness; dictionaries go in circles; ~12,000 directions; rough pass',
            'children': [{'id': 'b088-bg', 'type': 'path', 'box': [0, 0, W, H], 'path': {'d': f'M0 0H{W}V{H}H0Z', 'fill': {'color': '#bcaf9b'}, 'strokes': []},
                          'why': 'same beige stage as B082-B087: first frame continues B087 (same geometry, camera pose and velocity)'},
                         {'id': 'b088-world', 'type': 'space3d', 'space': SPACE, 'box': [0, 0, W, H], 'prims': B['prims'] + lprims,
                          'why': 'ball, arrows, chain, bracket, loop, leaders'}] + lab_nodes}
    cues = {'b088-in': ['v-B088', round(B['bstart'] - VC['B088'] - LAG, 4)], 'b088-out': ['v-B092b', round(B['bend'] - VC['B092b'] - LAG, 4)]}
    for b in BEATS: cues[f'v-{b}'] = VC[b]; cues[f'f-{b}'] = [f'v-{b}', -LAG]
    cues.update(B['cues'])
    frag['nodes'] = {'in-film-b088': [film]}
    frag['spaces'] = {SPACE: {'camera': B['camera'], 'points': B['pts']}}
    frag['styles'] = styles(); frag['assets'] = assets; frag['cues'] = cues; frag['signals'] = B['sig']
    vis = {'B088': 'Continues B087 (boat road to boatness, "?" route). The definition is written word by word at the top as it is read; on "Each word" four word arrows (vessel, made, travel, water) draw from the origin at once, chips at their tips.',
           'B089': 'On "Together" the four arrows slide head to tail into one chain; on "point back" the teal phrase arrow draws to the chain end, landing close to boatness; the "?" route goes.',
           'B092': 'Chain and top phrase give way to one chip ("a vessel made to travel on water") at the phrase arrow tip; pulses on "boat" and "Boatness"; camera eases in; a teal bracket joins the two tips on "land close".',
           'B092a': 'A loop of three chips (vessel, ship, craft) draws beside the pair on "Dictionaries go in circles"; a dot runs round it on "explained with other words"; then the house arrow returns and its definition arrow ("a building people live in") lands beside it.',
           'B092b': 'House pair dims; a panel of two coordinate rows (boatness / definition, first 64 of about 12,000) appears on "about twelve thousand"; the camera turns so the two arrows nearly overlap.'}
    ost = {'B088': ['a vessel made to travel on water', 'vessel', 'made', 'travel', 'water', 'boat', 'boatness', '?'],
           'B089': ['vessel', 'made', 'travel', 'water', 'boat', 'boatness'], 'B092': ['a vessel made to travel on water', 'boat', 'boatness'],
           'B092a': ['vessel', 'ship', 'craft', 'house', 'a building people live in'], 'B092b': ['boatness', 'definition', 'first 64 of about 12,000']}
    for bt in frag['beats']:
        b = bt['id']
        bt['written']['on_screen_text'] = ost[b]; bt['written']['on_screen_text_note'] = 'chips / ink words (images) anchored to space points or screen-fixed (J0189)'
        bt['visual']['notes'] = vis[b] + ' Rough pass (P081/J0189).'
        bt['visual']['layers'] = [{'layer': 'b088-film', 'why': vis[b]}]
    frag['stretch']['build'] = 'J0189 (P081) rough pass: gen plans/jobs/J0189-p081/gen_b088.py (+assets.py, words.json, onsets.json); start state from J0177 b086b-087 fragment'
    assert json.dumps(frag['audio_runs'], sort_keys=True) == audio_before
    FRAG.write_text(json.dumps(frag, indent=1, ensure_ascii=False) + '\n')
    root = json.loads(ROOT.read_text())
    ch = root['root']['children']; inc = {'$include': 'section-zero/b088-092b.json#/nodes/in-film-b088'}
    if inc not in ch:
        idx = None
        for key in ('section-zero/b086b-087.json#/nodes/in-film-b086b', 'section-zero/b083-086a.json#/nodes/in-film-b083',
                    'section-zero/b082a-082d.json#/nodes/in-film-b082a'):
            idx = next((i for i, c in enumerate(ch) if c == {'$include': key}), None)
            if idx is not None: break
        ch.insert((idx if idx is not None else len(ch) - 1) + 1, inc)
    for key in ('spaces', 'styles'):
        lst = root.setdefault(key, {}).setdefault('$include', []); ref = f'section-zero/b088-092b.json#/{key}'
        if ref not in lst: lst.append(ref)
    ROOT.write_text(json.dumps(root, indent=1, ensure_ascii=False) + '\n')
    json.dump({'VC': VC, 'samples': [[s[0], R3(s[1]), R3(s[2])] for s in B['samples']]}, open(HERE / 'build_out.json', 'w'))
    print('ok', len(B['prims']), 'prims', len(lab_nodes), 'labels', 'cam keys', len(B['camera']['tracks']['eye']))

if __name__ == '__main__':
    main()
