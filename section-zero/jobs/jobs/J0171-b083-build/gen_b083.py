#!/usr/bin/env python3
"""J0171 / P079: build B083-B086a "language space" (rough pass) into the stretch fragment b083-086a.json.
Generator = data only: writes JSON (one space3d layer + anchored chips/tags, space s083, styles, cues, signals) and
one muse-polylines/1 data asset (glass sheets + idea halos); copies chip/tag images made by assets.py. Player stays generic.

Story (PLN-P062 B083-B086a, final_script.json):
  B083  continuity from B082d's last frame (same ball, three arrows, chips, same camera pose), the ball and the other
        words fall away, the English neighbourhood becomes a glass sheet holding boat (and house); on "same idea?" a
        second, empty sheet appears parallel behind it.
  B084  "English" ink on the first sheet, boat chip pulses; "Spanish" ink on the second sheet; a gold arrow draws to
        barco on the word; camera travels to where it lands.
  B085  camera orbits until both sheets read as parallel; soft idea halos at boat and barco on "vessel" / "both languages".
  B086  a teal step arrow draws from boat to barco across the gap (90 deg to both sheets) over "follow ... another".
  B086a "step" pulse, "translation" ink; the same step glides (keeping its direction) from boat->barco to house->casa;
        gold arrow + casa chip land on "casa".
Every key is on a voice cue v-<beat> (= placed clip start) + an offset measured on the Ravi take (words.json + waveform
onsets.json), so a time_insert / clone swap only moves the five v- cues.  Positions are illustrative (seeded/hand data).
"""
import json, math, pathlib, shutil, sys, os

HERE = pathlib.Path(__file__).resolve().parent
WT = pathlib.Path(os.environ.get('WT', str(HERE.parent.parent.parent / 'pipeline/jobs/J0171-b083/wt')))
SC = WT / 'system/scenes'
FRAG = SC / 'section-zero/b083-086a.json'
ROOT = SC / 'section-zero-b001-035.final.json'
ADIR_REL = 'assets/opening/muse/b083-086a'
ADIR = SC / ADIR_REL
ASRC = pathlib.Path(os.environ.get('ASRC', '/tmp/p079as'))
W, H = 1280, 720
SPACE = 's083'
FILM_LAG = 2.133333
PAR = json.loads(os.environ.get('P079PAR') or (HERE / 'params.json').read_text())
def PV(k, d): return PAR.get(k, d)

BEATS = ['B083', 'B084', 'B085', 'B086', 'B086a']
ON = json.loads((HERE / 'onsets.json').read_text())          # waveform onsets on the take (s from clip start)

def T(b, off): return [f'f-{b}', round(off, 3)]              # node/prim tracks: FILM clock
def TV(b, off): return [f'v-{b}', round(off, 3)]             # space camera/points: scene time

# ---------- vectors ----------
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

def load_b082():
    f = json.loads((SC / 'section-zero/b082a-082d.json').read_text())
    sp = f['spaces']['s082']; film = f['nodes']['in-film-b082a'][0]
    prims = {p['id']: p for p in film['children'][1]['prims']}
    labs = {n['id']: n for n in film['children'] if n.get('type') == 'image'}
    return f, sp, prims, labs

