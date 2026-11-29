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
MUSIC_GAIN = -19.5   # measured below with tools/audioqa.py on this unit's mix (A4)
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
e4 = chalk_write('agents', 'agents doing jobs', 34, [R3(AX1 + 14), ROW['boxes']], R3(max(t_agentic, e3 + 0.05)), 9.0, 'T1', 900)   # T1 34 u, at "agentic"
assert e4 <= t(L25s), ('the right box must be written before L25', e4)

# ---- 4.2: the timeline and the series' three promises (PLAN 4.2, revised to the handwriting budget) ----
t_trace, t_2017, t_today = t(word('L25', 'trace')), t(word('L25', 'twenty')), t(word('L25', 'today'))
t_und, t_use, t_live = t(word('L25', 'understanding')), t(word('L25', 'use')), t(word('L25', 'live'))
LX0, LX1, LY = X0, 730.0, ROW['line']
line_draw = [[R3(t_trace), 0], [R3(t_trace + 0.6), 1, 'enter']]
chalk.append({'id': 'timeline', 'type': 'path', 'space': 'world', 'time': [R3(t_trace), END],
              'points': [[LX0, LY], [R3(LX0 + (LX1 - LX0) * 0.35), LY - 1.2], [R3(LX0 + (LX1 - LX0) * 0.7), LY + 0.8], [LX1, LY]], 'curve': 'smooth',
              'draw': line_draw, 'brush': {**BRUSH(1100), 'width': R3(5 / ZB)}, 'strokeRole': 'primary', 'z': 10, 'depth': {'d': 1},
              '_why': 'PLAN 4.2 / P11: a hand-drawn timeline, 5 u on screen (L4), drawn left to right at "trace"'})
for i in range(5):   # five unlabeled milestone ticks, each dropped as the line passes it
    f = (i + 0.5) / 5; x = R3(LX0 + (LX1 - LX0) * f); tt = R3(t_trace + 0.6 * f + 0.05)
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
        'at': [LX0, LY], 'radius': R3(4 / ZB), 'fill': 'heroAmber', 'halo': {'radius': R3(10 / ZB), 'color': 'heroAmber'},
        'tracks': {'x': [[R3(t_2017), 0], [R3(t_today), R3(LX1 - LX0), 'signature']], 'opacity': [[R3(t_2017), 0], [R3(t_2017 + 0.15), 1], [R3(t_today + 0.3), 1], [R3(t_today + 0.6), 0, 'exit']]},
        '_why': 'PLAN §1 character: the hero runs the line from 2017 to today as the words are said (PLAN 4.2)'}

# ---- 4.3: the eraser clears the upper left, and the chalk title is written there (PLAN 4.3) ----
ER = (SLATE[0], SLATE[1], SLATE[2], 150.0)    # erased region: the title, both boxes and the arrow, across the board
te0 = R3(e_live + 0.1); te1 = R3(te0 + 0.6)
P1y, P2y = 86, 136                            # two passes: left to right along the title row, back along the boxes row
def erase_time(n):
    xs = [p[0] for p in n['points']]; ys = [p[1] for p in n['points']]; cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    if not (ER[0] <= cx <= ER[2] and ER[1] <= cy <= ER[3]): return None
    f = (cx - ER[0]) / (ER[2] - ER[0])
    return R3(te0 + 0.3 * f) if cy < (P1y + P2y) / 2 else R3(te0 + 0.3 + 0.3 * (1 - f))
for n in chalk:
    te = erase_time(n)
    if te is not None and n['time'][0] < te0:
        n['tracks'] = {**n.get('tracks', {}), 'opacity': [[te, 1], [R3(te + 0.08), 0.08, 'linear']]}
        n['_erased'] = 'ghost left at 8% where the eraser passed (skill §7)'
ERASER_S = 64
eraser = {'id': 'eraser', 'type': 'image', 'space': 'world', 'time': [R3(te0 - 0.15), R3(te1 + 0.2)], 'asset': 'U4-eraser', 'at': [ER[0] - ERASER_S / 2, P1y - ERASER_S / 2],
          'size': [ERASER_S, ERASER_S], 'z': 14, 'depth': {'d': 1},
          'tracks': {'x': [[te0, 0], [R3(te0 + 0.3), ER[2] - ER[0], 'inout'], [te1, 0, 'inout']], 'y': [[R3(te0 + 0.27), 0], [R3(te0 + 0.33), P2y - P1y, 'inout']],
                     'opacity': [[R3(te0 - 0.15), 0], [te0, 1], [te1, 1], [R3(te1 + 0.2), 0]]},
          '_why': 'the photographed eraser makes two passes (a hand wiping a board); 64 u world = 108 u on screen (I9 >= 112 is for meaning-carrying objects; this one acts, the smears carry the idea)'}
