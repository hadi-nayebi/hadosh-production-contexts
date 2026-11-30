#!/usr/bin/env python3
"""Unit 4 (Board), r3: PLAN.md beats 4.1-4.3. Writes units/04-board/unit.json.

Scene (I6): the morning classroom, U4-classroom, one photographed plate with the real board, frame and rail in it,
window light from the left. The board is written on in its own plate (no second board plate is matched in: the
delivered U4-board's frame is 1.89:1 against 2.10:1 in the classroom, an 11% mismatch a match cut would show).
The classroom plate is 5760 px wide, so the board (502 u = 2,894 px of it) is still sharper than 1:1 at the final
framing (1,632 px on a 1080p frame).

First build (hourly run 2026-11-29): 4.1 complete in picture (flare in from Unit 3, dolly to the board, the
handwritten left box, the arrow, the example, the right box); 4.2 and 4.3 hold the board for now.
Sizes cite STANDARDS (T1-T3 effective, L4); times are measured word onsets (beats.json).
"""
import sys, json
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from lib import *

U = CUT / 'units/04-board'
L24s, L24e = speech('L24'); L25s, L25e = speech('L25')
U4_START, END_FILM = R3(L24s - 0.75), R3(json.loads((CUT / 'plan/timeline.json').read_text())['end'])   # opens 0.75 s before its first line, as Units 2 and 3
u = Unit('u4-board', U4_START, END_FILM); t = u.t; END = u.duration
SRC = lambda i: img_src('units/04-board', i)
ASSETS = {i: SRC(i) for i in ['U4-classroom', 'U4-desks-foreground', 'U4-chalk', 'U4-eraser', 'U4-eraser-plate', 'U4-slate-shade', 'U4-chalk-plate']}
MUSIC_GAIN = -19.5   # Unit 3's base gain
# A4 (22 dB under speech, measured with tools/audioqa.py on review-u4): at -19.5 the score sat 27.3 dB under L24 and
# 28.7 under L25, so it plays +4.5 dB (clip gainTrack). Unit 3's desk score ends its tail at the same +4.5, so the join
# doesn't step. Measured at a flat +4.5: 22.8 under L24, 24.4 under L25, so L25 gets +1.9 more, ramped in the gap before it.
# After the A9 bar repeat (below) the bars under L25 are G, A and F#m instead of A, F#m and D: measured 21.8 under at
# +6.4, so L25 plays +6.1 (+1.6 over L24).
MUSIC_RISE = [[0, 4.5], [R3(L24e - U4_START), 4.5], [R3(L25s - U4_START - 0.05), 6.1]]
from u4_slate_shade import AREA as SHADE_AREA   # the derived slate plate's world box (gate 3e)
STROKES = json.loads((U / 'assets/strokes.json').read_text())   # tools/strokes.py on Kalam-Regular (E6)

# ---- the board in the classroom plate (world = the plate at 1000 x 562.5 u), measured on a 5 u grid ----
BOARD = (257.5, 43.0, 760.0, 282.5)            # frame outer edge, left/top/right, and the top of the chalk rail
SLATE = (268.0, 53.0, 750.0, 272.0)            # writable slate inside the frame
ZB = R3(0.85 * 1000 / (BOARD[2] - BOARD[0]))   # PLAN 4.1: the board fills 85% of the frame width -> zoom 1.69
CAM_END = (R3((BOARD[0] + BOARD[2]) / 2), 168.0)   # rail stays in shot (P19): visible y 2-334 at this zoom

t_in, t_series, t_one, t_another = t(word('L24', 'In')), t(word('L24', 'series')), t(word('L24', 'one')), t(word('L24', 'another'))
t_pred2, t_agentic, t_jobs = t(word('L24', 'predicting')), t(word('L24', 'agentic')), t(word('L24', 'jobs'))
DOLLY = (0.0, R3(t_series - 0.05))             # the camera arrives before the first word is written, then holds (skill §5)
assert DOLLY[1] - DOLLY[0] >= 1.2, DOLLY
cam = {'x': [[0, 500], [DOLLY[1], CAM_END[0], 'signature']], 'y': [[0, 281.25], [DOLLY[1], CAM_END[1], 'signature']],
       'zoom': [[0, 1.0], [DOLLY[1], ZB, 'signature']], 'focus': [[0, 1]],
       '_why': 'one push from the back of the room to the board (PLAN 4.1), signature easing, landing before "series"; then still while the board is written (skill §5)'}

nodes = [
 {'id': 'classroom', 'type': 'image', 'space': 'world', 'time': [0, END], 'asset': 'U4-classroom', 'at': [0, 0], 'size': [1000, 562.5], 'depth': {'d': 1}, 'z': 0,
  '_why': 'I6/I1/P22: the photographed classroom with a real slate, frame and chalk rail; the board plane is the focus plane (d 1)'},
 {'id': 'slate-shade', 'type': 'image', 'space': 'world', 'time': [0, END], 'asset': 'U4-slate-shade', 'at': [SHADE_AREA[0], SHADE_AREA[1]],
  'size': [R3(SHADE_AREA[2] - SHADE_AREA[0]), R3(SHADE_AREA[3] - SHADE_AREA[1])], 'depth': {'d': 1}, 'z': 1, 'edgeFade': {'left': 0.03, 'right': 0.03, 'top': 0.06, 'bottom': 0.02},
  '_rule': 'T6 (R5): chalk across the sun shafts measured 1.8-2.9:1; the window light on the slate keeps 25% of its lift here (plan/build/u4_slate_shade.py), under the chalk',
  '_why': 'gate 3e: the same photograph, the shafts weaker on the writing area only (wall, frame and rail untouched); feathered into the plate'},
 {'id': 'desks-fg', 'type': 'image', 'space': 'world', 'time': [0, R3(DOLLY[1] + 0.1)], 'asset': 'U4-desks-foreground', 'at': [0, 330], 'size': [1000, 243.1], 'depth': {'d': 0.6}, 'z': 5,
  '_why': 'I8 foreground plane: a nearer row of desks, d 0.6, so it grows and slides out of the bottom of frame fastest during the dolly (parallax, relative scale)'},
 {'id': 'flare-out', 'type': 'shape', 'shape': 'rect', 'space': 'frame', 'time': [0, 0.6], 'z': 30, 'at': [0, 0], 'size': [1000, 562.5], 'blend': 'add',
  'fill': {'radial': {'center': [500, 258], 'stops': [[0, '#FFE2B0'], [0.55, '#FFB54799'], [1, '#FFB54700']]}}, 'tracks': {'opacity': [[0, 0.55], [0.6, 0, 'exit']]},   # r4 #77: matches Unit 3's softened dawn
  '_why': 'the dawn flare that ended Unit 3 resolves into the morning classroom (PLAN §1 handover)'},
]

# ---- 4.1: the board is handwritten in chalk (L4: strokes >= 4 u effective; text tiers on size x zoom) ----
BRUSH = lambda seed: {'width': R3(4.4 / ZB), 'color': 'chalk', 'roughness': 0.35, 'grain': 0.55, 'substrokes': 3, 'seed': seed}   # 4.4 u on screen (L4 >= 4)
W = lambda eff: R3(eff / ZB)                   # world size for an effective (on-screen) size
chalk = []
WRITES = []                                    # (id, start, end) of every handwritten line: the chalk sound follows them
def chalk_write(id_, s, eff, at, t0, cps, tier, seed):
    ns, e = chalk_text(id_, s, STROKES, W(eff), at, t0, cps=cps, tier=tier, zoom=ZB, time_end=END, brush=BRUSH(seed))
    for k, n in enumerate(ns): n['brush'] = {**n['brush'], 'seed': seed + k}; n['z'] = 10; n['depth'] = {'d': 1}
    chalk.extend(ns); WRITES.append((id_, R3(t0), e)); return e
