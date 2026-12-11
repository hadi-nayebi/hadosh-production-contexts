#!/usr/bin/env python3
"""J0100 / P070: rough build of B041-B045 (houseboat & cutter pair, [Size, History, Speed] tag, home, three moves)
into the stretch fragment b041-045.json. Plan: plans/B041-045.md v3 (§0 overrides), PLN-P062 §2.
Generator = data only: writes JSON (fragment nodes, space, styles, cues, signals, audio, assets) and copies images.
The player stays generic. World points = assets-intake/workshop/world.json (read as data, minus its origin).
Every key sits on a voice cue v-B041..v-B045 (+ offset from the measured Ravi take's word onsets), so P068's retime
is 5 numbers. Stage is this fragment's own (b036-040 owns the shared stage; P069 not merged at build time)."""
import json, math, pathlib, shutil
from PIL import Image

JOB = pathlib.Path(__file__).resolve().parent
WT = JOB / 'wt'
SC = WT / 'system/scenes'
FRAG = SC / 'section-zero/b041-045.json'
ROOT = SC / 'section-zero-b001-035.final.json'
INTAKE = pathlib.Path.home() / 'workspace/section-zero/assets-intake'
RAVI = pathlib.Path.home() / 'workspace/section-zero/polish/plans/jobs/J0084-voice-ravi-full/wav'
ADIR_REL = 'assets/opening/muse/b041-045'
ADIR = SC / ADIR_REL
VDIR_REL = 'assets/audio/voice/placeholder-ravi'   # same path/bytes as P064 (muse/sz-voice-ravi-full)
W, H = 1280, 720
SPACE = 's041'

# ---- measured Ravi takes (P064 J0084 MANIFEST) + word onsets (faster-whisper base.en, words.json; ~0.1 s early) ----
TAKE = {'B041': 2.960, 'B042': 2.440, 'B043': 6.759, 'B044': 3.401, 'B045': 6.310}
HEADTAIL = {'B041': (0.115, 0.305), 'B042': (0.366, 0.368), 'B043': (0.189, 0.269), 'B044': (0.189, 0.118), 'B045': (0.185, 0.429)}  # MANIFEST
SILENCE = {'B041': 0.85, 'B042': 0.70, 'B043': 0.70, 'B044': 0.70}   # heard silence between lines (V-F 0.4-1.0 s); 0.85 after B041 = search hold (measured 1.04 s at 0.95)
NXT = {'B041': 'B042', 'B042': 'B043', 'B043': 'B044', 'B044': 'B045'}
GAPS = {b: round(SILENCE[b] - HEADTAIL[b][1] - HEADTAIL[NXT[b]][0], 3) for b in SILENCE}   # clip-to-clip gaps
S0 = 271.645                     # B041 start in the P066 timeline
STRETCH_END = 297.0              # B046 start in the P066 timeline
VC = {}; t = S0 + 0.30
for b in ('B041', 'B042', 'B043', 'B044', 'B045'):
    VC[b] = round(t, 3); t += TAKE[b] + GAPS.get(b, 0)
FILM_OFF = 2.133   # root film clock: film-local = scene - 2.133 after B007; nodes/cues/signals/space run film-local, audio runs scene time
VL = {b: round(v - FILM_OFF, 3) for b, v in VC.items()}
L0, L1 = round(S0 - FILM_OFF, 3), round(STRETCH_END - FILM_OFF, 3)
A, B, C, D, E = (f'v-{b}' for b in VC)
def T(cue, off): return [cue, round(off, 3)]
WORD = json.loads((JOB / 'words.json').read_text())
def onset(b, word, n=1):
    k = 0
    for w, s, e in WORD[f'ravi:{b}']:
        if w.strip('.,?!').lower() == word:
            k += 1
            if k == n: return s
    raise KeyError(word)
LEAD = 0.07   # whisper runs ~0.1 s early vs the waveform; at = waveform onset - 0.17  ->  whisper onset - 0.07

# ---- world ----
WJ = json.loads((INTAKE / 'workshop/world.json').read_text())
O = WJ['origin']
PTS = {k: [round(v[i] - O[i], 5) for i in range(3)] for k, v in WJ['points'].items()}
PAIR = ('houseboat', 'cutter')
OTHERS = [k for k in PTS if k not in PAIR]

