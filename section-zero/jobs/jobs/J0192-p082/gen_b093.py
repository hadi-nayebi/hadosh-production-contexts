#!/usr/bin/env python3
"""J0192 / P082: build B093-B094d (rough pass) into the stretch fragment b093-094d.json.
Generator = data only: writes JSON (one space3d world layer + anchored chips/tags + screen captions, space s093, styles,
cues, signals) and copies chip/tag images made by assets.py. Player generic (space3d: arrow/line/sphereDots/tree/points).

Story (PLN-P062 P082, final_script.json B093-B094d):
  B093  "Now give the vessel a different job. A vessel made to store water. Same vessel, same water. This time we're
        describing a container."  The phrase chain vessel + made + travel on + water (head-to-tail arrows, chips on
        each) with its result arrow to "boat". On "different job" the "travel on" chip goes; on "store" a "store" chip
        comes and that one step turns (one eased move); the water step rides along, the result arrow swings to another
        part of the plot: "container". A dashed ghost keeps where boat was. Pulses: vessel, vessel, water, container.
  B094  "That's the calculator again. Change what goes in, and the direction that comes out changes."  ink caption
        "text calculator" (top); on "Change what goes in" the input flips back to travel on (result swings to boat),
        pulse on the result arrow on "direction", on "changes" it flips to store again (container).
  B094a "Back to our ball. This time, give every arrow its length back, and it bursts open."  chain goes, the B082
        concept ball returns (same dots / colours); spokes grow on "give every arrow its length back"; on "bursts open"
        the ball goes and six long trunk arrows shoot out past the sphere (one per B082 family direction), their first
        branches following.
  B094b "Some directions hold whole categories of finer directions inside them, and their tips lead on to others."
        six branch names on "categories" (things people make, nature, things people do, qualities, people,
        time & places); camera moves to "things people make"; the other trunks dim; boats / houses / tools on
        "finer directions"; on "tips lead on to others" the next directions grow from those tips.
  B094c "The deeper you go into a category, the more directions there are."  camera pushes in along boats; canoe /
        yacht / galleon; deeper levels branch out, denser at every level.
  B094d "It's a sketch: each category gets its own starting point. A real model uses one."  "a sketch" caption; camera
        pulls back; rings mark the local starting points (make tip, boats tip) + tag; on "A real model uses one" the
        shared origin gets a ring and dashed parallel copies of the make branches grow from it (one event); caption
        "one shared origin".
Every key hangs off a voice cue v-<beat> (= placed clip start) + an offset measured on the Ravi take (words.json +
onsets.json), so a time_insert / clone swap only moves the six v- cues. Geometry is illustrative (seeded, hand data).
Start state: B088-B092b (P081) not built when this was written -> starts from a clean beige concept-space stage; the
joint must be re-generated once P081 lands (read its end camera, see JOINT note in EXE-J0192.md).
"""
import json, math, pathlib, shutil, os, random

HERE = pathlib.Path(__file__).resolve().parent
POL = pathlib.Path.home() / 'workspace/section-zero/polish'
WT = pathlib.Path(os.environ.get('WT', str(HERE / 'wt')))
SC = WT / 'system/scenes'
FRAG = SC / 'section-zero/b093-094d.json'
ROOT = SC / 'section-zero-b001-035.final.json'
ADIR_REL = 'assets/opening/muse/b093-094d'
ADIR = SC / ADIR_REL
ASRC = HERE / 'src'
W, H = 1280, 720
SPACE = 's093'
FILM_LAG = 2.133333
PAR = json.loads(os.environ.get('P082PAR') or ((HERE / 'params.json').read_text() if (HERE / 'params.json').exists() else '{}'))
def PV(k, d): return PAR.get(k, d)
BEATS = ['B093', 'B094', 'B094a', 'B094b', 'B094c', 'B094d']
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
def rot(v, axis, deg):
    k = norm(axis); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return add(add(mul(v, c), mul(cross(k, v), s)), mul(k, dot(k, v) * (1 - c)))
def perp(d):
    u = cross(d, [0, 0, 1])
    if math.sqrt(dot(u, u)) < 1e-6: u = cross(d, [1, 0, 0])
    u = norm(u); return u, cross(d, u)
def turn(d, ang, phi):
    u, v = perp(d); side = add(mul(u, math.cos(math.radians(phi))), mul(v, math.sin(math.radians(phi))))
    return norm(add(mul(d, math.cos(math.radians(ang))), mul(side, math.sin(math.radians(ang)))))

def hermite(keys, tangents, tt):
    i = max(k for k in range(len(keys) - 1) if keys[k][0] <= tt + 1e-9) if tt < keys[-1][0] else len(keys) - 2
    ta, tb = keys[i][0], keys[i + 1][0]; h = tb - ta; uu = (tt - ta) / h
    h00, h10, h01, h11 = 2*uu**3 - 3*uu**2 + 1, uu**3 - 2*uu**2 + uu, -2*uu**3 + 3*uu**2, uu**3 - uu**2
    out = []
    for comp in (1, 2):
        p0, p1 = keys[i][comp], keys[i + 1][comp]; m0, m1 = tangents[i][comp - 1], tangents[i + 1][comp - 1]
        out.append([h00 * p0[k] + h10 * h * m0[k] + h01 * p1[k] + h11 * h * m1[k] for k in range(3)])
    return out