X0 = SLATE[0] + 22
# board rows (world baselines on the slate, y 53-272): every row clears the next by >= 10 u on screen (I3), and the
# lowest descender stays on the slate (I11 inset >= 5% of 219 u = 11 u from the frame is not met by the promises row's
# descenders alone, so that row sits 17 u above the slate edge)
ROW = {'title': 92, 'boxes': 140, 'example': 168, 'line': 192, 'years': 218, 'promises': 255}
e1 = chalk_write('series', 'In this series', 48, [X0, ROW['title']], t_series, 9.0, 'T3', 100)                     # PLAN 4.1: T3 48 u, top left, at "series"
e2 = chalk_write('predict', 'predict the next word', 34, [X0, ROW['boxes']], t_one, 9.5, 'T1', 300)               # T1 34 u, at "one"
assert e2 <= t_another + 0.05, ('the left box must be written before "another"', e2, t_another)
# the arrow at "another" (PLAN 4.1: 5 u on screen), drawn left to right then its head
AX0, AX1, AY = R3(X0 + 196), R3(X0 + 238), ROW['boxes'] - 8
chalk += [{'id': 'arrow', 'type': 'path', 'space': 'world', 'time': [R3(t_another), END], 'points': [[AX0, AY], [R3((AX0 + AX1) / 2), AY - 1.5], [AX1, AY]], 'curve': 'smooth',
           'draw': [[R3(t_another), 0], [R3(t_another + 0.3), 1, 'enter']], 'brush': {**BRUSH(500), 'width': R3(5 / ZB)}, 'strokeRole': 'primary', 'z': 10, 'depth': {'d': 1},
           '_why': 'L4 / PLAN 4.1: 5 u on screen'},
          {'id': 'arrow-head', 'type': 'path', 'space': 'world', 'time': [R3(t_another + 0.32), END], 'points': [[AX1 - 8, AY - 7], [AX1, AY], [AX1 - 8, AY + 7]],
           'draw': [[R3(t_another + 0.32), 0], [R3(t_another + 0.5), 1, 'linear']], 'brush': {**BRUSH(510), 'width': R3(5 / ZB)}, 'strokeRole': 'primary', 'z': 10, 'depth': {'d': 1}}]
e3 = chalk_write('example', 'the cat sat on the mat', 27, [X0, ROW['example']], R3(t_pred2 - 0.1), 12.0, 'T2', 700)   # T2 27 u, while "predicting the next word" is said again
# The right box (PLAN 4.1, revised 2026-11-29 08:50Z): a chalk sketch of an agent at work, a figure with a wrench beside a
# checklist, in the top-right of the slate, then "agents doing jobs" under it on the example row (opposite "the cat sat on
# the mat"). Beside the label on the boxes row the sketch could only be ~90 u tall, under I9 (>= 112 u for a symbol that
# carries meaning on its own); here figure and checklist are each >= 112 u on screen. Drawn as a hand draws (skill §7):
# figure head to feet, then the wrench in its hand, then the clipboard and its ticks; overdrawn joins, no ruler lines.
def chalk_sketch(id_, strokes, t0, dur, seed, widths=None):
    seglen = lambda s: sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 for a, b in zip(s, s[1:]))
    L_all = sum(seglen(s) for s in strokes); pen = dur * 0.75; lift = dur * 0.25 / len(strokes); tt = t0   # 25% in-air, as chalk_text
    for k, pts in enumerate(strokes):
        dt = pen * seglen(pts) / L_all; w = (widths or {}).get(k, 4.4)
        chalk.append({'id': f'{id_}-s{k}', 'type': 'path', 'space': 'world', 'time': [R3(tt), END], 'points': [[R3(x), R3(y)] for x, y in pts], 'curve': 'smooth',
                      'draw': [[R3(tt), 0], [R3(tt + dt), 1, 'linear']], 'brush': {**BRUSH(seed + k), 'width': R3(w / ZB)},
                      'strokeRole': 'primary' if w >= 4.4 else 'secondary', 'z': 10, 'depth': {'d': 1}, '_why': f'L4: {w} u on screen'})
        tt += dt + lift
    return R3(tt)
import math
def circle(cx, cy, r, a0=-100, n=14):          # a hand-drawn circle overshoots its start a little
    return [[cx + r * math.cos(math.radians(a0 + 380 * i / n)), cy + r * math.sin(math.radians(a0 + 380 * i / n))] for i in range(n + 1)]
SX = R3(AX1 + 18); SY0, SY1 = 70.0, 138.0     # world box of the sketch: 68 world u = 115 u on screen (I9 >= 112); the clip's top stays inside the slate's I11 inset (53 + 5% of 219 = 64)
fig = [circle(SX + 30, SY0 + 9, 8.5),                                                     # head
       [[SX + 30, SY0 + 18], [SX + 29.5, SY0 + 32], [SX + 30, SY0 + 45]],                  # body
       [[SX + 30, SY0 + 45], [SX + 24, SY0 + 57], [SX + 20, SY1]],                         # left leg
       [[SX + 30, SY0 + 45], [SX + 36, SY0 + 57], [SX + 41, SY1]],                         # right leg
       [[SX + 29.5, SY0 + 25], [SX + 20, SY0 + 34], [SX + 15, SY0 + 43]],                  # left arm, down
       [[SX + 29.5, SY0 + 25], [SX + 42, SY0 + 27], [SX + 52, SY0 + 22]],                  # right arm, raised to the wrench
       [[SX + 50, SY0 + 25], [SX + 60, SY0 + 15], [SX + 68, SY0 + 7]],                     # wrench handle
       [[SX + 71.5 + 6.5 * math.cos(math.radians(a)), SY0 + 3.5 + 6.5 * math.sin(math.radians(a))] for a in range(10, 265, 25)]]   # the wrench's open jaw: a C facing away from the handle
CX0, CX1 = SX + 92, SX + 160                   # the checklist: a clipboard 68 x 70 world u (115 x 118 on screen)
board = [[[CX0, SY0 + 1], [CX1, SY0], [CX1 + 1, SY1], [CX0, SY1 + 1], [CX0 + 0.5, SY0 - 1]],    # the board, one closed stroke
         [[CX0 + 24, SY0 - 3], [CX0 + 44, SY0 - 3]]]                                       # its clip
rows = []
for i, ry in enumerate([SY0 + 20, SY0 + 40, SY0 + 60]):
    rows.append([[CX0 + 8, ry - 1], [CX0 + 13, ry + 5], [CX0 + 23, ry - 7]])           # tick
    rows.append([[CX0 + 30, ry - 1], [CX0 + 58, ry]])                                   # its line
sk_strokes = fig + board + rows
sk_w = {k: 4.2 for k in range(len(fig) + len(board), len(sk_strokes))}                   # ticks and lines: secondary detail, 4.2 u (L3/L4 >= 4)
# Order: the words at "agentic" (12 cps, the T8 rule: a word appears when it is said), then the sketch as "jobs" lands and
# in the breath before L25: the picture of the jobs follows the word for them.
e4 = chalk_write('agents', 'agents doing jobs', 34, [SX, ROW['example']], R3(max(t_agentic, e3 + 0.05)), 12.0, 'T1', 900)   # T1 34 u
t_sk = R3(e4 + 0.05)
e_sk = chalk_sketch('agent-sketch', sk_strokes, t_sk, 1.1, 950, sk_w)                   # 15 strokes in 1.1 s: a quick sketch, as a teacher draws
WRITES.append(('agent-sketch', t_sk, e_sk))
assert e_sk <= t(word('L25', 'how')), ('the sketch must be finished while "trace" is still being said', e_sk)

