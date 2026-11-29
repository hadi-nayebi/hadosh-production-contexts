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
ASSETS = {i: SRC(i) for i in ['U4-classroom', 'U4-desks-foreground', 'U4-chalk', 'U4-eraser']}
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
 {'id': 'desks-fg', 'type': 'image', 'space': 'world', 'time': [0, R3(DOLLY[1] + 0.1)], 'asset': 'U4-desks-foreground', 'at': [0, 330], 'size': [1000, 243.1], 'depth': {'d': 0.6}, 'z': 5,
  '_why': 'I8 foreground plane: a nearer row of desks, d 0.6, so it grows and slides out of the bottom of frame fastest during the dolly (parallax, relative scale)'},
 {'id': 'flare-out', 'type': 'shape', 'shape': 'rect', 'space': 'frame', 'time': [0, 0.6], 'z': 30, 'at': [0, 0], 'size': [1000, 562.5], 'blend': 'add',
  'fill': {'radial': {'center': [500, 258], 'stops': [[0, '#FFE2B0'], [1, '#FFB547']]}}, 'tracks': {'opacity': [[0, 1], [0.6, 0, 'exit']]},
  '_why': 'the dawn flare that ended Unit 3 resolves into the morning classroom (PLAN §1 handover)'},
]

# ---- 4.1: the board is handwritten in chalk (L4: strokes >= 4 u effective; text tiers on size x zoom) ----
BRUSH = lambda seed: {'width': R3(4.4 / ZB), 'color': 'chalk', 'roughness': 0.35, 'grain': 0.55, 'substrokes': 3, 'seed': seed}   # 4.4 u on screen (L4 >= 4)
W = lambda eff: R3(eff / ZB)                   # world size for an effective (on-screen) size
chalk = []
def chalk_write(id_, s, eff, at, t0, cps, tier, seed):
    ns, e = chalk_text(id_, s, STROKES, W(eff), at, t0, cps=cps, tier=tier, zoom=ZB, time_end=END, brush=BRUSH(seed))
    for k, n in enumerate(ns): n['brush'] = {**n['brush'], 'seed': seed + k}; n['z'] = 10; n['depth'] = {'d': 1}
    chalk.extend(ns); return e
X0 = SLATE[0] + 22
e1 = chalk_write('series', 'In this series', 48, [X0, 100], t_series, 9.0, 'T3', 100)                     # PLAN 4.1: T3 48 u, top left, at "series"
e2 = chalk_write('predict', 'predict the next word', 34, [X0, 160], t_one, 9.5, 'T1', 300)               # T1 34 u, at "one"
assert e2 <= t_another + 0.05, ('the left box must be written before "another"', e2, t_another)
# the arrow at "another" (PLAN 4.1: 5 u on screen), drawn left to right then its head
AX0, AX1, AY = R3(X0 + 196), R3(X0 + 238), 152
chalk += [{'id': 'arrow', 'type': 'path', 'space': 'world', 'time': [R3(t_another), END], 'points': [[AX0, AY], [R3((AX0 + AX1) / 2), AY - 1.5], [AX1, AY]], 'curve': 'smooth',
           'draw': [[R3(t_another), 0], [R3(t_another + 0.3), 1, 'enter']], 'brush': {**BRUSH(500), 'width': R3(5 / ZB)}, 'strokeRole': 'primary', 'z': 10, 'depth': {'d': 1},
           '_why': 'L4 / PLAN 4.1: 5 u on screen'},
          {'id': 'arrow-head', 'type': 'path', 'space': 'world', 'time': [R3(t_another + 0.32), END], 'points': [[AX1 - 8, AY - 7], [AX1, AY], [AX1 - 8, AY + 7]],
           'draw': [[R3(t_another + 0.32), 0], [R3(t_another + 0.5), 1, 'linear']], 'brush': {**BRUSH(510), 'width': R3(5 / ZB)}, 'strokeRole': 'primary', 'z': 10, 'depth': {'d': 1}}]
e3 = chalk_write('example', 'the cat sat on the mat', 27, [X0, 195], R3(t_pred2 - 0.1), 12.0, 'T2', 700)   # T2 27 u, while "predicting the next word" is said again
e4 = chalk_write('agents', 'agents doing jobs', 34, [R3(AX1 + 14), 160], R3(max(t_agentic, e3 + 0.05)), 9.0, 'T1', 900)   # T1 34 u, at "agentic"
assert e4 <= t(L25s), ('the right box must be written before L25', e4)
nodes += chalk

audio = [clip(u, c, 'voice', fadeIn=0.01, fadeOut=0.02) for c in ['L24', 'L25']]
audio.append(music_clip(u, -19.5))   # Unit 3's measured gain; Unit 4's own A3/A4 check is the mix item (WORKLOG 17)

unit = {'id': u.id, 'title': 'Unit 4 · the morning classroom and the board (PLAN 4.1-4.3)', 'duration': END, 'copy': 'assets/copy.json',
        'assets': {**ASSETS, 'copy': {'src': 'assets/copy.json', 'kind': 'copy'}},
        'cues': {'L24': t(L24s), 'L25': t(L25s), 'end': END}, 'camera': cam, 'audio': audio,
        'duck': [{'bus': 'music', 'under': 'voice', 'depth_dB': -9, 'attack': 0.05, 'release': 0.4, 'threshold_dB': -40, '_rule': 'A4'}],
        'scenes': [{'id': 'classroom', 'time': [0, END], 'nodes': nodes}]}
write(U / 'assets/copy.json', {}); write(U / 'unit.json', unit)
print(f'unit 4 film {U4_START} - {END_FILM} ({END} s); dolly {DOLLY}; zoom {ZB}; writing ends {e4} (L25 at {t(L25s)})')