def ease(x): return x * x * (3 - 2 * x)

# ===================================================================================================
def build(frag):
    VC = {}
    for r in frag['audio_runs']['voice-b093-094d']:
        VC[r['id'].replace('voice-b', 'B')] = r['time'][0]
    beat_start, beat_end = frag['beats'][0]['start'], frag['beats'][-1]['end']
    B1, B2, B3, B4, B5, B6 = BEATS
    pts, prims, labels, tags, screen = {}, [], [], [], []
    O = [0, 0, 0]; pts['o'] = O

    # ---------------- B093/B094: the phrase chain (head-to-tail word steps) ----------------
    vessel = PV('w_vessel', [0.50, 0.05, 0.12]); made = PV('w_made', [0.18, -0.05, 0.30])
    travel = PV('w_travel', [0.12, 0.05, -0.34]); store = PV('w_store', [-0.30, 0.02, 0.30]); water = PV('w_water', [0.30, -0.02, 0.10])
    c1 = vessel; c2 = add(c1, made)
    end_boat = add(add(c2, travel), water); end_cont = add(add(c2, store), water)
    pts['c1'] = R3(c1); pts['c2'] = R3(c2); pts['g-boat'] = R3(end_boat); pts['g-cont'] = R3(end_cont)
    # the third step turns between travel and store: list of (scene t0, t1, from, to) swings
    sw = [(VC[B1] + ob(B1, 'store') - 0.05, VC[B1] + ob(B1, 'store') + 0.85, 0, 1),
          (VC[B2] + ob(B2, 'change') - 0.05, VC[B2] + ob(B2, 'in') + 0.25, 1, 0),
          (VC[B2] + ob(B2, 'comes') + 0.05, VC[B2] + ob(B2, 'changes') + 0.55, 0, 1)]
    def slot(u):   # u 0 = travel, 1 = store; rotate in the plane of both, length lerped (one eased move)
        a, b = norm(travel), norm(store); ang = math.acos(max(-1, min(1, dot(a, b)))); ax = norm(cross(a, b))
        L = math.sqrt(dot(travel, travel)) * (1 - u) + math.sqrt(dot(store, store)) * u
        return mul(rot(a, ax, math.degrees(ang) * u), L)
    c3k, c4k = [], []
    first = True
    for (t0, t1, a, b) in sw:
        cue = B1 if t0 < VC[B2] - 0.2 else B2
        n = 12
        for i in range(n + 1):
            tt = t0 + (t1 - t0) * i / n; u = a + (b - a) * ease(i / n)
            if not first and i == 0: pass
            p3 = add(c2, slot(u)); p4 = add(p3, water)
            c3k.append([TV(cue, tt - VC[cue]), R3(p3), 'linear']); c4k.append([TV(cue, tt - VC[cue]), R3(p4), 'linear'])
        first = False
    pts['c3'] = c3k; pts['c4'] = c4k
    pts['m1'] = {'mean': ['o', 'c1']}; pts['m2'] = {'mean': ['c1', 'c2']}; pts['m3'] = {'mean': ['c2', 'c3']}; pts['m4'] = {'mean': ['c3', 'c4']}

    chain_out = [[T(B3, 0.0), 1], [T(B3, 0.55), 0, 'standard']]
    d0 = -0.45   # chain draws in as one continuous move at the very start (it continues B088-B092b's phrase)
    segs = [('vessel', 'o', 'c1'), ('made', 'c1', 'c2'), ('slot', 'c2', 'c3'), ('water', 'c3', 'c4')]
    for i, (nm, a, b) in enumerate(segs):
        s0 = d0 + i * 0.22
        tr = {'draw': [[T(B1, s0), 0], [T(B1, s0 + 0.24), 1, 'linear' if i < 3 else 'decelerate']], 'opacity': chain_out}
        if nm == 'slot':
            tr['color'] = [[T(B1, ob(B1, 'store') - 0.05), '#604e2d'], [T(B1, ob(B1, 'store') + 0.5), '#1f5458', 'standard'],
                           [T(B2, ob(B2, 'change') - 0.05), '#1f5458'], [T(B2, ob(B2, 'in') + 0.2), '#604e2d', 'standard'],
                           [T(B2, ob(B2, 'comes') + 0.05), '#604e2d'], [T(B2, ob(B2, 'changes') + 0.4), '#1f5458', 'standard']]
        prims.append({'id': f'b093-step-{nm}', 'kind': 'arrow', 'from': a, 'to': b, 'style': 'b093-step', 'tracks': tr})
    res_in = d0 + 4 * 0.22 + 0.05
    prims.append({'id': 'b093-result', 'kind': 'arrow', 'from': 'o', 'to': 'c4', 'style': 'b093-arrow-direction',
                  'tracks': {'draw': [[T(B1, res_in), 0], [T(B1, res_in + 0.35), 1, 'decelerate']], 'opacity': chain_out,
                             'scale': {'base': 1, 'add': [{'signal': 'pulse-result-b094', 'out': 'scale', 'gain': 0.5}]}}})
    gh_in = [[T(B1, ob(B1, 'store') + 0.05), 0], [T(B1, ob(B1, 'store') + 0.45), 0.85, 'standard']] + chain_out
    prims.append({'id': 'b093-ghost-boat', 'kind': 'arrow', 'from': 'o', 'to': 'g-boat', 'style': 'b093-ghost', 'tracks': {'opacity': gh_in}})
    prims.append({'id': 'b093-ghost-cont', 'kind': 'arrow', 'from': 'o', 'to': 'g-cont', 'style': 'b093-ghost',
                  'tracks': {'opacity': [[T(B2, ob(B2, 'change') - 0.05), 0], [T(B2, ob(B2, 'change') + 0.35), 0.85, 'standard']] + chain_out}})

    # chips on the chain (pulses only on spoken mentions of a still chip)
    def chip_op(t_in): return [[T(B1, t_in), 0], [T(B1, t_in + 0.25), 1, 'standard']] + chain_out
    labels.append(('vessel', 'm1', 'J0192-chip-vessel', tuple(PV('off_vessel', (0, 46))), PV('h_chip', 68), chip_op(d0 + 0.1),
                   {'base': 1, 'add': [{'signal': 'pulse-vessel-1', 'out': 'scale', 'gain': 1}, {'signal': 'pulse-vessel-2', 'out': 'scale', 'gain': 1}]}))
    labels.append(('made', 'm2', 'J0192-chip-made', tuple(PV('off_made', (-120, 0))), PV('h_chip', 68), chip_op(d0 + 0.32), None))
    st, ch, cin, co, chg = ob(B1, 'store'), ob(B2, 'change'), ob(B2, 'in'), ob(B2, 'comes'), ob(B2, 'changes')
    trav_op = [[T(B1, d0 + 0.54), 0], [T(B1, d0 + 0.79), 1, 'standard'], [T(B1, ob(B1, 'job')), 1], [T(B1, ob(B1, 'job') + 0.35), 0, 'standard'],
               [T(B2, ch - 0.05), 0], [T(B2, cin - 0.1), 0], [T(B2, cin + 0.2), 1, 'standard'], [T(B2, co), 1], [T(B2, co + 0.25), 0, 'standard']]
    sd = PV('store_delay', 0.45)  # J0192 resume: chip lands after the step finishes turning (water sweeps through it mid-turn)
    store_op = [[T(B1, st - 0.15 + sd), 0], [T(B1, st + 0.15 + sd), 1, 'standard'], [T(B2, ch - 0.05), 1], [T(B2, ch + 0.2), 0, 'standard'],
                [T(B2, co + 0.3 + sd), 0], [T(B2, co + 0.55 + sd), 1, 'standard']] + chain_out
    labels.append(('travel', 'm3', 'J0192-chip-travel-on', tuple(PV('off_slot', (130, 10))), PV('h_chip', 68), trav_op, None))
    labels.append(('store', 'm3', 'J0192-chip-store', tuple(PV('off_store', (-130, 0))), PV('h_chip', 68), store_op, None))
    labels.append(('water', 'm4', 'J0192-chip-water', tuple(PV('off_water', (90, 40))), PV('h_chip', 68), chip_op(d0 + 0.76),
                   {'base': 1, 'add': [{'signal': 'pulse-water', 'out': 'scale', 'gain': 1}]}))
    boat_op = [[T(B1, res_in + 0.2), 0], [T(B1, res_in + 0.45), 1, 'standard'], [T(B1, st - 0.05), 1], [T(B1, st + 0.25), 0, 'standard'],
               [T(B2, cin), 0], [T(B2, cin + 0.3), 1, 'standard'], [T(B2, co + 0.05), 1], [T(B2, co + 0.3), 0, 'standard']]
    cont_op = [[T(B1, st + 0.75), 0], [T(B1, st + 1.05), 1, 'standard'], [T(B2, ch - 0.05), 1], [T(B2, ch + 0.25), 0, 'standard'],
               [T(B2, chg + 0.45), 0], [T(B2, chg + 0.75), 1, 'standard']] + chain_out
    labels.append(('boat', 'c4', 'J0192-chip-boat', tuple(PV('off_end', (200, -10))), PV('h_chip', 68), boat_op, None))
    labels.append(('container', 'c4', 'J0192-chip-container', tuple(PV('off_end', (200, -10))), PV('h_chip', 68), cont_op,
                   {'base': 1, 'add': [{'signal': 'pulse-container', 'out': 'scale', 'gain': 1}]}))
    tc = ob(B2, 'calculator')
    screen.append(('text-calculator', 'J0192-tag-text-calculator', (640, PV('y_calc', 64)), PV('h_tag', 70),
                   [[T(B2, tc - 0.15), 0], [T(B2, tc + 0.2), 1, 'standard'], [T(B3, 0.0), 1], [T(B3, 0.45), 0, 'standard']]))

    # ---------------- B094a: the ball returns, spokes, bursts into six trunks ----------------
    f082 = json.loads((SC / 'section-zero/b082a-082d.json').read_text())
    pr082 = {p['id']: p for p in f082['nodes']['in-film-b082a'][0]['children'][1]['prims']}
    ball = json.loads(json.dumps(pr082['ball'])); ball['id'] = 'b093-ball'
    bu = ob(B3, 'bursts')
    ball['tracks'] = {'opacity': [[T(B3, 0.15), 0], [T(B3, 0.75), 0.85, 'standard'], [T(B3, bu - 0.1), 0.85], [T(B3, bu + 0.45), 0, 'standard']],
                      'lift': [[T(B3, ob(B3, 'give') - 0.05), 0], [T(B3, ob(B3, 'length') + 0.35), 1, 'standard']],
                      'reduce': PV('ball_n', 700)}
    prims.append(ball)
    fam = [f['around'] for f in pr082['ball']['families'] if 'around' in f]
    names6 = ['people', 'make', 'do', 'nature', 'qualities', 'time-places']
    L1 = PV('L1', 1.7)
    trunk = {nm: norm(d) for nm, d in zip(names6, fam)}
    rng = random.Random(93)
    burst0, burst1 = bu - 0.1, bu + 0.55
    l2_0, l2_1 = bu + 0.3, bu + 0.95
    dimT = [[T(B4, ob(B4, 'finer') - 0.15), 1], [T(B4, ob(B4, 'finer') + 0.35), 0.28, 'standard']]
    l2 = {}
    for nm, d in trunk.items():
        tip = mul(d, L1); pts[f't-{nm}'] = R3(tip)
        main = nm == 'make'
        tr = {'draw': [[T(B3, burst0), 0], [T(B3, burst1), 1, 'decelerate']]}
        if not main: tr['opacity'] = dimT
        prims.append({'id': f'b093-trunk-{nm}', 'kind': 'arrow', 'from': 'o', 'to': f't-{nm}', 'style': 'b093-arrow-direction', 'tracks': tr})
        phi0 = rng.uniform(0, 360)
        for j in range(3):
            dd = turn(d, PV('l2_ang', 34) + rng.uniform(-6, 6), phi0 + j * 120 + rng.uniform(-15, 15))
            Lb = PV('L2', 0.78) * rng.uniform(0.9, 1.1)
            p2 = add(tip, mul(dd, Lb)); l2[(nm, j)] = (tip, dd, p2)
            pts[f'l2-{nm}-{j}'] = R3(p2)
            tr2 = {'draw': [[T(B3, l2_0), 0], [T(B3, l2_1), 1, 'decelerate']]}
            if not main: tr2['opacity'] = dimT
            prims.append({'id': f'b093-l2-{nm}-{j}', 'kind': 'arrow', 'from': f't-{nm}', 'to': f'l2-{nm}-{j}',
                          'style': 'b093-branch' if main else 'b093-branch-thin', 'tracks': tr2})
    # deeper trees on the other trunks' level-2 tips (generic seeded tree prim), drawn at the burst, dimmed in B094b
    for (nm, j), (tip, dd, p2) in l2.items():
        if nm == 'make': continue
        prims.append({'id': f'b093-tree-{nm}-{j}', 'kind': 'tree', 'root': f'l2-{nm}-{j}', 'dirs': [R3(dd)], 'levels': 2, 'branch': [2, 3],
                      'length': 0.32, 'decay': 0.7, 'spread': 32, 'jitter': 12, 'seed': 930 + 7 * names6.index(nm) + j, 'style': 'b093-tree',
                      'tracks': {'draw': [[T(B3, l2_1 - 0.1), 0], [T(B4, 0.6), 1, 'decelerate']], 'dim': [[T(B4, ob(B4, 'finer') - 0.15), 0], [T(B4, ob(B4, 'finer') + 0.35), 1, 'standard']]}})

    # ---------------- B094b/c: inside "things people make" ----------------
    sub_names = ['boats', 'houses', 'tools']
    fi, tip_t, lead = ob(B4, 'finer'), ob(B4, 'tips'), ob(B4, 'lead')
    for j, sn in enumerate(sub_names):
        labels.append((sn, f'l2-make-{j}', f'J0192-chip-{sn}', tuple(PV(f'off_{sn}', [(70, -36), (80, 30), (-80, 30)][j])), PV('h_l2', 64),
                       [[T(B4, fi - 0.1), 0], [T(B4, fi + 0.25), 1, 'standard']] + ([] if sn == 'boats' else [[T(B5, 0.2), 1], [T(B5, 0.7), 0, 'standard']]), None))
    # boats: level 3 (canoe, yacht, galleon + one more), drawn on "tips lead on to others"
    tipB, dB, pB = l2[('make', 0)]
    l3 = []
    for k in range(4):
        dd = turn(dB, PV('l3_ang', 30) + rng.uniform(-5, 5), 45 + k * 90 + rng.uniform(-12, 12))
        p3 = add(pB, mul(dd, PV('L3', 0.5) * rng.uniform(0.9, 1.1))); l3.append((dd, p3)); pts[f'l3-boats-{k}'] = R3(p3)
        prims.append({'id': f'b093-l3-boats-{k}', 'kind': 'arrow', 'from': 'l2-make-0', 'to': f'l3-boats-{k}', 'style': 'b093-branch',
                      'tracks': {'draw': [[T(B4, tip_t - 0.05), 0], [T(B4, tip_t + 0.6), 1, 'decelerate']]}})
    for k, nmk in enumerate(['canoe', 'yacht', 'galleon']):
        labels.append((nmk, f'l3-boats-{k}', f'J0192-chip-{nmk}', tuple(PV(f'off_{nmk}', [(0, -34), (60, 26), (-60, 26)][k])), PV('h_l3', 60),
                       [[T(B5, ob(B5, 'category') - 0.2), 0], [T(B5, ob(B5, 'category') + 0.1), 1, 'standard'], [T(B6, 0.0), 1], [T(B6, 0.5), 0, 'standard']], None))
    # deeper: trees from boats' level-3 tips (B094c "the more directions there are") + houses/tools (lead on to others)
    mo = ob(B5, 'more')
    for k, (dd, p3) in enumerate(l3):
        prims.append({'id': f'b093-tree-boats-{k}', 'kind': 'tree', 'root': f'l3-boats-{k}', 'dirs': [R3(dd)], 'levels': 3, 'branch': 3,
                      'length': 0.2, 'decay': 0.72, 'spread': 30, 'jitter': 12, 'seed': 960 + k, 'style': 'b093-tree',
                      'tracks': {'draw': [[T(B5, mo - 0.25), 0], [T(B5, mo + 1.2), 1, 'decelerate']]}})
    for j in (1, 2):
        tip2, dd, p2 = l2[('make', j)]
        prims.append({'id': f'b093-tree-make-{j}', 'kind': 'tree', 'root': f'l2-make-{j}', 'dirs': [R3(dd)], 'levels': 3, 'branch': 3,
                      'length': 0.3, 'decay': 0.7, 'spread': 32, 'jitter': 12, 'seed': 950 + j, 'style': 'b093-tree',
                      'tracks': {'draw': [[T(B4, lead - 0.1), 0], [T(B4, lead + 0.6), 0.34, 'decelerate'], [T(B5, mo - 0.25), 0.34], [T(B5, mo + 1.2), 1, 'decelerate']]}})

    # six branch names on "categories"
    ca = ob(B4, 'categories')
    for nm in names6:
        main = nm == 'make'
        op = [[T(B4, ca - 0.15), 0], [T(B4, ca + 0.2), 1, 'standard']]
        if not main: op += [[T(B4, fi - 0.15), 1], [T(B4, fi + 0.35), 0, 'standard']]
        tags.append((f'cat-{nm}', f't-{nm}', f'J0192-tag-{nm}', tuple(PV(f'off_t_{nm}', (0, -44) if main else (0, -40))), PV('h_tag', 70), op))

    # ---------------- B094d: own starting points vs one shared origin ----------------
    sk, own, real, one = ob(B6, 'sketch'), ob(B6, 'own'), ob(B6, 'real'), ob(B6, 'one')
    pts['ring-make'] = pts['t-make']; pts['mid-make'] = {'mean': ['o', 't-make']}; pts['ring-boats'] = pts['l2-make-0']
    prims.append({'id': 'b093-own-rings', 'kind': 'dots', 'names': ['ring-make', 'ring-boats'], 'dotPx': 9, 'fill': '#8a6414',
                  'ring': {'color': '#fbf4dc', 'width': 3},
                  'tracks': {'opacity': [[T(B6, own - 0.1), 0], [T(B6, own + 0.25), 1, 'standard']]}})
    prims.append({'id': 'b093-origin-ring', 'kind': 'dots', 'names': ['o'], 'dotPx': 11, 'fill': '#1f5458',
                  'ring': {'color': '#fbf4dc', 'width': 3},
                  'tracks': {'opacity': [[T(B6, real - 0.15), 0], [T(B6, real + 0.15), 1, 'standard']],
                             'scale': {'base': 1, 'add': [{'signal': 'pulse-origin', 'out': 'scale', 'gain': 1}]}}})
    for j in range(3):
        tip2, dd, p2 = l2[('make', j)]
        pts[f'sh-{j}'] = R3(mul(dd, math.sqrt(dot(sub(p2, tip2), sub(p2, tip2)))))
        prims.append({'id': f'b093-shared-{j}', 'kind': 'arrow', 'from': 'o', 'to': f'sh-{j}', 'style': 'b093-shared',
                      'tracks': {'draw': [[T(B6, ob(B6, 'model') - 0.05), 0], [T(B6, ob(B6, 'model') + 0.6), 1, 'decelerate']]}})
    tags.append(('own-start', 'ring-make', 'J0192-tag-own-start', tuple(PV('off_own', (0, 44))), PV('h_own', 66),
                 [[T(B6, own - 0.1), 0], [T(B6, own + 0.25), 1, 'standard'], [T(B6, real - 0.3), 1], [T(B6, real), 0, 'standard']]))
    screen.append(('sketch', 'J0192-tag-sketch', (640, PV('y_cap', 64)), PV('h_tag', 70), [[T(B6, sk - 0.15), 0], [T(B6, sk + 0.2), 1, 'standard'], [T(B6, real - 0.25), 1], [T(B6, real + 0.05), 0, 'standard']]))
    screen.append(('one-origin', 'J0192-tag-one-origin', (640, PV('y_cap', 64)), PV('h_tag', 70), [[T(B6, real + 0.05), 0], [T(B6, real + 0.35), 1, 'standard']]))
    tags.append(('cat-make-d', 'mid-make', 'J0192-tag-make', tuple(PV('off_t_make', (60, -44))), PV('h_tag', 70),
                 [[T(B6, 0.1), 0], [T(B6, 0.6), 1, 'standard']]))
    # the make tag (B094b) goes in B094c when the camera dives into boats, returns in B094d (cat-make-d)
    for i, tg in enumerate(tags):
        if tg[0] == 'cat-make': tags[i] = (tg[0], tg[1], tg[2], tg[3], tg[4], tg[5] + [[T(B5, 0.1), 1], [T(B5, 0.6), 0, 'standard']])

    # =============================== camera ===============================
    def look(center, from_dir, dist): return add(center, mul(norm(from_dir), dist)), center
    cc = mul(add(add(c1, c2), add(end_boat, end_cont)), 0.25)
    Tm = pts['t-make']; pB_ = pts['l2-make-0']
    def P_(k, d): return PV(k, d)
    keys = [
        (beat_start - 0.5, *look(add(cc, P_('cc0', [0, 0, 0])), P_('v0', [0.25, -1, 0.35]), P_('dist0', 2.7))),
        (VC[B1] + 3.0, *look(cc, P_('v1', [0.35, -1, 0.32]), P_('dist1', 2.6))),
        (VC[B1] + 7.0, *look(cc, P_('v2', [0.45, -1, 0.4]), P_('dist2', 2.7))),
        (VC[B2] + 2.6, *look(add(cc, P_('cc3', [0, 0, 0.08])), P_('v3', [0.5, -1, 0.45]), P_('dist3', 2.95))),
        (VC[B2] + 5.0, *look(add(cc, P_('cc3', [0, 0, 0.08])), P_('v4', [0.55, -1, 0.45]), P_('dist4', 3.05))),
        (VC[B3] + 1.2, *look(O, P_('v5', [0.45, -1, 0.45]), P_('dist5', 3.6))),
        (VC[B3] + 3.3, *look(O, P_('v6', [0.35, -1, 0.5]), P_('dist6', 3.9))),
        (VC[B3] + ob(B3, 'open') + 0.9, *look(O, P_('v7', [0.3, -1, 0.55]), P_('dist7', 6.2))),
        (VC[B4] + 1.4, *look(lerp(O, Tm, P_('u8', 0.2)), P_('v8', [0.35, -1, 0.55]), P_('dist8', 6.0))),
        (VC[B4] + 4.2, *look(lerp(O, Tm, P_('u9', 0.85)), P_('v9', [0.55, -0.9, 0.5]), P_('dist9', 3.4))),
        (VC[B5] + 0.6, *look(lerp(Tm, pB_, P_('u10', 0.55)), P_('v10', [0.55, -0.9, 0.55]), P_('dist10', 2.6))),
        (VC[B5] + 3.8, *look(lerp(Tm, pB_, P_('u11', 1.0)), P_('v11', [0.5, -0.9, 0.6]), P_('dist11', 1.95))),
        (VC[B6] + 2.6, *look(lerp(O, Tm, P_('u12', 0.55)), P_('v12', [0.5, -0.95, 0.5]), P_('dist12', 4.3))),
        (beat_end, *look(lerp(O, Tm, P_('u12', 0.55)), P_('v13', [0.45, -0.95, 0.52]), P_('dist13', 4.5))),
    ]
    def tanf(i):
        if i == 0: return [mul(sub(keys[1][c], keys[0][c]), 0.5 / (keys[1][0] - keys[0][0])) for c in (1, 2)]
        if i == len(keys) - 1: return [mul(sub(keys[i][c], keys[i - 1][c]), 0.5 / (keys[i][0] - keys[i - 1][0])) for c in (1, 2)]
        return [mul(sub(keys[i + 1][c], keys[i - 1][c]), 1 / (keys[i + 1][0] - keys[i - 1][0])) for c in (1, 2)]
    tgs = [tanf(i) for i in range(len(keys))]
    t_start = beat_start - 0.5
    n = int((beat_end - t_start) * 8) + 1
    eye_k, tgt_k, samples = [], [], []
    for s in range(n + 1):
        tt = t_start + (beat_end - t_start) * s / n
        e, tg = hermite(keys, tgs, tt)
        samples.append((tt, e, tg))
        eye_k.append([TV(B1, round(tt - VC[B1], 4)), R3(e), 'linear']); tgt_k.append([TV(B1, round(tt - VC[B1], 4)), R3(tg), 'linear'])
    camera = {'mode': 'lookat', 'fovY': 40, 'tracks': {'eye': eye_k, 'target': tgt_k}}

    # signals: peak ~20 ms before the waveform onset (attack 0.12 => at = onset - 0.14), scene time
    sig, cues = {}, {}
    def pulse(name, b, on, mention):
        cues[f'say-{name}'] = [f'v-{b}', round(on, 3)]
        sig[f'pulse-{name}'] = {'type': 'pulse', 'at': [f'v-{b}', round(on - 0.14, 3)], 'amount': 0.1, 'attack': 0.12, 'release': 0.25, 'mention': mention}
    pulse('vessel-1', B1, ob(B1, 'vessel'), 'B093 "vessel" (vessel chip)')
    pulse('vessel-2', B1, ob(B1, 'vessel2'), 'B093 "Same vessel" (vessel chip)')
    pulse('water', B1, ob(B1, 'water2'), 'B093 "same water" (water chip)')
    pulse('container', B1, ob(B1, 'container'), 'B093 "container" (container chip, landed at store+0.9 s)')
    pulse('result-b094', B2, ob(B2, 'direction'), 'B094 "direction" (the result arrow, still between swings)')
    pulse('origin', B6, ob(B6, 'one'), 'B094d "uses one" (the shared origin ring)')
    return dict(VC=VC, prims=prims, labels=labels, tags=tags, screen=screen, pts=pts, camera=camera, sig=sig, cues=cues,
                samples=samples, beat_start=beat_start, beat_end=beat_end)