# ---- 4.2: the timeline and the series' three promises (PLAN 4.2, revised to the handwriting budget) ----
t_trace, t_2017, t_today = t(word('L25', 'trace')), t(word('L25', 'twenty')), t(word('L25', 'today'))
t_und, t_use, t_live = t(word('L25', 'understanding')), t(word('L25', 'use')), t(word('L25', 'live'))
t_line = R3(max(t_trace, e_sk + 0.05))          # the line starts as "trace" is said, once the sketch is done (one hand)
LX0, LX1, LY = X0, 730.0, ROW['line']
line_draw = [[t_line, 0], [R3(t_line + 0.6), 1, 'enter']]
chalk.append({'id': 'timeline', 'type': 'path', 'space': 'world', 'time': [t_line, END],
              'points': [[LX0, LY], [R3(LX0 + (LX1 - LX0) * 0.35), LY - 1.2], [R3(LX0 + (LX1 - LX0) * 0.7), LY + 0.8], [LX1, LY]], 'curve': 'smooth',
              'draw': line_draw, 'brush': {**BRUSH(1100), 'width': R3(5 / ZB)}, 'strokeRole': 'primary', 'z': 10, 'depth': {'d': 1},
              '_why': 'PLAN 4.2 / P11: a hand-drawn timeline, 5 u on screen (L4), drawn left to right at "trace"'})
for i in range(5):   # five unlabeled milestone ticks, each dropped as the line passes it
    f = (i + 0.5) / 5; x = R3(LX0 + (LX1 - LX0) * f); tt = R3(t_line + 0.6 * f + 0.05)
    chalk.append({'id': f'tick-{i}', 'type': 'path', 'space': 'world', 'time': [tt, END], 'points': [[x, LY - 6], [x, LY + 6]],
                  'draw': [[tt, 0], [R3(tt + 0.08), 1, 'linear']], 'brush': {**BRUSH(1200 + i), 'width': R3(4.2 / ZB)}, 'strokeRole': 'secondary', 'z': 10, 'depth': {'d': 1},
                  '_why': 'milestones, unlabeled: none are spoken (T8, PLAN 4.2); 4.2 u on screen (L4 >= 4)'})
chalk_write('y2017', '2017', 34, [LX0, ROW['years']], t_2017, 12.0, 'T1', 1300)
today_x = R3(LX1 - text_width('display', W(34), 'today') * 0.95)
chalk_write('today', 'today', 34, [today_x, ROW['years']], t_today, 12.0, 'T1', 1400)
e_und = chalk_write('p-understand', 'understand it', 34, [X0, ROW['promises']], t_und, 9.0, 'T1', 1500)
assert e_und <= t_use, ('"understand it" must be written before "use"', e_und, t_use)
e_use = chalk_write('p-use', 'use it', 34, [R3(X0 + 160), ROW['promises']], t_use, 9.0, 'T1', 1700)
assert e_use <= t_live, (e_use, t_live)
e_live = chalk_write('p-live', 'live through it', 34, [R3(X0 + 255), ROW['promises']], t_live, 10.0, 'T1', 1800)
hero = {'id': 'hero', 'type': 'shape', 'shape': 'dot', 'space': 'world', 'time': [R3(t_2017), R3(t_today + 0.6)], 'z': 12, 'depth': {'d': 1},
        'at': [LX0, LY], **hero_dot(screen=True),
        'tracks': {'x': [[R3(t_2017), 0], [R3(t_today), R3(LX1 - LX0), 'signature']], 'opacity': [[R3(t_2017), 0], [R3(t_2017 + 0.15), 1], [R3(t_today + 0.3), 1], [R3(t_today + 0.6), 0, 'exit']]},
        '_why': 'PLAN §1 character: the hero runs the line from 2017 to today as the words are said (PLAN 4.2)'}

# ---- 4.3: the eraser clears the upper left, and the chalk title is written there (PLAN 4.3) ----
ER = (SLATE[0], SLATE[1], SLATE[2], 150.0)    # erased region: the title, both boxes and the arrow, across the board
te0 = R3(e_live + 0.1); te1 = R3(te0 + 0.6)
P1y, P2y = 86, 129                            # two passes: left to right along the title row, back along the boxes row
# The smear's reach around its pass line: half the widest sub-stroke (0.4 w) plus the per-point jitter (1.2 r w, the
# compiler's strokePolyline). Measured on the old values (w 34, r 0.5: +-34 u) the second smear ran through the tops of the
# example row ("the cat sat on the mat", "agents doing jobs", tops at y 153), a texture crossing readable text (I3).
SMEAR_W, SMEAR_R = 30, 0.25
SMEAR_REACH = R3((0.4 + 1.2 * SMEAR_R) * SMEAR_W)                       # 21 u
EXAMPLE_TOP = 153.0                                                       # tallest strokes of the example row (world y)
assert P2y + SMEAR_REACH <= EXAMPLE_TOP - 2, ('I3: the smear must stop above the example row', P2y + SMEAR_REACH)
assert abs(P2y - (125 + 139) / 2) <= 4, 'the eraser block (17 u tall) passes over the middle of the predict row (y 125-139)'
def erase_time(n):
    xs = [p[0] for p in n['points']]; ys = [p[1] for p in n['points']]; cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    if not (ER[0] <= cx <= ER[2] and ER[1] <= cy <= ER[3]): return None
    f = (cx - ER[0]) / (ER[2] - ER[0])
    return R3(te0 + 0.3 * f) if cy < (P1y + P2y) / 2 else R3(te0 + 0.3 + 0.3 * (1 - f))
# The eraser is the plate's own, on the rail (measured at the final framing: centre world (703.4, 273.8), 50.8 x 17.6 u).
# It is lifted from the rail, makes its two passes and is put back; while it is off the rail, a patch cloned from an
# empty stretch of the same rail (world x 540-595, same rows: plain slate and rail, out of the shafts) covers its spot,
# so there are never two erasers. U4-eraser's visible part is 62.6 x 20.6 u at a 64 u box, so a 52 u box matches it.
RAIL_E = (703.4, 273.8); ERASER_S = 52
t_lift, t_back = R3(te0 - 0.45), R3(te1 + 0.6)   # lifted while "live through it" is finished (the other hand), put back while the title begins
def via(a, b, f, lift):                          # an arc key between a and b (skill §4 arcs, 1/3 rule: no single move crosses > 1/3 of the frame)
    return [R3(a[0] + (b[0] - a[0]) * f), R3(a[1] + (b[1] - a[1]) * f - lift)]
# The passes run between the slate's edges less half the eraser's visible width (62.6/64 of its 52 u box) and 2 u: centred on
# the slate's edge it hung half over the wooden frame (gate 4e, film 153.0 s), which no hand does; the block still reaches
# within 2 u of each edge, so the whole erased region is wiped.
EH = R3(62.6 / 64 * ERASER_S / 2 + 2)
PASS_X = (R3(ER[0] + EH), R3(ER[2] - EH))
P_start, P_end = (PASS_X[0], P1y), (PASS_X[0], P2y)
k_out = [(t_lift, RAIL_E), (R3(t_lift + 0.15), via(RAIL_E, P_start, 0.33, 30)), (R3(t_lift + 0.3), via(RAIL_E, P_start, 0.66, 30)), (te0, P_start)]
k_back = [(te1, P_end), (R3(te1 + 0.2), via(P_end, RAIL_E, 0.33, 25)), (R3(te1 + 0.4), via(P_end, RAIL_E, 0.66, 25)), (t_back, RAIL_E)]
xs = [[t_, p_[0], 'inout'] for t_, p_ in k_out] + [[R3(te0 + 0.3), PASS_X[1], 'inout']] + [[t_, p_[0], 'inout'] for t_, p_ in k_back]
ys = [[t_, p_[1], 'inout'] for t_, p_ in k_out] + [[R3(te0 + 0.27), P1y], [R3(te0 + 0.33), P2y, 'inout']] + [[t_, p_[1], 'inout'] for t_, p_ in k_back[1:]]
xs[0] = xs[0][:2]; ys[0] = ys[0][:2]
# Each stroke is wiped when the eraser's felt reaches it, read from the eraser's own x track (its 'inout' keys), not from a
# linear sweep: the linear guess left "predict" whole under the felt for 0.1 s (film 150.25 s, T6 3.3:1 against the felt).
def _inout(v): return 4 * v ** 3 if v < .5 else 1 - (-2 * v + 2) ** 3 / 2      # the compiler's EASE.inout
def eraser_x(tt):
    for (a, xa, *_), (b, xb, *e) in zip(xs, xs[1:]):
        if a <= tt <= b: f = (tt - a) / (b - a); return xa + (xb - xa) * (_inout(f) if e and e[0] == 'inout' else f)
    return xs[-1][1]