def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, k): return [x * k for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)); return [x / l for x in a]
def lerp(a, b, u): return [a[i] + (b[i] - a[i]) * u for i in range(3)]
def R3(v): return [round(x, 5) for x in v]

def orbit_proj(az, el, dist, tgt, fov=40):
    a, e = math.radians(az), math.radians(el)
    eye = add(tgt, mul([math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)], dist))
    view = norm(sub(tgt, eye)); right = norm(cross(view, [0, 0, 1])); up = cross(right, view)
    f = (H / 2) / math.tan(math.radians(fov) / 2)
    def p(P):
        v = sub(P, eye); d = dot(v, view); return (W / 2 + f * dot(v, right) / d, H / 2 - f * dot(v, up) / d)
    return p

HB = PTS['houseboat']
TGT_WIDE = [0.3, -0.4, -0.1]
TGT_PAIR = add(mul(HB, 0.95), [0.0, 0.0, -0.12])
# camera poses (azimuth, elevation, distance, target) on cue times; one continuous Catmull-Rom path, sampled at 8 Hz
POSES = [((None, L0), -66, 15, 5.3, TGT_WIDE), ((A, 3.5), -60, 14, 4.9, TGT_WIDE),
         ((C, 0.2), -57, 14.5, 4.0, lerp(TGT_WIDE, TGT_PAIR, 0.6)), ((C, 3.6), -55, 15, 3.5, TGT_PAIR),
         ((D, 1.2), -53, 16, 3.45, TGT_PAIR), ((E, 3.2), -50, 17, 3.6, TGT_PAIR), ((None, L1 + 0.4), -48, 18, 3.65, TGT_PAIR)]
def abs_t(ct): return ct[1] if ct[0] is None else VL[ct[0][2:]] + ct[1]

def camera_track():
    keys = [(abs_t(p[0]), [p[1], p[2], math.log(p[3])] + p[4]) for p in POSES]
    def tan(i):
        if i == 0 or i == len(keys) - 1:
            j0, j1 = (0, 1) if i == 0 else (i - 1, i)
            return [(keys[j1][1][d] - keys[j0][1][d]) * 0.35 / (keys[j1][0] - keys[j0][0]) for d in range(6)]
        return [(keys[i+1][1][d] - keys[i-1][1][d]) / (keys[i+1][0] - keys[i-1][0]) for d in range(6)]
    out = {'azimuth': [], 'elevation': [], 'distance': [], 'target': []}
    t0, t1 = keys[0][0], keys[-1][0]; n = int((t1 - t0) * 8) + 1
    for s in range(n + 1):
        tt = t0 + (t1 - t0) * s / n
        i = max(k for k in range(len(keys) - 1) if keys[k][0] <= tt + 1e-9) if tt < t1 else len(keys) - 2
        ta, tb = keys[i][0], keys[i+1][0]; h = tb - ta; u = (tt - ta) / h
        h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
        m0, m1 = tan(i), tan(i + 1)
        v = [h00 * keys[i][1][d] + h10 * h * m0[d] + h01 * keys[i+1][1][d] + h11 * h * m1[d] for d in range(6)]
        tt = round(tt, 4)
        out['azimuth'].append([tt, round(v[0], 4), 'linear']); out['elevation'].append([tt, round(v[1], 4), 'linear'])
        out['distance'].append([tt, round(math.exp(v[2]), 4), 'linear']); out['target'].append([tt, R3(v[3:6]), 'linear'])
    return {'mode': 'orbit', 'fovY': 40, 'near': 0.05, 'tracks': out}

# ---- B045 moves: pick signs through OUR camera at the B045 pose (plan §0.4) ----
p45 = orbit_proj(-50, 17, 3.6, TGT_PAIR)
def scr(dv):
    a, b = p45(HB), p45(add(HB, dv)); return (b[0] - a[0], b[1] - a[1])