def styles():
    brown = {'strokes': [{'color': '#5f3e16', 'width': 6, 'cap': 'butt'}, {'color': '#a67e4c', 'width': 1.6, 'dy': -0.9}],
             'head': {'shape': 'triangle', 'length': 16, 'width': 13, 'fill': '#7a542c', 'stroke': {'color': '#5f3e16', 'width': 1}}}
    return {
        'b093-arrow-direction': brown,
        'b093-step': {'strokes': [{'color': '#604e2d', 'width': 3.6, 'cap': 'butt'}], 'head': {'shape': 'triangle', 'length': 12, 'width': 10, 'fill': '#584424', 'stroke': {'color': '#584424', 'width': 1}}},
        'b093-ghost': {'strokes': [{'color': '#3f2a10', 'width': 2.2, 'dash': '7 5', 'opacity': .85}], 'head': {'shape': 'open', 'length': 12, 'width': 10, 'stroke': {'color': '#3f2a10', 'width': 2}}},
        'b093-branch': {'strokes': [{'color': '#5f3e16', 'width': 4, 'cap': 'butt'}, {'color': '#a67e4c', 'width': 1.2, 'dy': -0.6}],
                        'head': {'shape': 'triangle', 'length': 12, 'width': 10, 'fill': '#7a542c', 'stroke': {'color': '#5f3e16', 'width': 1}}},
        'b093-branch-thin': {'strokes': [{'color': '#604e2d', 'width': 2.6, 'cap': 'butt'}], 'head': {'shape': 'triangle', 'length': 10, 'width': 7.2, 'fill': '#584424', 'stroke': {'color': '#584424', 'width': 1}}},
        'b093-tree': {'color': '#6a5634', 'width': 2.2},
        'b093-shared': {'strokes': [{'color': '#e9e2cc', 'width': 8, 'cap': 'round', 'opacity': .5, 'blur': 2}, {'color': '#1f5458', 'width': 3, 'dash': '9 6'}],
                        'head': {'shape': 'triangle', 'length': 14, 'width': 11, 'fill': '#1f5458', 'stroke': {'color': '#1f5458', 'width': 1}}},
        'b093-leader': {'strokes': [{'color': '#585442', 'width': 1.5, 'dash': '6 4'}]},
    }