FELT = R3(62.6 / 64 * ERASER_S / 2)              # half the eraser's visible width
def erase_time(n):
    xs_ = [p[0] for p in n['points']]; ys_ = [p[1] for p in n['points']]; cx, cy = sum(xs_) / len(xs_), sum(ys_) / len(ys_)
    if not (ER[0] <= cx <= ER[2] and ER[1] <= cy <= ER[3]): return None
    first = cy < (P1y + P2y) / 2; a, b = (te0, R3(te0 + 0.3)) if first else (R3(te0 + 0.3), te1)
    k = 0
    while a + k / 240 <= b:
        tt = a + k / 240; xe = eraser_x(tt)
        if (first and xe + FELT >= min(xs_)) or (not first and xe - FELT <= max(xs_)): return R3(tt)
        k += 1
    return R3(b)
for n in chalk:
    te = erase_time(n)
    if te is not None and n['time'][0] < te0:
        n['tracks'] = {**n.get('tracks', {}), 'opacity': [[te, 1], [R3(te + 0.08), 0.08, 'linear']]}
        n['_erased'] = 'ghost left at 8% where the eraser\'s felt passed (skill §7), timed from its x track'
eraser = {'id': 'eraser', 'type': 'image', 'space': 'world', 'time': [t_lift, R3(t_back + 0.05)], 'asset': 'U4-eraser', 'at': [-ERASER_S / 2, -ERASER_S / 2],
          'size': [ERASER_S, ERASER_S], 'z': 14, 'depth': {'d': 1}, 'tracks': {'x': xs, 'y': ys},
          '_why': 'the board\'s own eraser: lifted from the rail on keyed arcs, two passes (a hand wiping a board), put back; 52 u world = 88 u on screen, the plate eraser\'s size (I9 is for meaning-carrying objects; this one acts, the smears carry the idea)'}
# The plate's eraser sits felt-up on a thin wooden base; U4-eraser shows it as it wipes (wooden back to camera, felt
# edge to the board). So it doesn't swap looks where it leaves and rejoins the rail, the flight starts and ends with
# the plate's own eraser, cut from the plate's pixels (tools/cutout.py, polygon traced at 17.3 px/u: felt x 679.8-730.1,
# y 266.6-279.4, base to 282.9; world box below), and turns into the wiping view while it moves: a 0.15 s crossfade on
# the first and last arc segments (skill §4: the change happens in motion, under motion blur).
ERASER_PLATE_BOX = (678.299, 265.625, 53.125, 18.229)   # printed by tools/cutout.py: where it lands on its own pixels
TURN = 0.15
eraser['tracks']['opacity'] = [[t_lift, 0], [R3(t_lift + TURN), 1, 'inout'], [R3(t_back - TURN - 0.05), 1], [R3(t_back - 0.05), 0, 'inout']]
eraser_plate = {'id': 'eraser-plate', 'type': 'image', 'space': 'world', 'time': [t_lift, R3(t_back + 0.05)], 'asset': 'U4-eraser-plate',
                'at': [R3(ERASER_PLATE_BOX[0] - RAIL_E[0]), R3(ERASER_PLATE_BOX[1] - RAIL_E[1])], 'size': list(ERASER_PLATE_BOX[2:]), 'z': 14, 'depth': {'d': 1},
                'tracks': {'x': xs, 'y': ys, 'opacity': [[t_lift, 1], [R3(t_lift + TURN), 0, 'inout'], [R3(t_back - TURN - 0.05), 0], [R3(t_back - 0.05), 1, 'inout']]},
                '_why': 'the board\'s own eraser, cut from the plate, at both ends of its flight: no swap of looks where it leaves or rejoins the rail (I1)'}
assert abs(xs[-1][1] - RAIL_E[0]) < 1e-6 and abs(ys[-1][1] - RAIL_E[1]) < 1e-6, 'the eraser must land exactly where it was lifted from'
# While it is lifted, the eraser's spot is covered by the same plate cloned from an empty stretch of the rail (x 535-613,
# clear of the chalk at 616.7; measured on U4-classroom at 6 px/u). Measured on the plate: the eraser and its base span
# x 679.2-730.3, y 266.2-283.0, and the rail to its right (x 731.5-745) is 1.58 stops darker than to its left: the
# eraser's own cast shadow, so the patch covers it too and runs to the frame post (x 748). The plate's light falls off
# to the right (the slate is 0.29 stops darker right of the eraser than left of it), so each band (slate rows 259-275.5,
# rail rows 275.5-283.2) is two clones with a feathered seam: the left one graded to the left neighbour, the right one
# 0.29 stops lower. Grades are log2 of measured sRGB luminance ratios (the compiler's grade is CSS brightness on sRGB).
# Edges that meet the plate are feathered (image edgeFade on the crop): left 9-11 u, top 6 u; the right edge meets the
# frame post and the slate/rail seam meets the same rows in the source.
SRCX, PX0, PX1, PXM = 535.0, 670.0, 748.0, 703.0
def rail_patch(id_, x0, x1, y0, y1, stops, fade):
    return {'id': id_, 'type': 'image', 'space': 'world', 'time': [t_lift, R3(t_back + 0.02)], 'asset': 'U4-classroom', 'at': [x0, y0], 'size': [R3(x1 - x0), R3(y1 - y0)],
            'crop': [R3((SRCX + x0 - PX0) / 1000), R3(y0 / 562.5), R3((x1 - x0) / 1000), R3((y1 - y0) / 562.5)], 'grade': {'exposure': stops}, 'edgeFade': fade,
            'z': 1, 'depth': {'d': 1},
            '_why': 'the empty rail while its eraser is lifted: the same plate cloned from an empty stretch of the rail, eraser shadow included (I1: no fill colour stands in for a surface)'}
SLATE_L, RAIL_L, FALL = -0.30, -0.12, -0.29     # measured: slate src->left neighbour -0.296, rail -0.117; falloff left->right -0.29
patches = [rail_patch('rail-patch-slate', PX0, PXM + 10, 259.0, 275.5, SLATE_L, {'left': 0.2, 'top': 0.35}),
           rail_patch('rail-patch-slate-r', PXM, PX1, 259.0, 275.5, R3(SLATE_L + FALL), {'left': 0.25, 'top': 0.35}),
           rail_patch('rail-patch-rail', PX0, PXM + 10, 275.5, 283.2, RAIL_L, {'left': 0.2}),
           rail_patch('rail-patch-rail-r', PXM, PX1, 275.5, 283.2, R3(RAIL_L + FALL), {'left': 0.25})]
smears = [{'id': f'smear-{k}', 'type': 'path', 'space': 'world', 'time': [ta, END], 'points': pts, 'draw': [[ta, 0], [R3(ta + 0.3), 1, 'inout']],
           'brush': {'width': SMEAR_W, 'color': 'chalk', 'roughness': SMEAR_R, 'grain': 0.85, 'substrokes': 5, 'seed': 2100 + k}, 'tracks': {'opacity': [[ta, 0.09]]},
           'strokeRole': 'texture', 'z': 9, 'depth': {'d': 1}, '_why': 'erased smears stay where the eraser passed (skill §7); texture, not a stroke to read'}
          for k, (pts, ta) in enumerate([([[ER[0] + SMEAR_REACH, P1y], [ER[2] - SMEAR_REACH, P1y]], te0), ([[ER[2] - SMEAR_REACH, P2y], [ER[0] + SMEAR_REACH, P2y]], R3(te0 + 0.3))])]   # inset by the smear's reach: it stays on the slate (I11)