def build():
    f082, sp082, pr082, lab082 = load_b082()
    P0 = sp082['points']
    O = [0, 0, 0]
    boat, hb, house = P0['end-boat'], P0['end-houseboat'], P0['end-house']
    eye0, tgt0 = sp082['camera']['tracks']['eye'][-1][1], sp082['camera']['tracks']['target'][-1][1]
    eyem, tgtm = sp082['camera']['tracks']['eye'][-3][1], sp082['camera']['tracks']['target'][-3][1]
    dt_m = sp082['camera']['tracks']['eye'][-1][0] - sp082['camera']['tracks']['eye'][-3][0]
    vel_e = mul(sub(eye0, eyem), 1 / dt_m); vel_t = mul(sub(tgt0, tgtm), 1 / dt_m)
    # ---- English sheet = plane through O, boat, house (boat/houseboat/house lie on one great circle) ----
    u = norm(boat); v = norm(sub(house, mul(u, dot(house, u)))); nE = norm(cross(u, v))
    # Spanish sheet: the same sheet moved along its normal (parallel), on the side facing the start camera's right
    sgn = PV('sgn', 1 if dot(nE, Cam(eye0, tgt0).right) > 0 else -1)
    d = mul(nE, sgn * PV('gap', 0.62))
    Os = d; barco = add(boat, d); casa = add(house, d)
    def sheet(o):
        a0, a1, b0, b1 = -0.18, 1.22, -0.30, 0.80
        return [R3(add(o, add(mul(u, a), mul(v, b)))) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
    shE, shS = sheet(O), sheet(Os)
    pts = {'o': O, 'os': R3(Os), 'boat': R3(boat), 'hb': R3(hb), 'house': R3(house), 'barco': R3(barco), 'casa': R3(casa),
           'tagE': R3(add(O, add(mul(u, PV('tag_a', 0.55)), mul(v, PV('tag_b', -0.2))))), 'tagS': R3(add(Os, add(mul(u, PV('tag_a', 0.55)), mul(v, PV('tag_b', -0.2))))),
           'mid-step': R3(lerp(boat, barco, 0.5))}
    for i, q in enumerate(shE): pts[f'e{i}'] = q
    for i, q in enumerate(shS): pts[f's{i}'] = q
    # the step copy glides from (boat, barco) to (house, casa), keeping its direction
    g0, g1 = PV('glide', (2.15, 3.1))
    pts['cp-a'] = [[TV('B086a', g0), R3(boat)], [TV('B086a', g1), R3(house), 'standard']]
    pts['cp-b'] = [[TV('B086a', g0), R3(barco)], [TV('B086a', g1), R3(casa), 'standard']]
    pts['tr-tag'] = [[TV('B086a', g0), R3(lerp(boat, barco, 0.5))], [TV('B086a', g1), R3(lerp(boat, barco, 0.5))]]

    ob = lambda b, k: ON[f'{b}:{k}']
    prims, labels = [], []
    # ---------- continuity: B082d's last frame, then it falls away ----------
    ball = json.loads(json.dumps(pr082['ball'])); ball['id'] = 'b083-ball'
    ball['tracks'] = {'opacity': [[T('B083', -0.1), 0.35], [T('B083', 0.5), 0.35], [T('B083', 2.4), 0, 'standard']],
                      'lift': 0, 'reduce': 60}
    prims.append(ball)
    st_arrow = pr082['end-boat-arrow'].get('style', 'b082-arrow-direction')
    prims.append({'id': 'b083-boat-arrow', 'kind': 'arrow', 'from': 'o', 'to': 'boat', 'style': 'b083-arrow-direction',
                  'tracks': {'draw': 1}})
    prims.append({'id': 'b083-hb-arrow', 'kind': 'arrow', 'from': 'o', 'to': 'hb', 'style': 'b083-arrow-direction',
                  'tracks': {'draw': 1, 'opacity': [[T('B083', 2.5), 1], [T('B083', 3.2), 0, 'standard']]}})
    house_op = [[T('B083', 2.5), 1], [T('B083', 3.2), 0.28, 'standard'], [T('B086a', 1.55), 0.28], [T('B086a', 2.05), 1, 'standard']]
    prims.append({'id': 'b083-house-arrow', 'kind': 'arrow', 'from': 'o', 'to': 'house', 'style': 'b083-arrow-direction',
                  'tracks': {'draw': 1, 'opacity': house_op}})
    # ---------- glass sheets + idea halos (one polylineSet) ----------
    def halo(c, r=0.11, n=36):
        return [R3(add(c, add(mul(u, r * math.cos(2 * math.pi * i / n)), mul(v, r * 0.8 * math.sin(2 * math.pi * i / n))))) for i in range(n)]
    fills = {'sheetE': shE, 'sheetS': shS, 'haloB': halo(boat), 'haloS': halo(barco)}
    poly = {'format': 'muse-polylines/1', 'sets': {'glass': []}, 'fills': {'glass': fills}}
    sheetE_op = [[T('B083', 0.7), 0], [T('B083', 2.1), PV('glassE', 0.42), 'standard']]
    sheetS_op = [[T('B083', 4.0), 0], [T('B083', 4.9), 0.16, 'standard'], [T('B084', ob('B084', 'spanish') - 0.1), 0.16],
                 [T('B084', ob('B084', 'spanish') + 0.4), PV('glassS', 0.40), 'standard']]
    haloB_op = [[T('B085', ob('B085', 'vessel') - 0.1), 0], [T('B085', ob('B085', 'vessel') + 0.4), 0.45, 'standard'],
                [T('B085', ob('B085', 'both') - 0.05), 0.45], [T('B085', ob('B085', 'both') + 0.3), 0.8, 'standard'],
                [T('B086', 3.6), 0.8], [T('B086', 4.3), 0.3, 'standard']]
    haloS_op = [[T('B085', ob('B085', 'vessel') + 0.2), 0], [T('B085', ob('B085', 'vessel') + 0.7), 0.45, 'standard'],
                [T('B085', ob('B085', 'both') + 0.3), 0.45], [T('B085', ob('B085', 'both') + 0.65), 0.8, 'standard'],
                [T('B086', 3.6), 0.8], [T('B086', 4.3), 0.3, 'standard']]
    ops = {'sheetE': sheetE_op, 'sheetS': sheetS_op, 'haloB': haloB_op, 'haloS': haloS_op}
    cols = {'sheetE': ('#e9efe9', 8), 'sheetS': ('#efe7d2', 8), 'haloB': ('#fbf4dc', 18), 'haloS': ('#fbf4dc', 18)}
    glass_prims = []
    glass_prims.append({'id': 'b083-glass', 'kind': 'polylineSet', 'asset': 'b083-glass', 'set': 'glass',
                     'fills': {k: {'color': cols[k][0], 'glow': cols[k][1], 'tracks': {'opacity': ops[k]}} for k in fills}})
    for nm, op in (('E', sheetE_op), ('S', sheetS_op)):
        glass_prims.append({'id': f'b083-edge{nm}', 'kind': 'polyline', 'points': [f'{nm.lower()}{i}' for i in (0, 1, 2, 3, 0)],
                      'style': 'b083-glass-edge', 'tracks': {'opacity': op}})
    # ---------- Spanish arrows (gold) ----------
    bo = ob('B084', 'barco')
    prims.append({'id': 'b083-barco-arrow', 'kind': 'arrow', 'from': 'os', 'to': 'barco', 'style': 'b083-arrow-gold',
                  'tracks': {'draw': [[T('B084', bo - 0.42), 0], [T('B084', bo + 0.08), 1, 'decelerate']]}})
    prims.append({'id': 'b083-barco-dot', 'kind': 'points', 'names': ['barco'], 'mode': 'dots', 'dotPx': 7, 'fill': '#8a6414',
                  'ring': {'color': '#fbf4dc', 'width': 2}, 'widthMode': 'depth', 'kMin': .6, 'kMax': 1.6,
                  'tracks': {'opacity': [[T('B084', ob('B084', 'lands') - 0.15), 0], [T('B084', ob('B084', 'lands') + 0.2), 1, 'standard']]}})
    ca = ob('B086a', 'casa')
    prims.append({'id': 'b083-casa-arrow', 'kind': 'arrow', 'from': 'os', 'to': 'casa', 'style': 'b083-arrow-gold',
                  'tracks': {'draw': [[T('B086a', ca - 0.5), 0], [T('B086a', ca + 0.05), 1, 'decelerate']]}})
    # ---------- the translation step ----------
    fo, an = ob('B086', 'follow'), ob('B086', 'another')
    step_scale = {'base': 1, 'add': [{'signal': 'pulse-step-b086a', 'out': 'scale', 'gain': 1}]}
    prims.append({'id': 'b083-step', 'kind': 'arrow', 'from': 'boat', 'to': 'barco', 'style': 'b083-step', 'pivot': 'center',
                  'tracks': {'draw': [[T('B086', fo - 0.05), 0], [T('B086', an + 0.05), 1, ['bezier', 0.3, 0.0, 0.3, 1.0]]],
                             'scale': step_scale}})
    prims.append({'id': 'b083-right', 'kind': 'rightAngle', 'at': 'boat', 'axes': [R3(norm(d)), R3(mul(u, -1))], 'size': 0.07,
                  'style': 'b083-right', 'tracks': {'opacity': [[T('B086', an + 0.1), 0], [T('B086', an + 0.5), 0.9, 'standard'],
                                                                 [T('B086a', g0 - 0.2), 0.9], [T('B086a', g0 + 0.2), 0.35, 'standard']]}})
    prims.append({'id': 'b083-step-copy', 'kind': 'arrow', 'from': 'cp-a', 'to': 'cp-b', 'style': 'b083-step',
                  'tracks': {'opacity': [[T('B086a', g0 - 0.15), 0], [T('B086a', g0), 1, 'standard']]}})
    # ---------- chips + tags ----------
    def L082(key):
        n = lab082[key]; return n['asset'], tuple(n['anchor']['offset']), n['box'][3]
    a_b, off_b, h_b = L082('b082-lab-end-boat'); a_hb, off_hb, h_hb = L082('b082-lab-end-houseboat'); a_h, off_h, h_h = L082('b082-lab-end-house')
    pb = ob('B083', 'boat')
    boat_scale = {'base': 1, 'add': [{'signal': 'pulse-boat-b083', 'out': 'scale', 'gain': 1}, {'signal': 'pulse-boat-b084', 'out': 'scale', 'gain': 1}]}
    labels.append(('boat', 'boat', 'J0171-chip-boat', off_b, h_b, [[T('B083', -0.1), 1]], boat_scale, True))
    labels.append(('houseboat', 'hb', 'chip-houseboat', off_hb, h_hb, [[T('B083', 2.5), 1], [T('B083', 3.0), 0, 'standard']], None, True))
    house_chip_op = [[T('B083', 2.5), 1], [T('B083', 3.0), 0, 'standard'], [T('B086a', 1.6), 0], [T('B086a', 2.0), 1, 'standard']]
    house_scale = {'base': 1, 'add': [{'signal': 'pulse-house-b086a', 'out': 'scale', 'gain': 1}]}
    labels.append(('house', 'house', 'J0171-chip-house', tuple(PV('off_house', off_h)), h_h, house_chip_op, house_scale, True))
    labels.append(('barco', 'barco', 'J0171-chip-barco', tuple(PV('off_barco', (96, 40))), 66,
                   [[T('B084', bo - 0.15), 0], [T('B084', bo + 0.15), 1, 'standard']], None, True))
    labels.append(('casa', 'casa', 'J0171-chip-casa', tuple(PV('off_casa', (0, -42))), 66,
                   [[T('B086a', ca - 0.12), 0], [T('B086a', ca + 0.18), 1, 'standard']], None, True))
    en, sp = ob('B084', 'english'), ob('B084', 'spanish')
    tags = [('english', 'tagE', 'J0171-tag-english', (0, 0), 64, [[T('B084', en + 0.05), 0], [T('B084', en + 0.4), 1, 'standard'], [T('B086a', -0.25), 1], [T('B086a', 0.35), 0, 'standard']]),
            ('spanish', 'tagS', 'J0171-tag-spanish', (0, 0), 64, [[T('B084', sp + 0.05), 0], [T('B084', sp + 0.4), 1, 'standard'], [T('B086a', -0.25), 1], [T('B086a', 0.35), 0, 'standard']]),
            ('translation', 'tr-tag', 'J0171-tag-translation', tuple(PV('off_tr', (0, -46))), 64,
             [[T('B086a', ob('B086a', 'translation') - 0.1), 0], [T('B086a', ob('B086a', 'translation') + 0.25), 1, 'standard'],
              [T('B086a', g0 - 0.2), 1], [T('B086a', g0 + 0.1), 0, 'standard'], [T('B086a', g1 + 0.1), 0], [T('B086a', g1 + 0.45), 1, 'standard']])]
    return dict(glass=glass_prims, prims=prims, labels=labels, tags=tags, pts=pts, poly=poly, d=d, u=u, v=v, nE=nE, boat=boat, barco=barco,
                house=house, casa=casa, hb=hb, eye0=eye0, tgt0=tgt0, vel_e=vel_e, vel_t=vel_t, f082=f082, sp082=sp082)

def camera(B, VC):
    boat, barco, house, casa, u, v, nE, d = B['boat'], B['barco'], B['house'], B['casa'], B['u'], B['v'], B['nE'], B['d']
    dn = norm(d)
    cE = mul(add(boat, house), 0.5)
    cE = lerp([0, 0, 0], cE, 0.75)
    side = norm(cross(dn, [0, 0, 1])) if abs(dn[2]) < 0.9 else u
    def look(center, from_dir, dist):
        return add(center, mul(norm(from_dir), dist)), center
    # 1. on the English sheet: mostly from in front of it (the side away from the Spanish sheet), slightly above
    d0 = norm(sub(B['eye0'], cE))
    e1, t1 = look(cE, lerp(norm(add(mul(dn, -1.0), add(mul(u, -0.35), [0, 0, 0.35]))), d0, PV('w1', 0.4)), PV('dist1', 2.35))
    # 2. question: lean out so the second sheet behind shows
    mid = add(cE, mul(d, 0.5))
    d3 = norm(add(mul(dn, -0.55), add(mul(u, 1.0), [0, 0, 0.35])))
    e2, t2 = look(mid, lerp(norm(add(mul(dn, -1.0), add(mul(u, -0.9), [0, 0, 0.45]))), d3, PV('w2', 0.35)), PV('dist2', 2.7))
    # 3. both sheets, oblique, centred between boat and barco
    mb = mul(add(boat, barco), 0.5)
    e3, t3 = look(lerp(mid, mb, 0.5), add(mul(dn, -0.55), add(mul(u, 1.0), [0, 0, 0.35])), PV('dist3', 2.4))
    e4, t4 = look(mb, add(mul(dn, -0.25), add(mul(u, 1.0), [0, 0, 0.30])), PV('dist4', 2.0))
    # 5. orbit: side-on view along the sheets' plane so the gap (and the step's right angle) reads
    e5, t5 = look(mb, add(mul(v, PV('v5', -0.25)), add(mul(u, PV('u5', 1.0)), add(mul(dn, PV('dn5', 0.55)), [0, 0, 0.25]))), PV('dist5', 1.9))
    e6, t6 = look(mb, add(mul(v, PV('v6', -0.45)), add(mul(u, PV('u6', 1.0)), add(mul(dn, PV('dn6', 0.6)), [0, 0, 0.30]))), PV('dist6', 1.75))
    mh = lerp(mul(add(add(boat, barco), add(house, casa)), 0.25), mul(d, 0.5), PV('mh_o', 0.25))
    mb = lerp(mb, mul(d, 0.5), PV('mb_o', 0.2))
    e7, t7 = look(mh, add(mul(v, PV('v7', -0.30)), add(mul(u, PV('u7', 1.0)), add(mul(dn, PV('dn7', 0.6)), [0, 0, 0.30]))), PV('dist7', 2.25))
    e8, t8 = look(mh, add(mul(v, PV('v8', -0.22)), add(mul(u, PV('u8', 1.0)), add(mul(dn, PV('dn8', 0.65)), [0, 0, 0.32]))), PV('dist8', 2.15))
    keys = [(VC['B083'] - 0.1, B['eye0'], B['tgt0']), (VC['B083'] + PV('k1', 2.6), e1, t1), (VC['B083'] + PV('k2', 5.2), e2, t2),
            (VC['B084'] + PV('k3', 2.4), e3, t3), (VC['B084'] + 5.9, e4, t4), (VC['B085'] + 3.4, e5, t5),
            (VC['B086'] + 3.0, e6, t6), (VC['B086a'] + 3.2, e7, t7), (VC['B086a'] + 5.95, e8, t8)]
    return keys

def spline(keys, v0e, v0t, hz=8):
    def tan(i, comp):
        if i == 0: return v0e if comp == 1 else v0t
        if i == len(keys) - 1:
            return mul(sub(keys[i][comp], keys[i - 1][comp]), 0.35 / (keys[i][0] - keys[i - 1][0]))
        return mul(sub(keys[i + 1][comp], keys[i - 1][comp]), 1 / (keys[i + 1][0] - keys[i - 1][0]))
    t0s, t1s = keys[0][0], keys[-1][0]; n = int((t1s - t0s) * hz) + 1
    out_e, out_t = [], []
    for s in range(n + 1):
        tt = t0s + (t1s - t0s) * s / n
        i = max(k for k in range(len(keys) - 1) if keys[k][0] <= tt + 1e-9) if tt < t1s else len(keys) - 2
        ta, tb = keys[i][0], keys[i + 1][0]; h = tb - ta; uu = (tt - ta) / h
        h00, h10, h01, h11 = 2*uu**3 - 3*uu**2 + 1, uu**3 - 2*uu**2 + uu, -2*uu**3 + 3*uu**2, uu**3 - uu**2
        vals = []
        for comp in (1, 2):
            p0, p1 = keys[i][comp], keys[i + 1][comp]; m0, m1 = tan(i, comp), tan(i + 1, comp)
            vals.append([h00 * p0[k] + h10 * h * m0[k] + h01 * p1[k] + h11 * h * m1[k] for k in range(3)])
        out_e.append((tt, vals[0])); out_t.append((tt, vals[1]))
    return out_e, out_t

def styles():
    return {
        'b083-arrow-direction': {'strokes': [{'color': '#5f3e16', 'width': 6, 'cap': 'butt'}, {'color': '#a67e4c', 'width': 1.6, 'dy': -0.9}],
                                 'head': {'shape': 'triangle', 'length': 16, 'width': 13, 'fill': '#7a542c', 'stroke': {'color': '#5f3e16', 'width': 1}}},
        'b083-arrow-gold': {'strokes': [{'color': '#7a5410', 'width': 6, 'cap': 'butt'}, {'color': '#d8b25a', 'width': 1.6, 'dy': -0.9}],
                            'head': {'shape': 'triangle', 'length': 16, 'width': 13, 'fill': '#946a1c', 'stroke': {'color': '#7a5410', 'width': 1}}},
        'b083-step': {'strokes': [{'color': '#e9e2cc', 'width': 10, 'cap': 'round', 'opacity': .5, 'blur': 3},
                                  {'color': '#1f5458', 'width': 5, 'cap': 'butt'}],
                      'head': {'shape': 'triangle', 'length': 18, 'width': 15, 'fill': '#1f5458', 'stroke': {'color': '#1f5458', 'width': 1}}},
        'b083-glass-edge': {'strokes': [{'color': '#f6f2e6', 'width': 2.4, 'cap': 'round', 'opacity': .9},
                                        {'color': '#6b6a5c', 'width': 1.1, 'dy': 1.4, 'opacity': .8}]},
        'b083-right': {'strokes': [{'color': '#1f5458', 'width': 2}]},
        'b083-leader': {'strokes': [{'color': '#585442', 'width': 1.5, 'dash': '6 4'}]},
    }

def main():
    B = build()
    frag = json.loads(FRAG.read_text())
    VC = {}
    for r in frag['audio_runs']['voice-b083-086a']:
        VC[r['id'].replace('voice-b', 'B').replace('B086A', 'B086a')] = r['time'][0]
    VC = {('B' + k[1:]): v for k, v in VC.items()}
    assert set(VC) == set(BEATS), VC
    keys = camera(B, VC)
    ke, kt = spline(keys, B['vel_e'], B['vel_t'])
    # camera keys on the v-B083 cue (scene time) so a time_insert before B083 moves them with the cue
    eye_k = [[TV('B083', round(t - VC['B083'], 4)), R3(e), 'linear'] for t, e in ke]
    tgt_k = [[TV('B083', round(t - VC['B083'], 4)), R3(e), 'linear'] for t, e in kt]
    # NB: keys after B084 are referenced to v-B083 too: if a beat in this stretch is retimed, re-run this generator.
    camera_spec = {'mode': 'lookat', 'fovY': 40, 'tracks': {'eye': eye_k, 'target': tgt_k}}
    ADIR.mkdir(parents=True, exist_ok=True)
    (ADIR / 'J0171-b083-glass.json').write_text(json.dumps(B['poly']))
    assets = {k: v for k, v in frag.get('assets', {}).items() if k.startswith('ravi-')}
    assets['b083-glass'] = {'src': f'{ADIR_REL}/J0171-b083-glass.json', 'why': 'glass language sheets + idea halos (muse-polylines/1, J0171)'}
    from PIL import Image
    lab_nodes, lprims = [], []
    def add_img(key):
        if key == 'chip-houseboat': return Image.open(SC / 'assets/opening/muse/final/chip-houseboat.webp').size
        shutil.copyfile(ASRC / f'{key}.webp', ADIR / f'{key}.webp')
        assets[key] = {'src': f'{ADIR_REL}/{key}.webp', 'why': 'word chip / ink tag for B083-B086a (J0171 assets.py: B031 chip plate, ink tags no plate)'}
        return Image.open(ADIR / f'{key}.webp').size
    for lid, pt, asset, (ox, oy), h, op, scale, leader in B['labels']:
        w0, h0 = add_img(asset); w = round(w0 * h / h0, 1); nid = f'b083-lab-{lid}'
        tr = {'opacity': op}
        if scale: tr['scale'] = scale
        lab_nodes.append({'id': nid, 'type': 'image', 'asset': asset, 'box': [0, 0, w, h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': [ox, oy]}, 'tracks': tr,
                          'why': 'word chip on a dashed leader beside its arrow tip'})
        if leader:
            fx = 0.5 - 0.5 * math.copysign(1, ox) * (abs(ox) > abs(oy)); fy = 0.5 - 0.5 * math.copysign(1, oy) * (abs(oy) >= abs(ox))
            lprims.append({'id': f'{nid}-ld', 'kind': 'leader', 'from': pt, 'to': {'node': nid, 'attach': [fx, fy]}, 'style': 'b083-leader',
                           'tracks': {'opacity': op}})
    for lid, pt, asset, off, h, op in B['tags']:
        w0, h0 = add_img(asset)
        lab_nodes.append({'id': f'b083-tag-{lid}', 'type': 'image', 'asset': asset, 'box': [0, 0, round(w0 * h / h0, 1), h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': list(off)}, 'tracks': {'opacity': op},
                          'why': 'ink caption (no plate): names the language sheet / the step'})
    film = {'id': 'b083-film', 'type': 'group', 'time': ['b083-in', 'b083-out'],
            'why': 'B083-B086a language space (PLN-P062 P079): glass sheets English/Spanish, boat->barco, translation step, house->casa; rough pass',
            'children': [{'id': 'b083-bg', 'type': 'path', 'box': [0, 0, W, H],
                          'path': {'d': f'M0 0H{W}V{H}H0Z', 'fill': {'color': '#bcaf9b'}, 'strokes': []},
                          'why': 'same beige stage as B082a-d: the first frame matches B082d\'s last frame (continuity, no cut)'},
                         {'id': 'b083-glass-layer', 'type': 'space3d', 'space': SPACE, 'box': [0, 0, W, H], 'prims': B['glass'],
                          'why': 'glass sheets + idea halos on their own canvas BEHIND the arrows, so arrows and chips are never washed by the glass'},
                         {'id': 'b083-world', 'type': 'space3d', 'space': SPACE, 'box': [0, 0, W, H], 'prims': B['prims'] + lprims,
                          'why': 'ball (fading), arrows, glass sheets, step arrows, leaders'}] + lab_nodes}
    beat_end = frag['beats'][-1]['end']
    cues = {'b083-in': ['v-B083', round(-0.1 - FILM_LAG, 4)], 'b083-out': ['v-B086a', round(beat_end - VC['B086a'] - FILM_LAG, 4)]}
    for b in BEATS: cues[f'v-{b}'] = VC[b]; cues[f'f-{b}'] = [f'v-{b}', -FILM_LAG]
    # pulses: peak ~20 ms before the waveform onset of the stressed syllable (attack 0.12): at = onset - 0.14 (scene time)
    sig = {}
    def pulse(name, b, word, mention):
        cues[f'say-{name}'] = [f'v-{b}', round(ON[f'{b}:{word}'], 3)]
        sig[f'pulse-{name}'] = {'type': 'pulse', 'at': [f'v-{b}', round(ON[f'{b}:{word}'] - 0.14, 3)], 'amount': 0.1, 'attack': 0.12,
                                'release': 0.25, 'mention': mention}
    pulse('boat-b083', 'B083', 'boat', 'B083 "boat"'); pulse('boat-b084', 'B084', 'boat', 'B084 "boat"')
    pulse('step-b086a', 'B086a', 'step', 'B086a "step"'); pulse('house-b086a', 'B086a', 'house', 'B086a "house"')
    frag['nodes'] = {'in-film-b083': [film]}
    frag['spaces'] = {SPACE: {'camera': camera_spec, 'points': B['pts']}}
    frag['styles'] = styles(); frag['assets'] = assets; frag['cues'] = cues; frag['signals'] = sig
    vis = {'B083': 'Continues B082d\'s last frame; ball, houseboat and house fall away; the English neighbourhood becomes a glass sheet holding boat; on "same idea?" an empty parallel sheet appears.',
           'B084': '"English" ink on the sheet, boat chip pulses; "Spanish" ink on the second sheet; gold arrow draws to barco on the word; dot where it lands.',
           'B085': 'Camera orbits so both sheets read parallel; soft halos at boat and barco on "vessel" / "both languages".',
           'B086': 'Teal step arrow draws from boat to barco across the gap over "follow ... another"; right-angle mark: the step is 90 deg to both sheets.',
           'B086a': '"step" pulse, "translation" ink; the same step glides from boat->barco to house->casa; gold arrow + casa chip land on "casa".'}
    ost = {'B083': ['boat', 'houseboat', 'house'], 'B084': ['English', 'boat', 'Spanish', 'barco'], 'B085': ['boat', 'barco'],
           'B086': ['boat', 'barco'], 'B086a': ['translation', 'house', 'casa']}
    for bt in frag['beats']:
        b = bt['id']
        bt['written']['on_screen_text'] = ost[b]; bt['written']['on_screen_text_note'] = 'chips/ink tags (images) anchored to space points (J0171)'
        bt['visual']['notes'] = vis[b] + ' Rough pass (P079/J0171).'
        bt['visual']['layers'] = [{'layer': 'b083-film', 'why': vis[b]}]
    frag['stretch']['build'] = 'J0171 (P079) rough pass: gen plans/jobs/J0171-b083-build/gen_b083.py (+assets.py, words.json, onsets.json)'
    FRAG.write_text(json.dumps(frag, indent=1, ensure_ascii=False) + '\n')
    root = json.loads(ROOT.read_text())
    ch = root['root']['children']; inc = {'$include': 'section-zero/b083-086a.json#/nodes/in-film-b083'}
    if inc not in ch:
        idx = next((i for i, c in enumerate(ch) if c == {'$include': 'section-zero/b082a-082d.json#/nodes/in-film-b082a'}), len(ch) - 1)
        ch.insert(idx + 1, inc)
    for key in ('spaces', 'styles'):
        lst = root.setdefault(key, {}).setdefault('$include', []); ref = f'section-zero/b083-086a.json#/{key}'
        if ref not in lst: lst.append(ref)
    ROOT.write_text(json.dumps(root, indent=1, ensure_ascii=False) + '\n')
    json.dump({'keys': [[k[0], R3(k[1]), R3(k[2])] for k in keys], 'VC': VC, 'pts': {k: v for k, v in B['pts'].items() if not isinstance(v[0], list)}},
              open(HERE / 'build_out.json', 'w'), indent=1)
    print('ok', len(film['children'][1]['prims']), 'prims', len(lab_nodes), 'labels', 'cam keys', len(eye_k))

if __name__ == '__main__':
    main()