smears = [{'id': f'smear-{k}', 'type': 'path', 'space': 'world', 'time': [ta, END], 'points': pts, 'draw': [[ta, 0], [R3(ta + 0.3), 1, 'inout']],
           'brush': {'width': 34, 'color': 'chalk', 'roughness': 0.5, 'grain': 0.85, 'substrokes': 5, 'seed': 2100 + k}, 'tracks': {'opacity': [[ta, 0.09]]},
           'strokeRole': 'texture', 'z': 9, 'depth': {'d': 1}, '_why': 'erased smears stay where the eraser passed (skill §7); texture, not a stroke to read'}
          for k, (pts, ta) in enumerate([([[ER[0] + 18, P1y], [ER[2] - 18, P1y]], te0), ([[ER[2] - 18, P2y], [ER[0] + 18, P2y]], R3(te0 + 0.3))])]   # inset by half the 34 u brush: the smear stays on the slate (I11)
# the title: "3", the hero as the decimal point, then "2 Quadrillion Tokens" (T3 60 u on screen)
TS, TX, TY = W(60), X0, 118
t3 = R3(te1 + 0.05)
e_3 = chalk_write('title-3', '3', 60, [TX, TY], t3, 12.0, 'T3', 2300)
DOT = (R3(TX + STROKES['glyphs']['3']['adv'] * TS + 0.115 * TS), R3(TY - 0.066 * TS))
t_land = R3(e_3 + 0.35)
hero_end = {'id': 'hero-title', 'type': 'shape', 'shape': 'dot', 'space': 'world', 'time': [R3(e_3 - 0.1), END], 'z': 12, 'depth': {'d': 1},
            'at': [LX1, LY], 'radius': R3(4 / ZB), 'fill': 'heroAmber', 'halo': {'radius': R3(10 / ZB), 'color': 'heroAmber'}, 'streak': {'factor': 0.05, 'max': 20},
            'tracks': {'x': [[R3(e_3 - 0.1), 0], [t_land, R3(DOT[0] - LX1), 'signature']], 'y': [[R3(e_3 - 0.1), 0], [R3(e_3 + 0.12), -40, 'signature'], [t_land, R3(DOT[1] - LY), 'signature']],
                       'opacity': [[R3(e_3 - 0.1), 0], [R3(e_3 + 0.05), 1]]},
            '_why': 'PLAN §1 / 4.3: the hero leaves "today" on an arc (skill §4) and lands as the decimal point of the title'}
e_title = chalk_write('title-b', '2 Quadrillion Tokens', 60, [R3(TX + (STROKES['glyphs']['3']['adv'] + STROKES['glyphs']['.']['adv']) * TS), TY], R3(t_land + 0.05), 12.0, 'T3', 2400)
fade = {'id': 'fade-out', 'type': 'shape', 'shape': 'rect', 'space': 'frame', 'time': [R3(e_title + 1.5), END], 'z': 40, 'at': [0, 0], 'size': [1000, 562.5], 'fill': '#000000',
        'tracks': {'opacity': [[R3(e_title + 1.5), 0], [END, 1, 'in']]}, '_why': 'PLAN 4.3: hold 1.5 s on the title, then fade'}
assert END - (e_title + 1.5) >= 0.25, ('gaps.json tail too short for the 4.3 hold and fade', END, e_title)
nodes += chalk + [hero, eraser, hero_end, fade] + smears

# ambient layer (PLAN §1: dust in the sun shafts): motes drift slowly in the window light on the left, in front of the board
NM = 70
dust = {'id': 'dust', 'type': 'swarm', 'space': 'frame', 'time': [0, END], 'z': 20, 'seed': 4417, 'step': 1 / 30,
        'populations': [{'id': 'M', 'count': NM, 'colors': ['cream'], 'weights': [1], 'size': [1.6, 3.2],
                         'depthBands': [{'share': 0.6, 'size': 1.0, 'alpha': 0.5, 'parallax': 1.0}, {'share': 0.4, 'size': 0.6, 'alpha': 0.3, 'parallax': 0.8}]}],
        'sources': [{'id': 'src-motes', 'population': 'M', 'range': [0, NM], 'kind': 'field', 'at': 0,
                     'field': {'rect': [0, 30, 115, 500], 'seed': 77, 'noiseScale': 0.012, 'threshold': 0.45}}],
        'render': {'headingRate': 2, 'headingMinSpeed': 1},
        'phases': [{'id': 'drift', 'time': [0, END], 'members': {'population': 'all'},
                    'forces': {'noise': {'scale': 0.008, 'strength': 6, 'drift': 0.08}, 'maxSpeed': 9}}],
        '_why': 'ambient motion layer (skill §2, PLAN §1 Unit 4): dust lit by the window shafts, slow (<= 9 u/s), faint, kept left of the writing (frame x < 125) so no mote crosses text (I3)'}
nodes.append(dust)

audio = [clip(u, c, 'voice', fadeIn=0.01, fadeOut=0.02) for c in ['L24', 'L25']]
audio.append(music_clip(u, MUSIC_GAIN))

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
writes = WRITES + [('arrow', R3(t_another), R3(t_another + 0.5)), ('timeline', R3(t_trace), R3(t_trace + 0.6))]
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
for row in FX_LOG: print('fx', *row)
print(f'4.3 title done {e_title}, end {END}; 4.2 promises end {e_live}; ' + f'unit 4 film {U4_START} - {END_FILM} ({END} s); dolly {DOLLY}; zoom {ZB}; writing ends {e4} (L25 at {t(L25s)})')