# the title: "3", the hero as the decimal point, then "2 Quadrillion Tokens" (T3 60 u on screen)
TS, TX, TY = W(60), X0, 118
t3 = R3(te1 + 0.05)
e_3 = chalk_write('title-3', '3', 60, [TX, TY], t3, 12.0, 'T3', 2300)
DOT = (R3(TX + STROKES['glyphs']['3']['adv'] * TS + 0.115 * TS), R3(TY - 0.066 * TS))
t_land = R3(e_3 + 0.35)
hero_end = {'id': 'hero-title', 'type': 'shape', 'shape': 'dot', 'space': 'world', 'time': [R3(e_3 - 0.1), END], 'z': 12, 'depth': {'d': 1},
            'at': [LX1, LY], **hero_dot(screen=True), 'streak': {'factor': 0.05, 'max': 20},
            'tracks': {'x': [[R3(e_3 - 0.1), 0], [t_land, R3(DOT[0] - LX1), 'signature']], 'y': [[R3(e_3 - 0.1), 0], [R3(e_3 + 0.12), -40, 'signature'], [t_land, R3(DOT[1] - LY), 'signature']],
                       'opacity': [[R3(e_3 - 0.1), 0], [R3(e_3 + 0.05), 1]]},
            '_why': 'PLAN §1 / 4.3: the hero leaves "today" on an arc (skill §4) and lands as the decimal point of the title'}
e_title = chalk_write('title-b', '2 Quadrillion Tokens', 60, [R3(TX + (STROKES['glyphs']['3']['adv'] + STROKES['glyphs']['.']['adv']) * TS), TY], R3(t_land + 0.05), 12.0, 'T3', 2400)
fade = {'id': 'fade-out', 'type': 'shape', 'shape': 'rect', 'space': 'frame', 'time': [R3(e_title + 1.5), END], 'z': 40, 'at': [0, 0], 'size': [1000, 562.5], 'fill': '#000000',
        'tracks': {'opacity': [[R3(e_title + 1.5), 0], [END, 1, 'in']]}, '_why': 'PLAN 4.3: hold 1.5 s on the title, then fade'}
assert END - (e_title + 1.5) >= 0.25, ('gaps.json tail too short for the 4.3 hold and fade', END, e_title)
# ---- the board's chalk writes (gate 4e: the board wrote itself, with no hand and no chalk) ----
# The left stick on the plate's rail (measured at 11.5 px/u: x 616.9-637.7, y 278.0-282.6) is lifted, rides the tip of
# every chalk stroke as the renderer draws it, travels between strokes and lines on lifted arcs (skill §4), and is put
# back on the rail during the title's hold. It leaves and lands as the plate's own stick (U4-chalk-plate, tools/cutout.py
# on U4-classroom) and turns into Codex's U4-chalk while it moves (0.15 s, as the eraser does); its rail spot is covered
# meanwhile by the same rail cloned from the empty stretch to its left. The eraser is the other hand's (4.3), so the
# chalk keeps writing while the eraser works. U4-chalk: the stick runs lower-left (worn end, measured contact pixel
# 52.6, 453.4 of 512) to upper-right, 561 px long: a right hand's writing angle, so it is drawn unrotated, at the rail
# stick's real length (21.7 u) -> a 19.8 u box (I1: the real object at the scene's scale).
CH_S = R3(21.7 * 512 / 561.4); CH_AT = [R3(-52.6 / 512 * CH_S), R3(-453.4 / 512 * CH_S)]
RAIL_C = (627.3, 280.3)                          # the rail stick's centre; the worn end rests at its left end
RAIL_TIP = (617.2, 281.0)
CH_PLATE_BOX = (615.799, 277.083, 22.917, 6.424)  # printed by tools/cutout.py
FPS = 30
def bez(x1, y1, x2, y2, x):                       # CSS cubic-bezier, as the compiler's easeFn: solve x(s) = x by bisection, return y(s)
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2; xm = 3 * (1 - m) ** 2 * m * x1 + 3 * (1 - m) * m * m * x2 + m ** 3
        lo, hi = (m, hi) if xm < x else (lo, m)
    m = (lo + hi) / 2; return 3 * (1 - m) ** 2 * m * y1 + 3 * (1 - m) * m * m * y2 + m ** 3
def tip_at(n, tt):                               # where the renderer's line ends at time tt (TYPES.path: pts[round(d*(n-1))])
    assert len(n['draw']) == 2, n['id']
    (a, _), (b, _1) = n['draw'][0][:2], n['draw'][-1][:2]; d = min(1, max(0, (tt - a) / (b - a))); P = n['points']
    ease = n['draw'][-1][2] if len(n['draw'][-1]) > 2 else 'smooth'
    assert ease in ('linear',) or ease in VIDEO['easings'], (n['id'], ease)   # the draw tracks here are linear or named beziers
    if ease != 'linear': d = bez(*VIDEO['easings'][ease], d)
    if n.get('curve') == 'smooth':               # the renderer resamples smooth curves; follow the polyline by arc length
        L = [0]; [L.append(L[-1] + math.dist(p, q)) for p, q in zip(P, P[1:])]; s = d * L[-1]
        k = next((i for i in range(1, len(P)) if L[i] >= s), len(P) - 1); f = (s - L[k - 1]) / ((L[k] - L[k - 1]) or 1)
        return [P[k - 1][0] + (P[k][0] - P[k - 1][0]) * f, P[k - 1][1] + (P[k][1] - P[k - 1][1]) * f]
    return P[max(1, round(d * (len(P) - 1)))]