best = None
for sx in (1, -1):
    for sy in (1, -1):
        v1, v2, v3 = scr([0.6 * sx, 0, 0]), scr([0, 0.5 * sy, 0]), scr([0, 0, 0.5])
        L = [math.hypot(*v) for v in (v1, v2, v3)]
        ang = math.degrees(math.acos((v1[0]*v2[0] + v1[1]*v2[1]) / (L[0] * L[1])))
        ok = L[0] >= 55 and L[1] >= 55 and L[2] >= 60 and ang >= 120
        # keep the moved houseboat inside the frame: prefer moves that point away from the nearest frame edge
        tip = p45(HB); ends = [(tip[0] + v[0], tip[1] + v[1]) for v in (v1, v2, v3)]
        edge = min(min(e[0], W - e[0], e[1] - 110, H - e[1]) for e in ends)    # 110 px = room for the tag at the top
        cand = (ok and edge > 40, edge, ang, sx, sy, [round(x) for x in L])
        if best is None or cand[:2] > best[:2]: best = cand
OK45, _, ANG45, SX, SY, LEN45 = best
assert OK45, best
DX, DY, DZ = [0.6 * SX, 0, 0], [0, 0.5 * SY, 0], [0, 0, 0.5]

def styles():
    ray = {'strokes': [{'color': '#efe6cf', 'width': 5.2, 'cap': 'round', 'opacity': .55, 'blur': 1.5},
                       {'color': '#604e2d', 'width': 2.8, 'cap': 'butt'}],
           'head': {'shape': 'triangle', 'length': 12, 'width': 9, 'fill': '#584424', 'stroke': {'color': '#efe6cf', 'width': 1}},
           'widthMode': 'depth', 'kMin': .6, 'kMax': 1.6}
    def shaft(core, edge):
        return {'strokes': [{'color': edge, 'width': 8.5, 'cap': 'butt'}, {'color': core, 'width': 5.5, 'cap': 'butt'}],
                'head': {'shape': 'triangle', 'length': 18, 'width': 15, 'fill': core, 'stroke': {'color': edge, 'width': 1.5}},
                'widthMode': 'depth', 'kMin': .6, 'kMax': 1.7}
    return {'b041-ray': ray,
            'b041-shaft-houseboat': shaft('#1B443C', '#B5CCB2'),     # plan §0.6
            'b041-shaft-cutter': shaft('#BBD180', '#1B443C'),
            'b041-ghost': {'strokes': [{'color': '#1B443C', 'width': 3, 'dash': '7 6', 'opacity': .6}], 'widthMode': 'depth', 'kMin': .6, 'kMax': 1.6},
            'b041-guide': {'strokes': [{'color': '#efe6cf', 'width': 4.5, 'opacity': .6, 'cap': 'round'},
                                       {'color': '#2d2a20', 'width': 2.2, 'dash': '8 6'}],
                           'head': {'shape': 'open', 'length': 12, 'width': 10, 'stroke': {'color': '#2d2a20', 'width': 2.2}}},
            'b041-grid': {'strokes': [{'color': '#4a4232', 'width': 1.2, 'opacity': .35}]},
            'b041-axis': {'strokes': [{'color': '#3c3426', 'width': 1.8, 'opacity': .55}]},
            'b041-leader': {'strokes': [{'color': '#3c3426', 'width': 1.5, 'dash': '5 4', 'opacity': .8}]}}

def pulse(sid, cue, off, mention):
    return sid, {'type': 'pulse', 'at': sid.replace('pulse-', 'say-'), 'amount': 0.10, 'attack': 0.15, 'release': 0.20,
                 'mention': mention}, (sid.replace('pulse-', 'say-'), T(cue, off))