def main():
    frag = json.loads(FRAG.read_text())
    audio_before = json.dumps(frag['audio_runs'], sort_keys=True)
    B = build(frag)
    VC = B['VC']
    from PIL import Image
    ADIR.mkdir(parents=True, exist_ok=True)
    assets = {k: v for k, v in frag.get('assets', {}).items() if k.startswith('ravi-')}
    def add_img(key):
        shutil.copyfile(ASRC / f'{key}.webp', ADIR / f'{key}.webp')
        assets[key] = {'src': f'{ADIR_REL}/{key}.webp', 'why': 'word chip / ink tag for B093-B094d (J0192 assets.py: B031 chip plate, ink tags no plate)'}
        return Image.open(ADIR / f'{key}.webp').size
    lab_nodes = []
    for lid, pt, asset, (ox, oy), h, op, scale in B['labels']:
        w0, h0 = add_img(asset); w = round(w0 * h / h0, 1)
        tr = {'opacity': op}
        if scale: tr['scale'] = scale
        lab_nodes.append({'id': f'b093-lab-{lid}', 'type': 'image', 'asset': asset, 'box': [0, 0, w, h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': [ox, oy]}, 'tracks': tr, 'why': 'word chip anchored to its point'})
    for lid, pt, asset, off, h, op in B['tags']:
        w0, h0 = add_img(asset)
        lab_nodes.append({'id': f'b093-tag-{lid}', 'type': 'image', 'asset': asset, 'box': [0, 0, round(w0 * h / h0, 1), h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': list(off)}, 'tracks': {'opacity': op}, 'why': 'ink caption (no plate) anchored in the space'})
    for lid, asset, (cx, cy), h, op in B['screen']:
        w0, h0 = add_img(asset); w = round(w0 * h / h0, 1)
        lab_nodes.append({'id': f'b093-cap-{lid}', 'type': 'image', 'asset': asset, 'box': [round(cx - w / 2, 1), round(cy - h / 2, 1), w, h], 'origin': [0.5, 0.5],
                          'tracks': {'opacity': op}, 'why': 'screen-fixed ink caption above the space (no plate)'})
    film = {'id': 'b093-film', 'type': 'group', 'time': ['b093-in', 'b093-out'],
            'why': 'B093-B094d (PLN-P062 P082): store -> container on the same calculator; the ball bursts into a tree of categories; deeper = more directions; sketch caveat (one shared origin); rough pass',
            'children': [{'id': 'b093-bg', 'type': 'path', 'box': [0, 0, W, H], 'path': {'d': f'M0 0H{W}V{H}H0Z', 'fill': {'color': '#bcaf9b'}, 'strokes': []},
                          'why': 'same beige stage as B082-B087; starts 0.5 s before B093 under the previous layer so no bare-room frames'},
                         {'id': 'b093-world', 'type': 'space3d', 'space': SPACE, 'box': [0, 0, W, H], 'prims': B['prims'],
                          'why': 'phrase chain, result + ghosts, ball, trunks, branches, trees, rings, shared-origin copies'}] + lab_nodes}
    LAG = FILM_LAG
    cues = {'b093-in': ['v-B093', round(B['beat_start'] - 0.5 - VC['B093'] - LAG, 4)], 'b093-out': ['v-B094d', round(B['beat_end'] - VC['B094d'] - LAG, 4)]}
    for b in BEATS: cues[f'v-{b}'] = VC[b]; cues[f'f-{b}'] = [f'v-{b}', -LAG]
    cues.update(B['cues'])
    frag['nodes'] = {'in-film-b093': [film]}
    frag['spaces'] = {SPACE: {'camera': B['camera'], 'points': B['pts']}}
    frag['styles'] = styles(); frag['assets'] = assets; frag['cues'] = cues; frag['signals'] = B['sig']
    vis = {'B093': 'Phrase chain vessel + made + travel on + water (head-to-tail steps, chips) with its result arrow to boat; "travel on" goes on "different job", "store" comes on "store" and that one step turns, water rides along, the result swings to container (dashed ghost keeps boat). Pulses vessel, vessel, water, container.',
           'B094': '"text calculator" ink caption; on "Change what goes in" the input flips back to travel on (result to boat), pulse on the result arrow on "direction", on "changes" it flips to store again (container).',
           'B094a': 'Chain goes; the B082 ball returns (same dots); spokes grow on "give every arrow its length back"; on "bursts open" the ball goes and six long trunk arrows shoot out past it, first branches following.',
           'B094b': 'Six branch names on "categories"; camera to things people make; the other trunks dim; boats / houses / tools on "finer directions"; next directions grow from the tips on "tips lead on to others".',
           'B094c': 'Camera pushes in along boats; canoe / yacht / galleon; deeper levels branch out, denser at each level, on "the more directions".',
           'B094d': '"a sketch" caption; camera pulls back; rings + tag mark the local starting points (make tip, boats tip); on "A real model uses one" the origin gets a ring and dashed parallel copies of the make branches grow from it; caption "one shared origin".'}
    ost = {'B093': ['vessel', 'made', 'travel on', 'store', 'water', 'boat', 'container'], 'B094': ['text calculator', 'travel on', 'store', 'boat', 'container'],
           'B094a': [], 'B094b': ['things people make', 'nature', 'things people do', 'qualities', 'people', 'time & places', 'boats', 'houses', 'tools'],
           'B094c': ['boats', 'canoe', 'yacht', 'galleon'], 'B094d': ['a sketch', 'things people make', 'own starting point', 'one shared origin', 'canoe', 'yacht', 'galleon', 'boats']}
    for bt in frag['beats']:
        b = bt['id']
        bt['written']['on_screen_text'] = ost[b]; bt['written']['on_screen_text_note'] = 'chips / ink tags (images) anchored to space points or screen-fixed (J0192)'
        bt['visual']['notes'] = vis[b] + ' Rough pass (P082/J0192).'
        bt['visual']['layers'] = [{'layer': 'b093-film', 'why': vis[b]}]
    frag['stretch']['build'] = 'J0192 (P082) rough pass: gen plans/jobs/J0192-p082/gen_b093.py (+assets.py, words.json, onsets.json, params.json); start = clean concept-space stage (P081 joint to re-gen)'
    assert json.dumps(frag['audio_runs'], sort_keys=True) == audio_before
    FRAG.write_text(json.dumps(frag, indent=1, ensure_ascii=False) + '\n')
    root = json.loads(ROOT.read_text())
    ch = root['root']['children']; inc = {'$include': 'section-zero/b093-094d.json#/nodes/in-film-b093'}
    if inc not in ch:
        idx = next((i for i, c in enumerate(ch) if c == {'$include': 'section-zero/slates.json#/nodes/slates'}), len(ch))
        ch.insert(idx, inc)   # just under the slates layer (top), after every earlier stretch
    for key in ('spaces', 'styles'):
        lst = root.setdefault(key, {}).setdefault('$include', []); ref = f'section-zero/b093-094d.json#/{key}'
        if ref not in lst: lst.append(ref)
    ROOT.write_text(json.dumps(root, indent=1, ensure_ascii=False) + '\n')
    json.dump({'VC': VC, 'samples': [[s[0], R3(s[1]), R3(s[2])] for s in B['samples']]}, open(HERE / 'build_out.json', 'w'))
    print('ok', len(B['prims']), 'prims', len(lab_nodes), 'labels', 'cam keys', len(B['camera']['tracks']['eye']))

if __name__ == '__main__':
    main()