strokes = sorted([n for n in chalk if n.get('draw') and n.get('strokeRole') != 'texture'], key=lambda n: n['draw'][0][0])
# The stick runs up-right from its tip (15.4 u across, 14.9 u up at 19.8 u), so left resting on a finished letter it lies
# across it (the "3" at film 150.5 s, T6 1.5:1). In a pen-up pause of REST_GAP or more it is drawn back by REST from the
# tip: the whole stick then sits below and right of the baseline it just wrote, clear of the letters (I3).
REST_GAP, REST = 0.25, (12.0, 15.0)
c_lift, c_down = R3(strokes[0]['draw'][0][0] - 0.6), R3(e_title + 0.25)
c_back = R3(c_down + 0.6); assert c_back <= R3(e_title + 1.5), 'the chalk is back on the rail before the fade (4.3 hold)'
# Gate 4j review variant (mode 'reach'): a pen-up move is made by the stick only when one hand can make it. Plate scale:
# the rail stick is 21.7 u for an 8 cm stick, so 271 world u per metre. A move is reachable when it has >= REACH_T and a
# mean speed <= REACH_V (minimum-jerk reaches peak at about 1.9x the mean, Flash & Hogan 1985; 1.2 m/s mean is a brisk
# arm move). A reachable move travels on a lifted arc with a key at least every third of the frame on screen (skill §4
# arcs and the 1/3 rule: 333 u on screen = 333 / ZB world u). An unreachable one is the hand leaving the board: the stick
# lifts towards the camera (scale up, fade) over the end of the line it is finishing, is not drawn while it travels, and
# comes back down onto the tip of the next line (gate 4j option c). The film (mode 'film') keeps the declared 1bbd260 keys.
U_PER_M, REACH_V, REACH_T, LIFT_T, LIFT_S = 271.0, 1.2, 0.25, 0.10, 1.15
THIRD_W = R3(1000 / 3 / ZB)
def stick_keys(mode, S_=None):
    S_ = S_ or strokes
    ck, leaves = [], []                          # ck: [t, x, y, ease]; leaves: (t_out_start, t_out, t_in, t_in_end)
    ck += [[c_lift, *RAIL_TIP, None], [R3(c_lift + 0.2), *via(RAIL_TIP, S_[0]['points'][0], 0.4, 18), 'inout']]
    busy, prev = -1, None
    grp = lambda m: m['id'].rsplit('-s', 1)[0] if m is not None else None   # the word or drawing a stroke belongs to
    for i, n in enumerate(S_):
        a, b = n['draw'][0][0], n['draw'][-1][0]
        if a < busy - 1e-3: continue             # drawn while another stroke is (the ticks while the timeline runs): the stick stays on the longer line
        busy, same, prev = b, grp(prev) == grp(n), n
        if ck[-1][0] < a - 1e-3:                 # pen up: an arc from where it is to the stroke's start (lift grows with distance, 2-14 u)
            p0 = ck[-1][1:3]; p1 = n['points'][0]; gap = a - ck[-1][0]; dist = math.dist(p0, p1)
            reach = gap >= REACH_T and dist / U_PER_M / gap <= REACH_V
            # s-codex-045: inside one word or drawing the hand stays on the board (a hop there is at most 90 u on screen,
            # under the 1/3 rule's 333 u); leaving between two strokes of the figure read as the chalk blinking at 9.4-9.8 s.
            # The hand leaves only between lines or drawings.
            if mode == 'reach' and i > 0 and not reach and not same and dist > 2 * REST[1]:   # i 0: the keyed arc up from the rail (above)
                leaves.append((R3(ck[-1][0] - LIFT_T), R3(ck[-1][0]), R3(a), R3(a + LIFT_T)))
                ck.append([R3(a), *p1, 'hold'])  # not drawn in between: it jumps while off the board
            elif gap >= REST_GAP:                # a real pause: the stick is drawn back off the letters (down-right, the way it points), waits, comes in
                t_off, t_on = R3(ck[-1][0] + 0.1), R3(a - 0.1)
                q0, q1 = [R3(p0[0] + REST[0]), R3(p0[1] + REST[1])], [R3(p1[0] + REST[0]), R3(p1[1] + REST[1])]
                ck.append([t_off, *q0, 'out'])
                if t_on > t_off + 1e-3:
                    if mode == 'reach':          # the long rest-to-rest move gets arc keys, at most a third of the frame apart on screen
                        m = max(1, math.ceil(math.dist(q0, q1) / THIRD_W))
                        lift = min(30, 4 + math.dist(q0, q1) * 0.08)
                        for k in range(1, m):
                            f = k / m; ck.append([R3(t_off + (t_on - t_off) * f), *via(q0, q1, f, lift * 4 * f * (1 - f)), 'inout'])
                    ck.append([t_on, *q1, 'inout'])
            elif gap >= 0.12: ck.append([R3(ck[-1][0] + gap / 2), *via(p0, p1, 0.5, min(14, 2 + dist * 0.08)), 'inout'])
            ck.append([R3(a), *p1, 'inout'])
        tt = max(a, ck[-1][0])                   # overlapping strokes (the timeline under its labels): one stick follows the later one
        while tt < b - 1e-6:
            tt = min(b, R3(tt + 1 / FPS)); ck.append([R3(tt), *tip_at(n, tt), 'linear'])
    ck += [[c_down, *ck[-1][1:3], 'hold'], [R3(c_down + 0.3), *via(ck[-1][1:3], RAIL_TIP, 0.6, 22), 'inout'], [c_back, *RAIL_TIP, 'inout']]
    _ck = [];  [_ck.append(k) for k in ck if not _ck or k[0] > _ck[-1][0] + 1e-4]
    assert abs(_ck[-1][1] - RAIL_TIP[0]) < 1e-6 and abs(_ck[-1][2] - RAIL_TIP[1]) < 1e-6, 'the chalk must land where it was lifted from'
    merged = []                                  # a line too short to land on between two leaves (< 2 x LIFT_T): the hand stays off for it
    for lv in leaves:
        if merged and lv[0] < merged[-1][3] + 1e-3: merged[-1] = (merged[-1][0], merged[-1][1], lv[2], lv[3])
        else: merged.append(lv)
    return _ck, merged                           # strictly increasing keys
CTURN = 0.15
def stick_nodes(mode, S_=None):
    ck, leaves = stick_keys(mode, S_)
    trk = lambda j: [[k[0], R3(k[j])] + ([k[3]] if k[3] else []) for k in ck]
    op = [[c_lift, 0], [R3(c_lift + CTURN), 1, 'inout']]
    sc = []
    for t0_, t1_, t2_, t3_ in leaves:            # exits ease in, entrances ease out (skill §4)
        assert t0_ >= op[-1][0] + 1e-3, ('4j: leaves overlap', t0_, op[-1])
        op += [[t0_, 1], [t1_, 0, 'in'], [t2_, 0], [t3_, 1, 'out']]
        sc += [[t0_, 1], [t1_, LIFT_S, 'in'], [t2_, LIFT_S], [t3_, 1, 'out']]
    op += [[R3(c_back - CTURN - 0.05), 1], [R3(c_back - 0.05), 0, 'inout']]
    st = {'x': trk(1), 'y': trk(2), 'opacity': op}
    if sc: st['scale'] = [[c_lift, 1]] + sc
    stick = {'id': 'chalk-stick', 'type': 'image', 'space': 'world', 'time': [c_lift, R3(c_back + 0.05)], 'asset': 'U4-chalk', 'at': CH_AT, 'size': [CH_S, CH_S],
             'z': 13, 'depth': {'d': 1}, 'tracks': st,
             '_why': 'gate 4e: the board\'s chalk writes; its worn end is on the tip of every line as it is drawn (I1: the real stick, at the rail stick\'s length)'
                     + ('; gate 4j variant: unreachable pen-up moves are the hand leaving the board (lift, fade, return on the next tip)' if mode == 'reach' else '')}
    plate = {'id': 'chalk-plate', 'type': 'image', 'space': 'world', 'time': [c_lift, R3(c_back + 0.05)], 'asset': 'U4-chalk-plate',
             'at': [R3(CH_PLATE_BOX[0] - RAIL_TIP[0]), R3(CH_PLATE_BOX[1] - RAIL_TIP[1])], 'size': list(CH_PLATE_BOX[2:]), 'z': 13, 'depth': {'d': 1},
             'tracks': {'x': trk(1), 'y': trk(2), 'opacity': [[c_lift, 1], [R3(c_lift + CTURN), 0, 'inout'], [R3(c_back - CTURN - 0.05), 0], [R3(c_back - 0.05), 1, 'inout']]},
             '_why': 'the rail\'s own stick, cut from the plate, where it leaves and rejoins the rail: no swap of looks at rest (I1)'}
    return stick, plate, ck, leaves
chalk_stick, chalk_plate, ck, _ = stick_nodes('film')
# The patch is opaque over the whole stick (x 616.9-637.7, y 278.0-282.6) and feathers only outside it: a first try with the
# feather over the stick's ends left its outline showing through (rail still at film 134.3 s).
CSRC, CPX, CPY, CPW, CPH = 580.0, 611.0, 275.5, 32.0, 9.5   # source: the empty rail left of the stick (x 580-616 measured clear), same rows
assert CSRC + CPW <= 616.5 and CPX + CPW * 0.12 <= 616.9 and CPX + CPW * 0.88 >= 637.7 and CPY + CPH * 0.15 <= 278.0 and CPY + CPH * 0.85 >= 282.6
chalk_patch = {'id': 'rail-patch-chalk', 'type': 'image', 'space': 'world', 'time': [c_lift, R3(c_back + 0.02)], 'asset': 'U4-classroom', 'at': [CPX, CPY], 'size': [CPW, CPH],
               'crop': [R3(CSRC / 1000), R3(CPY / 562.5), R3(CPW / 1000), R3(CPH / 562.5)], 'edgeFade': {'left': 0.12, 'right': 0.12, 'top': 0.15, 'bottom': 0.15},
               'z': 1, 'depth': {'d': 1}, '_why': 'the empty rail while its chalk is lifted: the same plate cloned from the rail to its left (I1)'}
nodes += chalk + [hero] + patches + [chalk_patch] + [eraser, eraser_plate, chalk_stick, chalk_plate, hero_end, fade] + smears