def build():
    prims, nodes_front, nodes_back = [], [], []
    pts = {k: v for k, v in PTS.items() if k != 'houseboat'}
    pts['o'] = [0, 0, 0]; pts['hb0'] = HB
    # houseboat tip: rest, then three moves (0.55 s standard, ending 0.2 s before the slot pulse) and returns (0.5 s)
    sigs, cues = {}, {}
    def say(b, w, n=1): return onset(b, w, n) - LEAD
    at_size, at_hist, at_speed = say('B045', 'size'), say('B045', 'history'), say('B045', 'speed')
    clause_end = {'size': onset('B045', 'changes', 1) + 0.30, 'history': onset('B045', 'history') + 0.32,
                  'speed': onset('B045', 'changes', 3) + 0.38}
    mv = []
    for nm, at, dv in (('size', at_size, DX), ('history', at_hist, DY), ('speed', at_speed, DZ)):
        e1 = at - 0.2; s1 = e1 - 0.72
        mv.append([nm, s1, e1, None, None, dv])
    for i, m in enumerate(mv):   # returns: 0.72 s eased (peak <= 12 px/frame); the last one waits for its clause to end
        if i < len(mv) - 1: m[3] = round(m[2] + 0.30, 3); m[4] = round(min(m[3] + 0.72, mv[i + 1][1] - 0.10), 3)
        else: m[3] = round(max(clause_end[m[0]], m[2] + 0.35), 3); m[4] = round(m[3] + 0.72, 3)
    mv = [tuple(m) for m in mv]
    for nm, s1, e1, r0, r1, dv in mv:
        pass
    hbk = [[T(E, 0.0), R3(HB)]]
    for nm, s1, e1, r0, r1, dv in mv:
        hbk += [[T(E, s1), R3(HB)], [T(E, e1), R3(add(HB, dv)), 'smooth'], [T(E, r0), R3(add(HB, dv))], [T(E, r1), R3(HB), 'smooth']]
    pts['houseboat'] = hbk
    for nm, s1, e1, r0, r1, dv in mv: pts[f'g-{nm}'] = R3(add(HB, dv))

    # stage: grid on the map plane z=0 + faint axes (no axis words: the tag names the axes)
    prims.append({'id': 'axes', 'kind': 'frame', 'at': 'o', 'axes': [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 'length': 0.7, 'style': 'b041-axis'})
    dim = [[T(B, -0.1), 1], [T(B, 0.5), 0.35, 'standard']]
    for k in OTHERS:
        prims.append({'id': f'ray-{k}', 'kind': 'arrow', 'from': 'o', 'to': k, 'style': 'b041-ray', 'tracks': {'opacity': dim}})
    # B045: ghost of the houseboat arrow at rest + one dashed guide per move
    prims.append({'id': 'ghost-houseboat', 'kind': 'line', 'from': 'o', 'to': 'hb0', 'style': 'b041-ghost',
                  'tracks': {'opacity': [[T(E, mv[0][1] - 0.05), 0], [T(E, mv[0][1] + 0.25), 1, 'standard'], [T(E, mv[2][4] + 0.1), 1], [T(E, mv[2][4] + 0.5), 0, 'standard']]}})
    prims.append({'id': 'ghost-tip', 'kind': 'dots', 'names': ['hb0'], 'dotPx': 6, 'fill': '#B5CCB2', 'ring': {'color': '#1B443C', 'width': 2},
                  'tracks': {'opacity': [[T(E, mv[0][1] - 0.05), 0], [T(E, mv[0][1] + 0.25), 1, 'standard'], [T(E, mv[2][4] + 0.1), 1], [T(E, mv[2][4] + 0.5), 0, 'standard']]}})
    for nm, s1, e1, r0, r1, dv in mv:
        prims.append({'id': f'guide-{nm}', 'kind': 'arrow', 'from': 'hb0', 'to': f'g-{nm}', 'style': 'b041-guide',
                      'tracks': {'draw': [[T(E, s1), 0], [T(E, e1), 1, 'smooth']],
                                 'opacity': [[T(E, s1), 0], [T(E, s1 + 0.15), 1, 'standard'], [T(E, r1), 1], [T(E, r1 + 0.35), 0, 'standard']]}})
    prims.append({'id': 'ray-cutter', 'kind': 'arrow', 'from': 'o', 'to': 'cutter', 'style': 'b041-shaft-cutter'})
    prims.append({'id': 'ray-houseboat', 'kind': 'arrow', 'from': 'o', 'to': 'houseboat', 'style': 'b041-shaft-houseboat'})
    prims.append({'id': 'origin', 'kind': 'dots', 'names': ['o'], 'dotPx': 4.5, 'fill': '#2e2818'})

    # ---- pulses (10; plan §0.5) ----
    plist = [pulse('pulse-houseboat-b042', B, say('B042', 'houseboat'), 'B042 "houseboat"'),
             pulse('pulse-cutter-b042', B, say('B042', 'cutter'), 'B042 "cutter"'),
             pulse('pulse-cutter-b043', C, say('B043', 'cutter'), 'B043 "cutter"')]
    hb43, sz43 = say('B043', 'houseboat'), say('B043', 'size')
    if sz43 - hb43 >= 0.5: plist.append(pulse('pulse-houseboat-b043', C, hb43, 'B043 "houseboat"'))
    plist += [pulse('pulse-size-b043', C, sz43, 'B043 "size"'), pulse('pulse-history-b043', C, say('B043', 'history'), 'B043 "history"'),
              pulse('pulse-speed-b043', C, say('B043', 'speed'), 'B043 "speed"'),
              pulse('pulse-size-b045', E, at_size, 'B045 "size"'), pulse('pulse-history-b045', E, at_hist, 'B045 "history"'),
              pulse('pulse-speed-b045', E, at_speed, 'B045 "speed"')]
    for sid, sg, (cn, ct) in plist: sigs[sid] = sg; cues[cn] = ct
    def scale_from(*names): return {'base': 1, 'add': [{'signal': n, 'out': 'scale', 'gain': 1} for n in names]}

    # ---- labels: word chips on dashed leaders, anchored to the tips (one transform with the tip) ----
    CH = {'cutter': f'{ADIR_REL}/J0100-chip-cutter.webp'}
    OFF = {'runabout': (-70, -34), 'kayak': (-86, -6), 'coracle': (-96, 38), 'canoe': (40, 52), 'speedboat': (0, -40),
           'longship': (-70, -30), 'hovercraft': (40, -38), 'trireme': (100, -24), 'yacht': (-40, 34), 'carrack': (70, 58),
           'galleon': (112, 26), 'houseboat': (-135, 8), 'cutter': (120, -66)}
    assets = {}
    labels = []
    for k in OTHERS + list(PAIR):
        key = 'chip-cutter-b041' if k == 'cutter' else f'chip-{k}'
        if k == 'cutter':
            assets[key] = {'src': CH['cutter'], 'why': 'cutter word chip, same plate as chip-kayak (texture reused), Noto Sans ink (J0100)'}
            w0, h0 = Image.open(SC / CH['cutter']).size
        else:
            w0, h0 = Image.open(SC / f'assets/opening/muse/final/chip-{k}.webp').size
        h = 68
        if k in PAIR:
            op = None
            sc_names = [s for s in sigs if s.startswith(f'pulse-{k}-')]
        else:
            op = [[T(B, -0.1), 1], [T(B, 0.45), 0, 'standard']]      # gone, never a ghost (plan: no ghost labels)
            sc_names = []
        nid = f'b041-lab-{k}'
        n = {'id': nid, 'type': 'image', 'asset': key, 'box': [0, 0, round(w0 * h / h0, 1), h], 'origin': [0.5, 0.5],
             'anchor': {'space': SPACE, 'point': k, 'offset': list(OFF[k])},
             'why': f'"{k}" chip beside its tip on a dashed leader; moves with the tip'}
        tr = {}
        if op: tr['opacity'] = op
        if sc_names: tr['scale'] = scale_from(*sc_names)
        if tr: n['tracks'] = tr
        labels.append(n)
        ox, oy = OFF[k]
        fx = 0.5 - 0.5 * math.copysign(1, ox) * (abs(ox) > abs(oy)); fy = 0.5 - 0.5 * math.copysign(1, oy) * (abs(oy) >= abs(ox))
        ld = {'id': f'{nid}-ld', 'kind': 'leader', 'from': k, 'to': {'node': nid, 'attach': [fx, fy]}, 'style': 'b041-leader'}
        if op: ld['tracks'] = {'opacity': op}
        prims.append(ld)

    # ---- tag [Size, History, Speed]: screen-fixed, enters before "On our map", stays to the end (hands over to B046) ----
    def copy(src, dst):
        shutil.copyfile(src, ADIR / dst); return f'{ADIR_REL}/{dst}'
    TH = 74
    parts = [('bracket-l', 'tag-glyph-bracket-l', f'{ADIR_REL}/J0100-tag-bracket-l.webp', 0.62),
             ('slot-size', 'label-size', None, 1.0), ('comma-1', 'tag-glyph-comma', f'{ADIR_REL}/J0100-tag-comma.webp', 0.62),
             ('slot-history', 'label-history', f'{ADIR_REL}/J0100-plaque-history.webp', 1.0),
             ('comma-2', 'tag-glyph-comma', f'{ADIR_REL}/J0100-tag-comma.webp', 0.62),
             ('slot-speed', 'label-speed', f'{ADIR_REL}/J0100-plaque-speed.webp', 1.0),
             ('bracket-r', 'tag-glyph-bracket-r', f'{ADIR_REL}/J0100-tag-bracket-r.webp', 0.62)]
    sizes = []
    for pid, key, src, k in parts:
        if key == 'label-size': w0, h0 = Image.open(SC / 'assets/opening/muse/b021-025/J0013-label-size.webp').size
        else:
            w0, h0 = Image.open(SC / src).size
            assets[key] = {'src': src, 'why': 'tag [Size, History, Speed] piece in the label-size plaque look (J0100); b036-040 may replace with its axis-word set'}
        hh = TH * (1.25 if k < 1 else 1.0); sizes.append((round(w0 * hh / h0, 1), round(hh, 1)))
    gap = 4; total = sum(s[0] for s in sizes) + gap * (len(sizes) - 1); x = (W - total) / 2; y0 = 26
    tag_in = [[T(C, 1.75), 0], [T(C, 2.15), 1, 'standard']]
    tag_children = []
    for (pid, key, src, k), (w, h) in zip(parts, sizes):
        n = {'id': f'tag-b041-{pid}', 'type': 'image', 'asset': key, 'box': [round(x, 1), round(y0 + (TH - h) / 2 + (6 if k < 1 else 0), 1), w, h],
             'origin': [0.5, 0.5]}
        if pid.startswith('slot-'):
            word = pid[5:]
            n['tracks'] = {'scale': scale_from(f'pulse-{word}-b043', f'pulse-{word}-b045')}
        tag_children.append(n); x += w + gap
    tag = {'id': 'tag-b041', 'type': 'group', 'time': [T(C, 1.7), 'b041-out'],
           'tracks': {'opacity': tag_in, 'y': [[T(C, 1.75), 10], [T(C, 2.15), 0, 'standard']]},
           'why': 'the three numbers each vessel has: [Size, History, Speed]; slots pulse when named (plan tag-b041)', 'children': tag_children}

    # ---- refined houseboat (own render of spatial/scene/houseboat.blend, scripts off) + warm window on "home" ----
    for v in ('off', 'home'):
        assets[f'houseboat-b044-{v}'] = {'src': f'{ADIR_REL}/J0100-houseboat-{v}.webp',
                                         'why': f'refined glaze houseboat, cabin window {"warm" if v == "home" else "unlit"} (J0100 render_houseboat.py, Cycles, -Y)'}
    hw0, hh0 = Image.open(ADIR / 'J0100-houseboat-off.webp').size
    HW = 340; HHt = round(hh0 * HW / hw0, 1)
    t_in = say('B044', 'houseboat') - 0.30; t_home = say('B044', 'home')
    hb_op = [[T(D, t_in), 0], [T(D, t_in + 0.30), 1, 'standard']]
    hb_sc = [[T(D, t_in), 0.86], [T(D, t_in + 0.30), 1.04, 'decelerate'], [T(D, t_in + 0.70), 1.0, 'standard']]
    hb_off = {'id': 'houseboat-b044-off', 'type': 'image', 'asset': 'houseboat-b044-off', 'box': [0, 0, HW, HHt], 'origin': [0.5, 0.5],
              'anchor': {'space': SPACE, 'point': 'houseboat', 'offset': [-200, 105]}, 'tracks': {'opacity': hb_op, 'scale': hb_sc},
              'why': 'B044: the houseboat itself, beside its tip (moves with the tip in B045); one decaying overshoot on entry'}
    hb_home = dict(hb_off, id='houseboat-b044-home', asset='houseboat-b044-home',
                   tracks={'opacity': [[T(D, t_home - 0.15), 0], [T(D, t_home + 0.15), 1, 'standard']], 'scale': hb_sc},
                   why='B044 "home": the cabin windows warm (0.30 s cross-fade over the unlit still)')
    # leader from tip to the houseboat still
    prims.append({'id': 'houseboat-b044-ld', 'kind': 'leader', 'from': 'houseboat', 'to': {'node': 'houseboat-b044-off', 'attach': [0.75, 0.2]},
                  'style': 'b041-leader', 'tracks': {'opacity': hb_op}})

    # ---- background: blurred workshop window plate (ChatGPT source still, allowed) ----
    assets['window-plate-b041'] = {'src': f'{ADIR_REL}/J0100-window-plate.webp', 'why': 'blurred workshop window room (assets-intake/workshop/window-plate.png, a source still, not a cut frame)'}
    film = {'id': 'b041-film', 'type': 'group', 'time': ['b041-in', 'b041-out'],
            'why': 'B041-B045 rough pass (P070/J0100): radial 3D map, pair isolated, tag, refined houseboat + home, three moves',
            'tracks': {'opacity': [[L0, 0], [L0 + 0.4, 1, 'standard']]},
            'children': [{'id': 'b041-bg', 'type': 'image', 'asset': 'window-plate-b041', 'box': [0, 0, W, H]},
                         {'id': 'b041-veil', 'type': 'path', 'box': [0, 0, W, H], 'path': {'d': f'M0 0H{W}V{H}H0Z', 'fill': {'color': '#f3ead6'}, 'strokes': []},
                          'tracks': {'opacity': [[L0, 0.38]]}, 'why': 'light veil so dark ink and labels hold contrast over the window plate'},
                         hb_off, hb_home,
                         {'id': 'b041-world', 'type': 'space3d', 'space': SPACE, 'box': [0, 0, W, H], 'prims': prims, 'depthSort': True,
                          'why': 'map grid, 13 arrows (11 dim in B042), pair shafts, ghost + guides (B045), leaders'}] + labels + [tag]}
    cues.update({'b041-in': L0, 'b041-out': L1})
    for b in VL: cues[f'v-{b}'] = VL[b]
    space = {SPACE: {'camera': camera_track(), 'points': pts}}
    return film, space, styles(), assets, cues, sigs, mv

def audio_clips():
    clips, assets = [], {}
    (SC / VDIR_REL).mkdir(parents=True, exist_ok=True)
    for b in VC:
        f = f'{b}_voice.wav'; shutil.copyfile(RAVI / f, SC / VDIR_REL / f)
        key = f'ravi-{b.lower()}'
        assets[key] = {'src': f'{VDIR_REL}/{f}', 'why': f'Ravi placeholder take of {b} (P064 J0084, current wording; cloned take swaps in one-for-one)'}
        clips.append({'id': f'voice-{b.lower()}', 'asset': key, 'time': [VC[b], round(VC[b] + TAKE[b], 3)], 'gain': GAIN,
                      'why': f'{b} Ravi take at cue v-{b}; heard silence 0.70 s between lines (0.85 s after B041 = search hold)'})
    return clips, assets

GAIN = 1.0

def main():
    global GAIN
    GAIN = json.loads((JOB / 'gain.json').read_text())['gain'] if (JOB / 'gain.json').exists() else 1.0
    ADIR.mkdir(parents=True, exist_ok=True)
    Image.open(INTAKE / 'workshop/window-plate.png').convert('RGB').save(ADIR / 'J0100-window-plate.webp', quality=90)
    # crop both with the SAME box so the cross-fade registers pixel for pixel
    ims = {v: Image.open(JOB / 'render' / s).convert('RGBA') for v, s in (('off', 'houseboat-off.png'), ('home', 'houseboat-warm.png'))}
    bb = ims['off'].getchannel('A').point(lambda a: 255 if a > 6 else 0).getbbox()
    bb = (max(0, bb[0] - 6), max(0, bb[1] - 6), min(ims['off'].size[0], bb[2] + 6), min(ims['off'].size[1], bb[3] + 6))
    for v, im in ims.items(): im.crop(bb).save(ADIR / f'J0100-houseboat-{v}.webp', quality=92)
    film, spaces, st, assets, cues, sigs, mv = build()
    clips, a2 = audio_clips(); assets.update(a2)
    frag = json.loads(FRAG.read_text())
    vis = {'B041': 'Wide 3D radial map: 13 arrows from one origin, every vessel named on a chip; slow drift while the viewer searches (1.0 s hold).',
           'B042': '11 other chips leave, their arrows dim to 35%; houseboat (dark teal) and cutter (lime) pulse as named.',
           'B043': 'Camera eases in on the pair; tag [Size, History, Speed] enters before "On our map"; slots pulse as named.',
           'B044': 'Refined glazed houseboat enters beside its tip (one overshoot); cabin windows warm on "home". Question hold.',
           'B045': 'Houseboat tip (arrow + chip + boat, one transform) moves along size, history, then lifts for speed; ghost + dashed guides; returns each time; slot pulses.'}
    ost = {'B041': OTHERS + list(PAIR), 'B042': list(PAIR), 'B043': list(PAIR) + ['[Size, History, Speed]'], 'B044': list(PAIR) + ['[Size, History, Speed]'],
           'B045': list(PAIR) + ['[Size, History, Speed]']}
    for bt in frag['beats']:
        b = bt['id']
        bt['written']['on_screen_text'] = ost[b]; bt['written']['on_screen_text_note'] = 'chips/plaques (images) anchored to tips or screen-fixed tag (J0100)'
        bt['visual']['notes'] = vis[b] + ' Rough pass (P070/J0100), plan B041-045 v3.'
        bt['visual']['layers'] = [{'layer': 'b041-film', 'why': vis[b]}]
        bt['audio']['voice'] = f'Ravi placeholder take (P064) at cue v-{b}'
        bt['audio']['sfx'] = []; bt['audio']['sfx_note'] = 'none (plan §0.8)'
        bt['timing'] = f'measured Ravi take {TAKE[b]:.3f} s (P064 J0084); visuals keyed to cue v-{b} (now {VC[b]}); P068 resets the five v- cues'
    frag['nodes'] = {'in-film-b041': [film]}
    frag['spaces'] = spaces; frag['styles'] = st; frag['assets'] = assets; frag['cues'] = cues; frag['signals'] = sigs
    frag['audio_runs'] = {'audio-b041': clips}
    frag['stretch']['build'] = 'J0100 (P070) rough pass: gen at plans/jobs/J0100-b041-045/gen_b041.py'
    frag['stretch']['moves'] = {'signs': [SX, SY, 1], 'screen_px': LEN45, 'size_history_angle_deg': round(ANG45, 1),
                                'keys_rel_v-B045': [[m[0], round(m[1], 3), round(m[2], 3), round(m[3], 3), round(m[4], 3)] for m in mv]}
    FRAG.write_text(json.dumps(frag, indent=1, ensure_ascii=False) + '\n')
    root = json.loads(ROOT.read_text())
    ch = root['root']['children']; inc = {'$include': 'section-zero/b041-045.json#/nodes/in-film-b041'}
    if inc not in ch: ch.append(inc)
    for key in ('spaces', 'styles'):
        sec = root.setdefault(key, {}); lst = sec.setdefault('$include', [])
        ref = f'section-zero/b041-045.json#/{key}'
        if ref not in lst: lst.append(ref)
    ainc = {'$include': 'section-zero/b041-045.json#/audio_runs/audio-b041'}
    if ainc not in root['audio']: root['audio'].append(ainc)
    ROOT.write_text(json.dumps(root, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({'cues': {k: v for k, v in cues.items() if k.startswith('v-')}, 'moves': frag['stretch']['moves'], 'signals': len(sigs)}))

if __name__ == '__main__':
    main()
