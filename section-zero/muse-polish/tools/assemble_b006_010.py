#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): extend the Beats 001-005 scene with
Beats 006-010 (0:20.300-0:48.667). Writes JSON only - no pixels.

Inputs (all data):
  system/scenes/section-zero-b001-005.json           the approved batch-1 scene (unchanged up to 20.3 s)
  system/scenes/opening-1d-source-b006-010.json      ChatGPT 1D-Approved timeline groups 19.6-48 s,
                                                     converted by convert_1d_opening.py + prune_window.py
  scratch measurements (numbers copied below)        clocks, camera arc, tray correction, audio fit, grade
Output: system/scenes/section-zero-b001-010.json. After this runs, the JSON is the source of truth.
"""
import json, copy, math, pathlib, hashlib, subprocess, sys

SC = pathlib.Path(__file__).resolve().parent.parent / 'system' / 'scenes'
S = json.loads((SC / 'section-zero-b001-005.json').read_text())
D = json.loads((SC / 'opening-1d-source-b006-010.json').read_text())
ARC = json.loads(pathlib.Path(sys.argv[1]).read_text())          # measure_views.py output for the room pass
FPS = 30.0
END = 48.6667


def find(n, i):
    if n.get('id') == i:
        return n
    for c in n.get('children', []):
        r = find(c, i)
        if r:
            return r


def node(i):
    n = find(D['root'], i)
    assert n, i
    return copy.deepcopy(n)


def r4(x):
    return round(x, 4)


# ---------------------------------------------------------------- clocks (cut seconds -> 1D seconds)
# Measured (scratch-b2/align2.py, every moving region): the cut runs 17 frames behind the 1D timeline
# from Beat 006, holds one still for 6 frames at the end of Beat 007 (31.133-31.333), then runs
# 23 frames behind; Beat 010 ends on a 10-frame hold (48.333-48.667).
LATE = [[23.9, 23.3333], [31.1333, 30.5667], [31.3333, 30.5667], [48.3333, 47.5667], [END, 47.5667]]


def interp(clock, t):
    for (a, b), (c, d) in zip(clock, clock[1:]):
        if a <= t <= c:
            return b + (d - b) * (t - a) / (c - a)
    a, b = clock[-1]
    return b + (t - a)


def extend(clock):
    """keep every pair up to 20.3 s (Beats 001-005 untouched), then the measured batch-2 clock"""
    clock = clock or [[0, 0]]
    keep = [p for p in clock if p[0] <= 20.3]
    v = r4(interp(clock, 20.3))
    if keep[-1][0] < 20.3:
        keep.append([20.3, v])
    # the picture is still from 20.3 to ~22 s except the CRT; ease each prop's own clock onto
    # the measured 17-frame lag there (never running backwards)
    c = r4(max(21.0, v + 0.5667))
    return keep + [[c, r4(c - 0.5667)]] + LATE


# the cut also re-timed opening frames 36.67-39.50 s (in its pre-hold clock) with a small sine
# "wobble" (ChatGPT build.py section_time). Outside the camera push it is kept for faithfulness.
def wobble_clock():
    pairs = [p for p in LATE if p[0] < 36.8]
    for f in range(1106, 1193):
        t = f / FPS
        j = t - 0.2
        a, b = 36.67, 39.50
        w = 0.0
        if a < j < b:
            q = (j - a) / (b - a)
            w = 0.205 * math.sin(2 * math.pi * q) * math.sin(math.pi * q) ** 2
        pairs.append([r4(t), r4(t - 0.7667 + w)])
    return pairs + [p for p in LATE if p[0] > 39.8]


# ---------------------------------------------------------------- Beat 009 camera curve
# Hadi's locked look: even speed from frame 1098 (36.600) to 1169 (38.967), same first and landing
# view, one smootherstep ease of on-screen travel. ARC = cumulative mean on-screen travel of the
# room pass per view (from the per-view homographies), 0..1. pose(t) = view where travel = ease(u).
P0, P1 = 1098 / FPS, 1169 / FPS
arc = ARC['arc']


def pose_at(p):
    if p >= 1:
        return 55.0
    for i in range(len(arc) - 1):
        if arc[i] <= p <= arc[i + 1] and arc[i + 1] > arc[i]:
            return i + (p - arc[i]) / (arc[i + 1] - arc[i])
    return 0.0


def smootherstep(u):
    u = max(0, min(1, u))
    return u * u * u * (u * (u * 6 - 15) + 10)


pose_keys = [[r4(P0 - 1 / FPS), 0, 'hold']]
# Self-review fix: the 1D views path spends its travel differently from the cut's path, so an
# even-speed curve measured on the views lagged the approved frames mid-move (tray ~15% small at
# 0:37.67). The pose per frame is therefore fitted to the APPROVED look itself: tray width in the
# Hadi-approved smooth-speed frames (tools/b009_retime.py result) inverted through the system's
# tray width vs pose; then, so the speed stays one smooth rise and fall (Hadi's lock), the
# on-screen travel is constrained to smootherstep + two degree-7 terms (zero speed/accel at both
# ends) fitted to that framing (tools/data_b009_push_pose_fit.json; measurement only).
FIT = json.loads((pathlib.Path(__file__).resolve().parent / 'data_b009_push_pose_fit.json').read_text())
for f, pz in zip(FIT['frames'], FIT['pose']):
    pose_keys.append([r4(f / FPS), pz, 'linear'])
POSE = {f: k[1] for f, k in zip(range(1098, 1170), pose_keys[1:])}

# tray correction: in the cut the tray in the wide shot is smaller than ChatGPT's 1D tray render
# (cut tray outline 501,459,309x126 at frame 1098); it reaches the 1D tray by the
# overhead view. Measured blend: smoothstep((pose-15)/27).
# (self-review: refitted on the detected tray outline of system vs cut frames 1075-1098; the
# first estimate used the 1D asset rectangle and left the system tray 10 px right, 8 px low, 4% small)
SX, SY = 0.6147, 0.6143
TX, TY = 184.5, 199.2


def tray_fix(pose):
    u = max(0, min(1, (pose - 15) / 27))
    b = u * u * (3 - 2 * u)
    return [TX * (1 - b), TY * (1 - b), SX + (1 - SX) * b, SY + (1 - SY) * b]


def tray_tracks():
    tr = {k: [] for k in ('x', 'y', 'stretchX', 'stretchY')}
    for f in [1097] + list(range(1098, 1170)):
        v = tray_fix(POSE.get(f, 0))
        for k, x in zip(tr, v):
            tr[k].append([r4(f / FPS), r4(x), 'linear'])
    return tr


# ---------------------------------------------------------------- helpers
def strip_fade(n, ids):
    if n.get('id') in ids and 'tracks' in n:
        n['tracks'].pop('opacity', None)
    for c in n.get('children', []):
        strip_fade(c, ids)
    return n


def window(i, t0, t1, kids, **kw):
    g = {'id': i, 'type': 'group', 'time': [t0, t1], 'children': kids}
    g.update(kw)
    return g


def retime(n, dt):
    """shift every literal time in a 1D node (cue-relative times are left to the cues)"""
    if 'time' in n:
        n['time'] = [r4(v + dt) if isinstance(v, (int, float)) else v for v in n['time']]
    for k, v in list((n.get('tracks') or {}).items()):
        if isinstance(v, list):
            n['tracks'][k] = [[r4(a + dt) if isinstance(a, (int, float)) else a] + b for a, *b in v]
    for c in n.get('children', []):
        retime(c, dt)
    return n


roots = {c['id']: c for c in S['root']['children']}
for k in ('computer', 'crt-text', 'book', 'words', 'count', 'writing'):
    roots[k]['clock'] = extend(roots[k].get('clock'))

# ---- CRT: LLM gives way to the fork at cut 22.30-22.50 (crt-text local 21.73-21.93), then the 1D screen states ---------------
llm = find(roots['crt-text'], 'crt-llm')
llm['tracks']['opacity'] = llm['tracks']['opacity'] + [[21.7333, 1], [21.9333, 0]]  # cut frames 669-675
crt_new = []
for g, t0, t1 in (('prediction-on-screen', 19.6, 23.3333), ('the-transformer', 23.3333, 30.6667), ('opening-handoff', 30.6667, 35.3)):
    pre = {'prediction-on-screen': 'b7', 'the-transformer': 'b8', 'opening-handoff': 'handoff'}[g]
    kids = [node(f'restage-{pre}-crt-diagram'), node(f'restage-{pre}-crt-step')]
    if pre != 'b7':
        kids.append(node(f'restage-{pre}-google'))
    crt_new.append(window(f'crt-screen-{g}', t0, t1, kids))
roots['crt-text']['children'] += crt_new
roots['crt-text']['why'] = 'What the CRT shows: LLM (B001-B006), the fork diagram and next-step dot (B006-B007), Google (B007-B008).'

# ---- computer: stays on the table through B008 (the cut keeps it; 1D faded it) and rides the
#      B009 camera via follow ---------------------------------------------------------------------
comp_ids = ['desktop-shadow-foot', 'keyboard-shadow-foot', 'desktop-shadow', 'keyboard-shadow', 'desktop', 'keyboard', 'screen-wakes']
b8 = [node(f'restage-b8-{c}') for c in comp_ids]
ho = [strip_fade(node(f'restage-handoff-{c}'), {f'handoff-{c}' for c in comp_ids if c != 'screen-wakes'}) for c in comp_ids]
roots['computer']['children'] += [window('computer-b007', 23.3333, 30.6667, b8), window('computer-b008-b009', 30.6667, r4(P1 - 0.7667), ho)]
# self-review: riding the ROOM homography put the computer on the wrong plane (it swelled over the
# tray), and following the 1D table views made it leave the frame too late. It now follows the
# computer itself in the Hadi-approved push frames: per-frame similarity transform tracked there
# (tools/data_b009_computer_approved.json, measurement only), keyed per push frame.
CA = json.loads((pathlib.Path(__file__).resolve().parent / 'data_b009_computer_approved.json').read_text())
ctr = {k: [[r4(1097 / FPS - 0.7667), v, 'linear']] for k, v in zip(('x', 'y', 'scale', 'angle'), (0, 0, 1, 0))}
for f, v in zip(CA['frames'], CA['xysa']):
    for k, x in zip(ctr, v):
        ctr[k].append([r4(f / FPS - 0.7667), r4(x), 'linear'])
roots['computer']['tracks'] = ctr
roots['computer']['origin'] = [0, 0]
roots['computer']['why'] = 'Desktop computer and keyboard. Kept on the table through B008 (as in the cut); during the B009 push its x/y/scale/angle keys carry it out of frame the way it leaves in the approved push.'

# ---- book: B007 hold, B008 close-and-slide, settled closed book until the push ------------------
roots['book']['children'] += [
    window('book-b007', 23.3333, 30.6667, [node('restage-b8-book-shadow'), node('restage-b8-dictionary')]),
    window('book-b008', 30.6667, 35.3, [node('restage-handoff-book-shadow'), node('restage-handoff-dictionary')]),
    window('book-settled', 35.3, r4(P0 - 0.7667), [node('restage-held-book-shadow'), node('restage-held-book')])]

# ---- words / count ("1, 2, 3...") / writing set ----------------------------------------------------
roots['words']['children'] += [
    window('words-b007', 23.3333, 30.6667, [node('landing-restage-b8-words-shadow'), node('landing-restage-b8-words')]),
    window('words-b008', 30.6667, 35.3, [node('landing-restage-handoff-words-shadow'), node('landing-restage-handoff-words')])]
roots['count']['children'] += [
    window('count-b007', 23.3333, 30.6667, [node('landing-restage-b8-numbers-shadow'), node('landing-restage-b8-numbers'), node('landing-restage-numeral-reflection')]),
    window('count-b008', 30.6667, 35.3, [node('landing-restage-handoff-numbers-shadow'), node('landing-restage-handoff-numbers')])]
roots['count']['clock'] = extend(roots['count'].get('clock'))
# self-review: the cut's "1, 2, 3..." pulse swells to ~1.18x (left edge moves 24 px vs 13 px in the
# 1D keys) and eases back ~2 frames later (cut frames 781-804, measured)
find(roots['count'], 'b8-numbers')['tracks']['scale'] = [[25.5233, 1], [25.69, 1.18], [25.88, 1.18], [26.2, 1]]
roots['writing']['children'] += [
    window('writing-b007', 23.3333, 30.6667, [node('restage-b8-writing-set')]),
    window('writing-b008', 30.6667, 35.3, [node('restage-handoff-writing-set')])]

# ---- TRANSFORMER title on the back bench (+ warm tint as in the cut) ------------------------------
t8 = [node('restage-b8-rear-daylight'), node('restage-b8-title-contact'), node('restage-b8-rear-bench-mask')]
warm = node('restage-b8-rear-bench-mask')
w_img = find(warm, 'b8-transformer')
w_img['id'] = 'transformer-warm'
w_img['asset'] = 'upright-transformer-warm'
warm['id'] = 'title-warm-tint'
# the cut warms the lettering 16% toward its lamp colour while the bulb is on (27.94-31.09 s cut)
warm['tracks'] = dict(warm.get('tracks', {}), opacity=[[27.3733, 0], [27.6833, 0.16], [30.2633, 0.16], [30.5233, 0]])
find(warm, 'b8-rear-bench-mask')['id'] = 'title-warm-mask'
th = [node('restage-handoff-rear-daylight'), node('restage-handoff-title-contact'), node('restage-handoff-rear-bench-mask')]
title = {'id': 'title', 'type': 'group', 'clock': [[0, 0], [20.3, 20.3]] + LATE,
         'why': 'TRANSFORMER lettering rises on the back bench as "transformers ... Google" is said (B007), warmed by the bulb, and withdraws in B008.',
         'children': [window('title-b007', 23.3333, 30.6667, t8 + [warm]), window('title-b008', 30.6667, 35.3, th)]}

# ---- lamp B: the bulb on the computer (cut-only prop; STAND-IN assets cut from the review cut) -----
lamp = {'id': 'lamp', 'type': 'group', 'time': [27.8, 31.2],
        'why': 'Warm bulb on the computer while the Transformer is named (B007, "warm bulb only in B007"). STAND-IN images lifted from the cut until the real lamp asset is rendered.',
        'children': [
            {'id': 'bulb-unlit', 'type': 'image', 'asset': 'lamp-bulb-unlit', 'box': [870, 170, 140, 160],
             'tracks': {'opacity': [[27.9, 0], [28.5667, 1], [30.55, 1], [31.0667, 0]]}},
            {'id': 'bulb-lit', 'type': 'image', 'asset': 'lamp-bulb-lit', 'box': [850, 150, 180, 190],
             'tracks': {'opacity': [[28.5, 0], [29.0333, 1], [30.5667, 1], [31.1, 0]]}}]}

# ---- tray: lands in B008 (smaller than the 1D render, as in the cut) ------------------------------
tray_kids = [node('tray-contact-shadow'), node('tray-landing')]
for k in tray_kids:
    k['time'] = k.get('time') or [30.6667, 35.3]
held = [node('held-tray-shadow'), node('held-tray')]
tray = {'id': 'tray', 'type': 'group', 'clock': [[0, 0], [20.3, 20.3]] + LATE,
        'why': 'The small ceramic tray enters beside the computer (B008) and waits for the push. x/y/stretch: the cut tray is ~61% of the 1D render.',
        'tracks': {'x': r4(TX), 'y': r4(TY), 'stretchX': r4(SX), 'stretchY': r4(SY)}, 'origin': [0, 0],
        'children': [window('tray-landing-b008', 30.6667, 35.3, tray_kids), window('tray-settled', 35.3, r4(P0 - 0.7667), held)]}

# ---- camera: the B009 push as registered 3D views + the JSON pose curve ---------------------------
cam_src = node('camera-over-tray')
names = {'one-number-room': 'room-pass', 'one-number-tray-shadow': 'tray-shadow-pass', 'one-number-book-shadow': 'book-shadow-pass',
         'one-number-book': 'book-pass', 'one-number-tray': 'tray-pass'}
passes = []
for c in cam_src['children']:
    c['id'] = names[c['id']]
    c['interpolate'] = 'blend'
    c['tracks'] = dict(c.get('tracks', {}), pose={'use': 'camera-push-pose'})
    if c['id'] == 'book-shadow-pass':
        c['tracks']['opacity'] = [[36.7, 0.73], [36.97, 1]]       # 1D 35.9333-36.2033 + 0.7667
    if c['id'] == 'room-pass':
        c['views'] = [v[:5] + ([ARC['H'][i]] if i < len(ARC['H']) else []) for i, v in enumerate(c['views'])]
    if c['id'] in ('tray-pass', 'tray-shadow-pass'):
        c['tracks'].update(tray_tracks())
        c['origin'] = [0, 0]
    passes.append(c)
camera = {'id': 'camera', 'type': 'group', 'time': [P0, 1e9],
          'why': 'B009 push from the wide workshop down to the overhead tray. Each pass is a set of ChatGPT-rendered 3D stills (Blender, One-Number-Workshop.blend); the shared track camera-push-pose decides which view shows when (Hadi-locked even-speed look). From the landing on, pose 55 holds.',
          'children': passes}

# ---- teaching surface: rule, vessels, plaques, numerals, the "4" lookup ----------------------------
teach = node('one-number-teaching-surface')
teach['id'] = 'teaching-surface'


def restyle(i, asset, crop, station_x, drop_mask=False):
    n = find(teach, i)
    x, y, w, h = crop[0] - station_x, crop[1], crop[2] - crop[0], crop[3] - crop[1]
    ox, oy = n['box'][0], n['box'][1]
    if 'y' in n.get('tracks', {}):
        n['tracks']['y'] = [[a, r4(v + (y - oy))] + rest for a, v, *rest in n['tracks']['y']]
    n['box'] = [x, y, w, h]
    n['asset'] = asset
    if drop_mask:
        n.pop('mask', None)


restyle('canoe-stone', 'canoe-stone-glazed', (411, 337, 577, 414), 494)
restyle('yacht-stone', 'yacht-stone-glazed', (580, 337, 736, 414), 658)
restyle('galleon-stone', 'galleon-stone-glazed', (895, 337, 1077, 414), 986)
restyle('yacht-print', 'yacht-print-motor', (577, 193, 739, 340), 658, drop_mask=True)
restyle('identified-word', 'yacht-selected-glazed', (580, 337, 736, 414), 658)
yn = find(teach, 'yacht-numeral')
yn['tracks']['scale'] = yn['tracks']['scale'] + [[43.7667, 1], [43.9, 1.07], [44.3, 1.07], [44.5667, 1]]  # cut 44.53-45.33: the 4 swells 7% (measured)
teaching = {'id': 'teaching', 'type': 'group', 'clock': wobble_clock(), 'time': [P1, 1e9],
            'why': 'The overhead tray as a teaching surface: equal-unit rule, canoe/yacht/galleon with plaques, numerals 2/4/8, then the counter "4" that looks up yacht (B009-B010).',
            'children': [teach]}

# ---------------------------------------------------------------- assemble the root
order = ['room', 'table', 'camera', 'title', 'computer', 'lamp', 'crt-text', 'crt-light', 'book', 'words', 'numbers', 'english', 'count',
         'arrow', 'writing', 'tray', 'teaching']
roots.update(camera=camera, title=title, lamp=lamp, tray=tray, teaching=teaching)
S['root']['children'] = [roots[k] for k in order]

# shared tracks and cues used by the new nodes (1D values; must not clash with batch 1)
S['tracks']['camera-push-pose'] = pose_keys
txt = json.dumps(S['root'])
for k, v in D['tracks'].items():
    if json.dumps({'use': k})[1:-1] in txt:
        if k in S['tracks'] and S['tracks'][k] != v:
            raise SystemExit('shared track clash ' + k)
        S['tracks'][k] = v
for k, v in D['cues'].items():
    if k in S['cues'] and S['cues'][k] != v:
        print('cue differs (batch-1 value kept)', k, S['cues'][k], v)
    S['cues'].setdefault(k, v)

# assets
def sha(p):
    return hashlib.sha256((SC / p).read_bytes()).hexdigest()


used = set()


def walk(n):
    for k in ('asset', 'mask'):
        if k in n:
            used.add(n[k])
    for f in n.get('frames', []):
        used.add(f[1])
    for v in n.get('views', []):
        used.add(v[0])
    for c in n.get('children', []):
        walk(c)


walk(S['root'])
A = dict(D['assets'])
A.update(S['assets'])
NEW = {
    'upright-transformer-warm': ('assets/opening/muse-derived/upright-transformer-warm.webp', 'Muse-derived: upright-transformer.webp with the cut\'s lamp warm-up applied at full strength (cool bright pixels -> RGB 238,203,144); the JSON fades it in at 16%.'),
    'lamp-bulb-unlit': ('assets/opening/muse-derived/standin/lamp-bulb-unlit.webp', 'STAND-IN lifted from the review cut (frame 856 minus the system plate). Replace with a rendered bulb asset.'),
    'lamp-bulb-lit': ('assets/opening/muse-derived/standin/lamp-bulb-lit.webp', 'STAND-IN lifted from the review cut (frame 900, includes its glow). Replace with a rendered bulb asset.'),
    'canoe-stone-glazed': ('assets/opening/muse-derived/standin/canoe-stone-glazed.webp', 'STAND-IN lifted from the review cut (frame 1300 minus 1200): ivory-glazed plaque with sans lettering.'),
    'yacht-stone-glazed': ('assets/opening/muse-derived/standin/yacht-stone-glazed.webp', 'STAND-IN lifted from the review cut (frame 1300 minus 1200).'),
    'galleon-stone-glazed': ('assets/opening/muse-derived/standin/galleon-stone-glazed.webp', 'STAND-IN lifted from the review cut (frame 1300 minus 1200).'),
    'yacht-selected-glazed': ('assets/opening/muse-derived/standin/yacht-selected-glazed.webp', 'STAND-IN lifted from the review cut (frame 1455 minus 1200).'),
    'yacht-print-motor': ('assets/opening/muse-derived/standin/yacht-print-motor.webp', 'STAND-IN lifted from the review cut (frame 1300 minus 1200): the cut draws the yacht as a motor yacht, not the 1D sailing yacht.'),
    'dialogue-stem': ('assets/opening/review-source/dialogue-with-contacts.flac', 'ChatGPT ceramic-and-opening package: narration + contact sounds stem (lossless copy). Used for the B006 line, whose separate take is not in any local package.'),
    'voice-10-revised': ('assets/opening/review-source/voice-10-revised.wav', 'ChatGPT Full-Review-Source voice/10.wav (revised B010 line in the cut).'),
    'score-bed-2': ('assets/opening/muse-derived/score-bed-b006-010.wav', 'STAND-IN: the cut soundtrack 20.3-48.667 s minus the fitted voice/sfx stems (music bed + one unmatched word in B007). Real score candidate: ceramic-and-opening workshop-score.mp3.'),
}
for k, (p, note) in NEW.items():
    A[k] = {'src': p, 'sha256': sha(p), 'note': note}
used |= set(NEW) - {'dialogue-stem', 'voice-10-revised', 'score-bed-2'}

# ---------------------------------------------------------------- audio (least-squares fit to the cut)
# gains: least-squares fit to the cut (fit was done on a channel sum, hence the 1/sqrt2 to the player's stereo mix)
K = 0.7071
AUD = [('voice-06-stem', 'dialogue-stem', 20.3, 23.9, 20.3, 1.373), ('voice-07', 'voice-07', 23.9, None, 0, 1.30),
       ('voice-08', 'voice-08', 31.4333, None, 0, 1.381), ('tray-impact', 'tray-impact', 35.8, None, 0, 0.762),
       ('voice-09', 'voice-09', 36.0667, None, 0, 1.40), ('voice-10', 'voice-10-revised', 43.9117, None, 0, 1.103),
       ('score-bed-2', 'score-bed-2', 20.3, END, 0, 1.0)]
AUD = [a[:5] + (round(a[5] * K, 3),) for a in AUD]
WHY = {'voice-06-stem': 'B006 line; its own take is not in any local package, so it plays from the ChatGPT voice+contacts stem at the same time (ncc 0.994).',
       'voice-07': 'B007 line (1D take, ncc 0.92 vs the cut).', 'voice-08': 'B008 line.', 'tray-impact': 'tray touches the table (B008).',
       'voice-09': 'B009 line.', 'voice-10': 'B010 line (revised take that is in the cut).',
       'score-bed-2': 'STAND-IN music bed for Beats 006-010.'}
for aid, asset, t0, t1, s0, g in AUD:
    if t1 is None:
        dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(SC / A[asset]['src'])]))
        t1 = r4(min(END, t0 + dur))
    clip = {'id': aid, 'asset': asset, 'time': [t0, t1], 'gain': g}
    if s0:
        clip['sourceStart'] = s0
    clip['why'] = WHY[aid]
    S['audio'].append(clip)
    used.add(asset)
used |= {a['asset'] for a in S['audio']}
S['assets'] = {k: v for k, v in A.items() if k in used}
for k in S['assets']:
    if 'sha256' not in S['assets'][k]:
        S['assets'][k]['sha256'] = sha(S['assets'][k]['src'])

# ---------------------------------------------------------------- grade
G3 = [0.986, 0, 0, 0, r4(-11.23 / 255), 0, 0.996, 0, 0, r4(-11.39 / 255), 0, 0, 0.993, 0, r4(-15.73 / 255), 0, 0, 0, 1, 0]
G2 = S['grade']['keys'][-1][1]
S['grade']['keys'] += [[P0, G2], [P1, G3]]


# ---------------------------------------------------------------- editorial layer for Beats 006-010
D8 = 'draft: needs Hadi'
LAY = {
 'B006': [('crt-text', 'the CRT gives up "LLM" for the branching fork and its next-step dot: "try to find the next move"'),
          ('writing', 'the pencil route and its fork stay on the paper, so the choice is visible before any answer'),
          ('computer', 'the computer the question is put to, held still'), ('book', 'held'), ('words', 'held'), ('count', 'held')],
 'B007': [('title', 'TRANSFORMER rises on the back bench as the narration names the transformers built at Google; warmed by the bulb'),
          ('lamp', 'warm bulb on the computer only in this beat (unit rule): the idea "switches on"'),
          ('crt-text', 'fork diagram fades, Google appears on the screen'),
          ('words', 'WORDS pulses once (the input of the model)'), ('count', '"1, 2, 3..." pulses with a glaze sweep (the output side)'),
          ('writing', 'held'), ('computer', 'held'), ('book', 'held')],
 'B008': [('writing', 'card and pencil withdraw: the opening contract is done'), ('words', 'WORDS shrinks away'), ('count', 'numbers shrink away'),
          ('book', 'the dictionary closes and slides aside'), ('title', 'TRANSFORMER and its light withdraw'), ('crt-text', 'Google fades, screen goes dark'),
          ('tray', 'the ceramic tray lands beside the computer: the new work surface'), ('computer', 'stays on the table, as in the cut')],
 'B009': [('camera', 'the push from the wide room down onto the tray, Hadi-locked even speed (shared track camera-push-pose)'),
          ('computer', 'slides out of frame top-right during the push, as in the approved look (x/y/scale/angle keys)'),
          ('teaching', 'the rule draws in; canoe, yacht and galleon land with plaques; 2, 4 and 8 appear under them')],
 'B010': [('teaching', 'a counter carrying "4" arrives, the 4 swells, a stroke runs from the 4 up the list, and yacht lights up')]}
CLIPS = {'B006': ['voice-06-stem', 'score-bed-2'], 'B007': ['voice-07', 'score-bed-2'], 'B008': ['voice-08', 'tray-impact', 'score-bed-2'],
         'B009': ['voice-09', 'score-bed-2'], 'B010': ['voice-10', 'score-bed-2']}
TXT = {'B006': ['LLM'], 'B007': ['TRANSFORMER', 'Google'], 'B008': [], 'B009': ['canoe', 'yacht', 'galleon', '2', '4', '8'], 'B010': ['4', 'yacht']}
for b in S['beats']:
    i = b['id']
    if i not in LAY:
        continue
    b['visual']['layers'] = [{'layer': l, 'why': w + ' - ' + D8} for l, w in LAY[i]]
    b['written']['on_screen_text'] = TXT[i]
    b['written']['on_screen_text_note'] = D8 + ' - labels read from the cut frames'
    b['audio']['clips'] = CLIPS[i]
    b['audio']['voice'] = {'B006': 'cloned-voice line as in the cut, played from the voice+contacts stem (separate take not available)',
                           'B007': 'cloned-voice take as in the cut (1D voice-07); ~1 s word patch at 28.4-29.4 s is only in the stand-in bed',
                           'B010': 'revised cloned-voice take as in the cut (voice-10-revised)'}.get(i, 'cloned-voice take as in the cut (stem ' + CLIPS[i][0] + ')')
    b['audio']['music'] = 'STAND-IN bed (score-bed-2) until the real score is placed'
    b['audio']['sfx'] = ['tray-impact'] if i == 'B008' else []
    b['audio']['sfx_note'] = 'from the audio list'
    b['status'] = 'built in system (batch 2, section-zero-b001-010.json; awaiting Hadi review)' + (
        '. Camera push: Hadi-locked even-speed look, JSON track camera-push-pose' if i == 'B009' else '')
    if i == 'B007':
        b['written']['narration_note'] = 'the cut says "the transformers that researchers at Google built"; the Doc line above differs - ' + D8
for u in S['units']:
    if u['id'] == 'U02':
        u['theme_rules']['camera'] = 'B009 push from the wide room down onto the top-down tray: views layer "camera" driven by the shared track camera-push-pose (Hadi-locked even speed, 36.600-38.967 s), then locked top-down'
S['_readme'][0] = 'Section Zero, Beats 001-010 (0:00.000-0:48.667). This one file is the directorial/editorial layer: every decision about the video lives here.'
S['_readme'] = [r.replace('Only B001-B005 have layers in this file.', 'Only B001-B010 have layers in this file.') for r in S['_readme']]
S['_readme'] = [('  root    - the layers, painted back to front: room -> table -> camera (B009 push: ChatGPT-rendered 3D views, pose from a JSON track) -> title -> computer -> lamp -> crt-text -> crt-light -> book -> words -> numbers -> english -> count -> arrow -> writing -> tray -> teaching. Each layer holds its whole 0-48.667 s timeline; a layer clock maps film time to the time its animation was authored in.' if r.startswith('  root') else r) for r in S['_readme']]
S['_readme'].append('Camera: a "views" layer holds registered stills along a camera path; its pose track is the camera. Layers with follow {views: id} ride that camera. Any asset marked STAND-IN in its note is a placeholder lifted from the review cut and must be replaced by a rendered asset.')
WHYR = {'camera': camera['why'], 'title': title['why'], 'lamp': lamp['why'], 'tray': tray['why'], 'teaching': teaching['why']}
for c in S['root']['children']:
    if c['id'] in WHYR:
        c['why'] = WHYR[c['id']]

S['duration'] = END
S['title'] = 'Section Zero - Beats 001-010 (0:00.000-0:48.667), faithful rebuild of the current cut'
(SC / 'section-zero-b001-010.json').write_text(json.dumps(S, indent=1))
print('wrote', len(S['assets']), 'assets', len(S['audio']), 'audio clips')