# ambient layer (PLAN §1: dust in the sun shafts). The first try (70 faint motes kept left of the board) was invisible at
# full size, so Unit 4 had only the writing moving (a slideshow smell). Now: motes fill the air of the left half of the
# room and are seen only where the window light falls (render.lightBands), as dust is. The shafts were measured on the
# plate at the final framing (hourly run 2026-11-29 08:45Z: luminance high-pass, projection angle with the most band
# contrast): bands run 28 deg below horizontal; bright across-band offsets (u from the frame origin) -60..-30, 45..120,
# 155..205, 235..295, 345..380; lit across frame x 0-520. No mote may cross writing (I3): each handwritten line's box
# (projected at the final framing, plus the brush) hides the motes inside it from its first stroke on (render.avoid).
def frame_box(pts, pad):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    X0_, Y0_ = (min(xs) - CAM_END[0]) * ZB + 500, (min(ys) - CAM_END[1]) * ZB + 281.25
    X1_, Y1_ = (max(xs) - CAM_END[0]) * ZB + 500, (max(ys) - CAM_END[1]) * ZB + 281.25
    return [R3(X0_ - pad), R3(Y0_ - pad), R3(X1_ - X0_ + 2 * pad), R3(Y1_ - Y0_ + 2 * pad)]
groups = {}
for n in chalk:
    if n.get('strokeRole') == 'texture': continue
    key = n['id'].rsplit('-s', 1)[0] if '-s' in n['id'] else n['id']
    g = groups.setdefault(key, {'pts': [], 't0': n['time'][0]}); g['pts'] += n['points']; g['t0'] = min(g['t0'], n['time'][0])
AVOID = [{'rect': frame_box(g['pts'], 4.4), 'time': [R3(g['t0'] - 0.2), END], '_id': k} for k, g in groups.items()]
NM = 260
dust = {'id': 'dust', 'type': 'swarm', 'space': 'frame', 'time': [0, END], 'z': 20, 'seed': 4417, 'step': 1 / 30,
        'populations': [{'id': 'M', 'count': NM, 'colors': ['cream'], 'weights': [1], 'size': [2.0, 4.0], 'blend': 'lighter',
                         'depthBands': [{'share': 0.55, 'size': 1.0, 'alpha': 0.75, 'parallax': 1.0}, {'share': 0.45, 'size': 0.6, 'alpha': 0.45, 'parallax': 0.8}]}],
        'sources': [{'id': 'src-motes', 'population': 'M', 'range': [0, NM], 'kind': 'field', 'at': 0,
                     'field': {'rect': [0, 20, 560, 525], 'seed': 77, 'noiseScale': 0.012, 'threshold': 0.3}}],
        'render': {'headingRate': 2, 'headingMinSpeed': 1,
                   'lightBands': {'angle': 28, 'origin': [0, 0], 'soft': 6, 'floor': 0.06, 'rect': [0, 0, 520, 562.5], 'rectSoft': 90,
                                  'bands': [[-60, 30], [45, 75], [155, 50], [235, 60], [345, 40]], 'twinkle': {'hz': 0.35, 'depth': 0.45}},
                   'avoid': {'margin': 8, 'rects': AVOID}},
        'phases': [{'id': 'drift', 'time': [0, END], 'members': {'population': 'all'},
                    'forces': {'noise': {'scale': 0.008, 'strength': 7, 'drift': 0.08}, 'maxSpeed': 10,
                               'contain': {'rect': [0, 20, 560, 525], 'strength': 6}}}],
        'tracks': {'opacity': [[0, 0], [R3(DOLLY[1] - 0.3), 0], [R3(DOLLY[1] + 0.5), 1, 'enter']]},
        '_why': 'ambient motion layer (skill §2, PLAN §1 Unit 4): the shafts were measured at the final framing, so the dust comes up as the push settles (during the push the frame-space bands would light motes where no light falls); dust lit only inside the measured sun shafts, slow (<= 10 u/s), hidden around every handwritten line (I3)'}
nodes.append(dust)

audio = [clip(u, c, 'voice', fadeIn=0.01, fadeOut=0.02) for c in ['L24', 'L25']]
# The score is 150.0 s (resolve decays to 149.69) but this unit needs source time to 152.17 (Codex s-codex-029: silent
# from board time 22.60 while the title is still being written). A9: one whole bar is played twice instead. The bars
# here (measured, keys attacks; one pad chord per bar): D 127.40, Bm 130.92, G 134.46, A 138.03, F#m 141.48, D 145.00.
# The Bm bar is the most self-continuous (pad chroma, end vs own start 0.987; full mix 0.30, the highest of the five),
# so the order becomes D Bm Bm G A F#m -> D, and the final D lands one bar (3.54 s) later: on the title's first chalk
# stroke, after the eraser, with its decay under the title to the unit's end.
MUSIC_BAR = (music_downbeat(130.92), music_downbeat(134.46))
audio += music_bar_repeat(u, MUSIC_GAIN, MUSIC_BAR, gainTrack=MUSIC_RISE)
_final_D = R3(music_downbeat(145.0) - MUSIC_SHIFT - U4_START + (MUSIC_BAR[1] - MUSIC_BAR[0]))   # unit time of the cadence
assert _final_D < END - 3.0, ('A9: the cadence must ring >= 3 s before the end', _final_D, END)

# ---- chalk and eraser sound (PLAN 4.1-4.3 ♪, P5): Codex's recorded chalk-on-slate phrases, taps and eraser ----
# P5: r2's chalk read as crumpling paper and buried the speech. These files measure as noise (spectral flatness
# 0.40-0.65, A7) and are placed on the writing they belong to: a phrase starts with a line's first stroke and is
# trimmed to the line's writing time. Gains come from measured levels (lib.wav_level, lib.clip_level), never by ear:
#   under speech (any overlap within 0.3 s of a voiced span): 24 dB under that line's loudest short-term level (A3 >= 20; at 22 audioqa measured L24 at 19.8 dB, as its frames compare the effect against quieter words);
#   in a speech gap: 14 dB under the narration (A5: a gap effect stays >= 10 dB under the narration; margin 4 dB).
AUD = 'assets/audio'
NARR = {c: clip_level(c) for c in ['L24', 'L25']}
SPEECH = [(t(L24s), t(L24e), 'L24'), (t(L25s), t(L25e), 'L25')]
# The delivered chalk files carry energy no chalk makes: phrases 1-4 hold 48-63% of their power below 100 Hz (rumble),
# and the taps sit on a DC offset of -0.03 to -0.09 (a thump at onset and release). Every Unit 4 effect is played
# through a 120 Hz high-pass (clip `filter`), and its gain is set on the filtered level.
FX_LO = 120
def fx_gain(name, a, b, under_db=24, gap_db=14):
    lvl = wav_level(f'units/04-board/{AUD}/{name}.wav', lo=FX_LO)[1]
    for s0, s1, cid in SPEECH:
        if a < s1 + 0.3 and b > s0 - 0.3: return R3(NARR[cid] - under_db - lvl), cid
    return R3(min(NARR.values()) - gap_db - lvl), 'gap'
PHRASES = sorted((wav_level(f'units/04-board/{AUD}/sfx-chalk-phrase-{k}.wav')[0], f'sfx-chalk-phrase-{k}') for k in range(1, 7))
FX_LOG = []
def fx(name, a, dur=None, why=''):
    full = wav_level(f'units/04-board/{AUD}/{name}.wav')[0]; d = min(full, dur) if dur else full
    g, where = fx_gain(name, a, a + d)
    c = {'id': f'{name}@{R3(a)}', 'asset': f'{AUD}/{name}.wav', 'at': R3(a), 'gain_dB': g, 'bus': 'fx', 'filter': {'lo': FX_LO}, '_rule': 'A3' if where != 'gap' else 'A5', '_why': why}
    if dur and dur < full: c['to'] = R3(d); c['fadeOut'] = 0.06
    audio.append(c); FX_LOG.append((c['id'], where, g))
USED = {}
writes = WRITES + [('arrow', R3(t_another), R3(t_another + 0.5)), ('timeline', t_line, R3(t_line + 0.6))]
for k, (wid, a, b) in enumerate(sorted(writes, key=lambda w: w[1])):
    d = R3(b - a + 0.08)                       # the last stroke's tail
    fits = [n for L, n in PHRASES if L >= d] or [PHRASES[-1][1]]
    pick = min(fits, key=lambda n: (USED.get(n, 0), n)); USED[pick] = USED.get(pick, 0) + 1   # the least-used phrase that covers the line: no audible loop
    fx(pick, a, d, f'chalk on slate while "{wid}" is written')
fx('sfx-chalk-tap-2', R3(t_another + 0.5), why='the arrow head lands')
fx('sfx-chalk-tap-1', t_land, why='the hero lands as the title\'s decimal point (4.3)')
fx('sfx-eraser', R3(te0 - 0.05), why='the eraser\'s two passes (4.3), in the gap after L25')

unit = {'id': u.id, 'title': 'Unit 4 · the morning classroom and the board (PLAN 4.1-4.3)', 'duration': END, 'copy': 'assets/copy.json',
        'assets': {**ASSETS, 'copy': {'src': 'assets/copy.json', 'kind': 'copy'}},
        'cues': {'L24': t(L24s), 'L25': t(L25s), 'end': END}, 'camera': cam, 'audio': audio,
        'duck': [{'bus': 'music', 'under': 'voice', 'depth_dB': -9, 'attack': 0.05, 'release': 0.4, 'threshold_dB': -40, '_rule': 'A4'}],
        'scenes': [{'id': 'classroom', 'time': [0, END], 'nodes': nodes}]}
write(U / 'assets/copy.json', {}); write(U / 'unit.json', unit)

# Ending A/B (s-codex-032, s-codex-038): the B side is this same unit with only the score swapped for Codex's t01
# arrangement of the repeated bar, so the picture, effects, voice and ducking are identical and the score is the only
# perceptible change for Hadi's choice. Derived here on every build; never edit unit-ending-t01.json by hand.
B = json.loads(json.dumps(unit))
main_music = next(c for c in audio if c['id'] == 'music')
B['title'] = unit['title'] + ' — ending A/B: Codex t01 score (s-codex-032); picture and effects identical to unit.json (s-codex-038)'
B['audio'] = [{'id': 'music', 'asset': '../../assets/audio/U4-score-ending-t01-mix.wav', 'at': 0.0, 'from': 0.0, 'to': END, 'fadeOut': 1.5,
               'gain_dB': main_music['gain_dB'], 'bus': 'music', 'gainTrack': main_music['gainTrack'],
               '_rule': 'A9 (Codex t01 arrangement of the repeated bar, s-codex-032), A4 (level, same gain and offsets as side A)'}] + \
             [c for c in audio if c.get('bus') != 'music']
write(U / 'unit-ending-t01.json', B)
for row in FX_LOG: print('fx', *row)

# Gate 4j review variant (option c, for Hadi's direction; the declared film keeps unit.json): only the chalk stick's
# pen-up moves change. Derived here on every build; never edit unit-stick.json by hand.
# 4k (and 4j option b): the timeline is drawn right to left at a hand's speed. It starts where the sketch ended (0.26 m
# away, reached in REACH_T at <= REACH_V), runs back over the narration's "trace ... back to" until just before "2017" is
# said, and ends where "2017" is written, so that reach is gone. Drawn this way it is 1.62 m in about 1.4 s (1.2 m/s
# mean), against 0.60 s (2.7 m/s) in the film. Ticks drop as the tip passes them (one hand: the stick stays on the line).
TL = next(n for n in chalk if n['id'] == 'timeline')
tl0 = R3(max(t_trace, e_sk + REACH_T)); tl1 = R3(t_2017 - 0.05)
assert (LX1 - LX0) / U_PER_M / (tl1 - tl0) <= REACH_V * 1.0 + 1e-3, ('4k: the line is still faster than a hand', (LX1 - LX0) / U_PER_M / (tl1 - tl0))
TLv = {**json.loads(json.dumps(TL)), 'time': [tl0, END], 'points': TL['points'][::-1], 'draw': [[tl0, 0], [tl1, 1, 'signature']],
       '_why': 'PLAN 4.2 / P11: a hand-drawn timeline, 5 u on screen (L4); gate 4k variant: drawn right to left from the sketch back to where 2017 is written, at a hand\'s speed'}
VAR_NODES = {'timeline': TLv}
for i in range(5):
    tk = next(n for n in chalk if n['id'] == f'tick-{i}'); x = tk['points'][0][0]
    k = 0
    while tip_at(TLv, tl0 + k / 240)[0] > x and tl0 + k / 240 < tl1: k += 1
    tt = R3(tl0 + k / 240 + 0.03)
    VAR_NODES[tk['id']] = {**json.loads(json.dumps(tk)), 'time': [tt, END], 'draw': [[tt, 0], [R3(tt + 0.08), 1, 'linear']]}
strokes_v = sorted([VAR_NODES.get(n['id'], n) for n in strokes], key=lambda n: n['draw'][0][0])
V_stick, V_plate, V_ck, V_leaves = stick_nodes('reach', strokes_v)
VAR_NODES.update({'chalk-stick': V_stick, 'chalk-plate': V_plate})
V = json.loads(json.dumps(unit)); V['title'] = unit['title'] + ' — gate 4j/4k variant: the hand leaves the board on reaches it cannot make; the timeline drawn right to left at a hand\'s speed'
def _swap(o):
    if isinstance(o, list): return [_swap(x) for x in o]
    if isinstance(o, dict):
        if o.get('id') in VAR_NODES: return json.loads(json.dumps(VAR_NODES[o['id']]))
        return {k: _swap(v) for k, v in o.items()}
    return o
V = _swap(V); assert json.dumps(V).count('"chalk-stick"') == 1
# The timeline's chalk sound follows its new draw (A3/A5 levels from the same fx(), placed on the variant's line).
old = [c for c in V['audio'] if c.get('_why') == 'chalk on slate while "timeline" is written']; assert len(old) == 1
dv = R3(tl1 - tl0 + 0.08); fitv = [n for L, n in PHRASES if L >= dv] or [PHRASES[-1][1]]
fx(min(fitv, key=lambda n: (USED.get(n, 0), n)), tl0, dv, 'chalk on slate while "timeline" is written (gate 4k variant: right to left, at a hand\'s speed)')
V['audio'] = [c for c in V['audio'] if c is not old[0] and c != old[0]] + [audio.pop()]
write(U / 'unit-stick.json', V)
def _moves(keys):                                # on-screen speed of every visible key-to-key move (u/s, world x ZB)
    out = []
    for k0, k1 in zip(keys, keys[1:]):
        d = math.dist(k0[1:3], k1[1:3]) * ZB; dt = k1[0] - k0[0]
        if d > 1: out.append((k0[0], k1[0], R3(d), R3(d / dt)))
    return out
hidden = lambda t0_, t1_: any(a_ <= t0_ + 1e-3 and t1_ <= d_ + 1e-3 and t0_ >= b_ - 1e-3 and t1_ <= c_ + 1e-3 for a_, b_, c_, d_ in V_leaves)
for name, keys, lv in (('film', ck, []), ('reach', V_ck, V_leaves)):
    mv = [m for m in _moves(keys) if not (lv and hidden(m[0], m[1]))]
    worst = sorted(mv, key=lambda m: -m[3])[:3]; big = [m for m in mv if m[2] > 1000 / 3]
    print(f'4j {name}: leaves {len(lv)}; visible moves > 1/3 frame in one key: {len(big)}; fastest visible (t0, t1, u, u/s): {worst}')
print('4j leaves (fade-out start, gone, back, settled):', V_leaves)
print(f'4.3 title done {e_title}, end {END}; 4.2 promises end {e_live}; ' + f'unit 4 film {U4_START} - {END_FILM} ({END} s); dolly {DOLLY}; zoom {ZB}; writing ends {e4} (trace at {t(word("L25", "trace"))}); sketch {t_sk}-{e_sk}')
