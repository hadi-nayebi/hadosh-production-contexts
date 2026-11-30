#!/usr/bin/env python3
"""Unit 3 (Origin), r3: PLAN.md beats 3.1-3.6. Writes units/03-origin/room.json and desk.json.

Split like Unit 1. room.json: the library reading room at night establishes during "What set this in
motion?", the hero flies in through the arched window at "trail", and the camera pushes in to the desk
(beat 3.1, first half). desk.json: the desk under the banker's lamp (3.1-3.5), then the pull back out
into the same reading room (the opening push backwards, gate 4b) at "vast collections of text" (3.6), where
the tokens rise from its shelves as a flock (P18), and the hero rises to the window as dawn floods in.

Boundaries: each unit opens 0.75 s before its first line (as Unit 1's sky -> Unit 2), so Unit 3 starts at
L18 - 0.75 and ends at L24 - 0.75. The room->desk handoff is a push-through: the last 0.35 s of room.json
dissolves into the desk plate as the desk camera first sees it, so the cut has a shared element.
All sizes cite STANDARDS (T1-T3 effective, L2, I2, I9); timings are measured word onsets (beats.json).
"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from lib import *

U = CUT / 'units/03-origin'
L18s, L18e = speech('L18'); L19s, L19e = speech('L19'); L20s, L20e = speech('L20'); L21s, L21e = speech('L21')
L22s, L22e = speech('L22'); L23s, L23e = speech('L23'); L24s = speech('L24')[0]
U3_START, U3_END = R3(L18s - 0.75), R3(L24s - 0.75)
HANDOFF = R3(word('L18', 'trail') + 0.62)                 # the push lands on the desk just after "trail" (3.1)
room_u, desk_u = Unit('u3-room', U3_START, HANDOFF), Unit('u3-desk', HANDOFF, U3_END)
r, d = room_u.t, desk_u.t
SRC = lambda i: img_src('units/03-origin', i)
IDS = ['U3-reading-room', 'U3-desk', 'U3-lamp-cone', 'U3-paper-folded', 'U3-paper-half', 'U3-paper-open-clean', 'U3-dictionary-closed',
       'U3-dictionary-open', 'U3-tile', 'U3-tile-glow', 'U3-stamp', 'U3-ink-mark', 'U3-block-1', 'U3-block-2', 'U3-block-3',
       ]
ASSETS = {i: SRC(i) for i in IDS}
ASSETS['U1-starling-sheet'] = {'src': '../01-scale/assets/img/U1-starling-sheet.png', 'kind': 'image'}
SFX = lambda i, at, g: {'id': f'{i}@{at}', 'asset': f'assets/audio/{i}.wav', 'at': R3(at), 'gain_dB': g, 'bus': 'fx'}
def clip_level(cid):
    """Loudest short-term level (dBFS, 400 ms) of a narration clip as played: its own file, or its span of the master."""
    import numpy as np, wave, tempfile
    b = BEATS[cid]; path = b['asset'].replace('../../', '')
    if b.get('from') is None: return wav_level(path)[1]
    with wave.open(str(CUT / path)) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth(); w.setpos(int(b['from'] * sr)); raw = w.readframes(int((b['to'] - b['from']) * sr))
    tmp = tempfile.NamedTemporaryFile(suffix='.wav', delete=False).name
    with wave.open(tmp, 'wb') as o: o.setnchannels(ch); o.setsampwidth(sw); o.setframerate(sr); o.writeframes(raw)
    return wav_level(tmp)[1]
NARR = {c: clip_level(c) for c in ['L18', 'L19', 'L21']}
def fx_under(name, clip_id):
    """An effect that lands inside speech: its loudest short-term level 22 dB under that line (A3 >= 20, A5)."""
    return R3(NARR[clip_id] - 22 - wav_level(f'units/03-origin/assets/audio/{name}.wav')[1])
# Measured with tools/audioqa.py on this unit's mix (A3 >= 20, A4 22 under speech): at Unit 1's -15 the score's warm
# Unit 3 section sat only 16.9 dB under L18 and 19.8 under L20. -19.5 puts every line at 20-27 dB.
MUSIC_GAIN_ROOM = MUSIC_GAIN = -19.5   # one gain across the room->desk cut, so the score does not step
DUCK = [{'bus': 'music', 'under': 'voice', 'depth_dB': -9, 'attack': 0.05, 'release': 0.4, 'threshold_dB': -40, '_rule': 'A4'}]
COPY = {}
def text(id_, key, s, font, size, tier, color, at, t0, t1, ink=False, rot=0, rise=8, **kw):
    """A readable text node with the film's entrance (rise + fade, 18 frames, enter easing) and a 0.3 s exit."""
    COPY[key] = s
    n = {'id': id_, 'type': 'text', 'copy': key, 'font': font, 'size': size, 'color': color, 'align': kw.pop('align', 'center'), 'tier': tier,
         'at': at, 'time': [R3(t0), R3(t1)],
         'tracks': {'y': [[R3(t0), rise], [R3(t0 + 0.6), 0, 'enter']],
                    'opacity': [[R3(t0), 0], [R3(t0 + 0.6), 1, 'enter'], [R3(t1 - 0.3), 1], [R3(t1), 0, 'exit']]}}
    if rot: n['tracks']['rotation'] = [[R3(t0), rot]]
    if not ink: n['style'] = {'filter': 'drop-shadow(0px 2px 6px rgba(10,6,2,0.9))', '_why': 'T6 over the dark desk'}
    if not ink: n['halo'] = {'color': '#0A0602', 'spread': 0.08, 'blur': max(6, round(0.3 * size)), 'passes': 3, 'alpha': 1, '_rule': 'T6, R5: the lamp-lit wood measured 1.8-3.2:1 behind the probability and block labels with the shadow alone (audit --contrast)'}
    n.update(kw); return n

# ======================= room.json: the reading room at night (3.1, first half) =======================
WIN, DESK_BOOK = (900, 118), (715, 303)          # arched window and the lit open book on the desk, in plate units (frame at rest)
# The push ends with the room's lamp shade on top of desk.json's first-frame shade, so the dissolve shares one lamp instead of
# doubling it (gate 3d, s-codex-037). Measured on the plates (largest green blob, closed 3 px): the room shade spans x 767.5-839.9,
# bottom y 204.9 (plate units = room world); desk.json's shade, through DESK_PLATE and DESK_CAM0, spans screen x 705.0-956.0,
# bottom y 103.7. Matching width, left edge and bottom gives the end camera. (Was (665, 275.5, 2.75): shade 199 u wide, 77 u right
# of and 17 u above the desk's, so the two shades doubled.) Upscale of the room plate at the cut: 1.92 * Z / 5.76 = 1.16x, on
# motion-blurred frames inside the dissolve.
ROOM_SHADE, DESK_SHADE = (767.5, 839.9, 204.9), (705.0, 956.0, 103.7)
_Z = (DESK_SHADE[1] - DESK_SHADE[0]) / (ROOM_SHADE[1] - ROOM_SHADE[0])
CAM_END = (R3(ROOM_SHADE[0] - (DESK_SHADE[0] - 500) / _Z), R3(ROOM_SHADE[2] - (DESK_SHADE[2] - 281.25) / _Z), R3(_Z))
t_trail = word('L18', 'trail')
room_cam = {'x': [[0, 500], [r(word('L18', 'The')), 520], [room_u.duration, CAM_END[0], 'in']],
            'y': [[0, 281.25], [r(word('L18', 'The')), 285], [room_u.duration, CAM_END[1], 'in']],
            'zoom': [[0, 1.0], [r(word('L18', 'The')), 1.06, 'signature'], [room_u.duration, CAM_END[2], 'in']],
            '_why': 'a slow settle while the question is asked (camera still for the line, R: hold while read), then a single push to the desk that accelerates into the cut; desk.json eases it out'}
room_plate = {'id': 'room', 'type': 'image', 'space': 'world', 'time': [0, room_u.duration], 'asset': 'U3-reading-room', 'at': [0, 0], 'size': [1000, 562.5],
              'depth': {'d': 1}, 'z': 0, 'tracks': {'opacity': [[0, 0], [0.6, 1, 'enter']]}, '_why': 'I6: the library reading room at night (fades up from Unit 2\'s push through the library window)'}
lamp_glow = {'id': 'lamp-glow', 'type': 'shape', 'shape': 'ellipse', 'space': 'world', 'time': [0, room_u.duration], 'z': 1, 'depth': {'d': 1},
             'center': [790, 270], 'radius': [120, 70], 'blend': 'add', 'fill': {'radial': {'stops': [[0, '#FFB54755'], [1, '#FFB54700']]}},
             'tracks': {'opacity': [[0, 0.8], [0.9, 1.0, 'linear'], [1.3, 0.85, 'linear'], [2.2, 1.0, 'linear'], [2.6, 0.9, 'linear'], [room_u.duration, 1.0, 'linear']]},
             '_why': 'ambient layer: the lamp pool breathes with a faint flicker (PLAN §1 ambient, Unit 3)'}
# the hero comes in through the window at "trail" and lands where the paper will be (screen point matched to desk.json)
HERO_DESK = (500, 300)                             # desk world point where the hero lands (on the folded paper)
DESK_CAM0 = (500, 281.25, 0.82)                    # desk.json's opening camera (the push continues and eases out)
hero_screen = ((HERO_DESK[0] - DESK_CAM0[0]) * DESK_CAM0[2] + 500, (HERO_DESK[1] - DESK_CAM0[1]) * DESK_CAM0[2] + 281.25)
hero_room_end = (R3(CAM_END[0] + (hero_screen[0] - 500) / CAM_END[2]), R3(CAM_END[1] + (hero_screen[1] - 281.25) / CAM_END[2]))
hero_room = {'id': 'hero', 'type': 'shape', 'shape': 'dot', 'space': 'world', 'time': [r(t_trail - 0.15), room_u.duration], 'z': 11,   # above the push-through dissolve (z 9): the character stays visible across the cut (skill §1.5; gate 3d)
              'depth': {'d': 1},
             'at': list(WIN), **hero_dot(screen=True), 'streak': {'factor': 0.05, 'max': 26},
             'tracks': {'x': [[r(t_trail - 0.15), 0], [room_u.duration, hero_room_end[0] - WIN[0], 'signature']],
                        'y': [[r(t_trail - 0.15), 0], [R3(r(t_trail) + 0.2), 50, 'signature'], [room_u.duration, hero_room_end[1] - WIN[1], 'signature']],
                        'opacity': [[r(t_trail - 0.15), 0], [r(t_trail), 1]]},
             '_why': 'the hero flies in from the arched window at "trail"; its streak is the trail and fades with it (no inert dots, P18)'}
# push-through: the desk as desk.json first frames it, dissolving in over the last 0.35 s (shared element across the cut)
DESK_PLATE = {'at': [-160, -90], 'size': [1320, 742.5]}
def desk_screen(at, size, cam=DESK_CAM0):
    return [R3((at[0] - cam[0]) * cam[2] + 500), R3((at[1] - cam[1]) * cam[2] + 281.25)], [R3(size[0] * cam[2]), R3(size[1] * cam[2])]
PAPER_C, PAPER_S = (500, 300), 760                 # paper centre and image box (visible spread 683 u wide = 68% of the frame, I2)
PAPER_AT = [PAPER_C[0] - PAPER_S / 2, PAPER_C[1] - PAPER_S / 2]
dissolve = []
# Only the desk plate dissolves across the cut (gate 3d, film 99.45 s: the folded paper dissolved in mid-air over the room
# desk, where the room plate has no paper). The paper arrives on the desk side instead, settling as the hero lands on it.
for k, (a, at, size) in {'desk': ('U3-desk', DESK_PLATE['at'], DESK_PLATE['size'])}.items():
    sa, ss = desk_screen(at, size)
    # placed in the room's world, where the room camera's end state shows it exactly as desk.json's first frame: the incoming desk
    # rides the same push as the room plate instead of sitting still under a moving room (gate 3d: the lamp swept across the dissolve)
    wa, ws = [R3(CAM_END[0] + (sa[0] - 500) / CAM_END[2]), R3(CAM_END[1] + (sa[1] - 281.25) / CAM_END[2])], [R3(ss[0] / CAM_END[2]), R3(ss[1] / CAM_END[2])]
    dissolve.append({'id': f'xf-{k}', 'type': 'image', 'space': 'world', 'depth': {'d': 1}, 'time': [R3(room_u.duration - 0.35), room_u.duration], 'asset': a, 'at': wa, 'size': ws, 'z': 9 + (k == 'paper'),
                     'tracks': {'opacity': [[R3(room_u.duration - 0.35), 0], [room_u.duration, 1, 'signature']]}})
# The two plates' lamps are different shots of a banker's lamp (the room's seen level, its lit underside showing; the desk's from
# above), so no camera end makes the shades coincide: matched on width, left edge and green bottom, the room's lit lip still showed
# 26 u under the desk shade through the dissolve (stills at 3.2 s). The lamp corner of the incoming desk therefore leads: the same
# plate, cropped to the lamp (desk plate x >= 0.60, y <= 0.50, feathered toward the frame), dissolves in over the first 0.14 s
# (4 frames, inside the 10-frame dissolve: skill section 4, transition 10-20 frames) so one lamp is seen while the rest dissolves. Shared element: the lamp (skill section 5).
LAMP_CROP, LAMP_LEAD = (0.60, 0.0, 0.40, 0.50), 0.14
for k, crop in {'lamp': LAMP_CROP}.items():
    ca = [DESK_PLATE['at'][0] + crop[0] * DESK_PLATE['size'][0], DESK_PLATE['at'][1] + crop[1] * DESK_PLATE['size'][1]]
    cs = [crop[2] * DESK_PLATE['size'][0], crop[3] * DESK_PLATE['size'][1]]
    sa, ss = desk_screen(ca, cs)
    wa, ws = [R3(CAM_END[0] + (sa[0] - 500) / CAM_END[2]), R3(CAM_END[1] + (sa[1] - 281.25) / CAM_END[2])], [R3(ss[0] / CAM_END[2]), R3(ss[1] / CAM_END[2])]
    t0 = R3(room_u.duration - 0.35)
    dissolve.append({'id': f'xf-{k}', 'type': 'image', 'space': 'world', 'depth': {'d': 1}, 'time': [t0, room_u.duration], 'asset': 'U3-desk', 'crop': list(crop),
                     'at': wa, 'size': ws, 'z': 10, 'edgeFade': {'left': 0.3, 'bottom': 0.35},
                     'tracks': {'opacity': [[t0, 0], [R3(t0 + LAMP_LEAD), 1, 'signature']]}})
room_audio = [clip(room_u, 'L18', 'voice', fadeIn=0.01, fadeOut=0.02), music_clip(room_u, MUSIC_GAIN_ROOM, fadeIn=0.4)]
room_json = {'id': room_u.id, 'title': 'Unit 3a · the library reading room (PLAN 3.1)', 'duration': room_u.duration, 'copy': 'assets/copy-room.json',
             'assets': {**ASSETS, 'copy': {'src': 'assets/copy-room.json', 'kind': 'copy'}}, 'cues': {'L18': r(L18s), 'trail': r(t_trail), 'handoff': room_u.duration},
             'camera': room_cam, 'audio': room_audio, 'duck': DUCK,
             'scenes': [{'id': 'room', 'time': [0, room_u.duration], 'nodes': [room_plate, lamp_glow, hero_room] + dissolve}]}

# ======================= desk.json: the desk under the lamp (3.1-3.6) =======================
t_paper, t_att, t_17 = d(word('L18', 'paper')), d(word('L18', 'Attention')), d(word('L18', 'twenty'))
t19, t_und, t_tra, t_holy = d(L19s), d(word('L19', 'understand')), d(word('L19', 'translate')), d(word('L19', 'holy'))
t20, t_next20 = d(L20s), d(word('L20', 'next'))
t21, t_google, t_arch, t_attn21 = d(L21s), d(word('L21', 'Google')), d(word('L21', 'architecture')), d(word('L21', 'attention'))
t22, t_matt, t_next22 = d(L22s), d(word('L22', 'mattered')), d(word('L22', 'next'))
t23, t_tr, t_vast, t_coll, t23e, END = d(L23s), d(word('L23', 'Transformer')), d(word('L23', 'vast')), d(word('L23', 'collections')), d(L23e), desk_u.duration

# camera keys (world = frame units at rest): A paper, A' title close-up, B wide desk, D paper corner, E tiles
CAM_A, CAM_T, CAM_B, CAM_D, CAM_E = (500, 281.25, 1.0), (606, 160, 1.75), (500, 281.25, 1.0), (300, 190, 1.7), (500, 360, 1.0)
# P: the small paper alone for the stamp (gate 4f, film 116.0 s: at D the right half of the frame was empty desk for the
# ~1.9 s before the blocks arrive). Centred on the small paper at 2.2 its 342 u width fills 75% of the frame (I2 >= 50%);
# at "architecture" the camera eases out to D, where the blocks land: a move to the thing being named (skill §5).
CAM_P = (215, 182, 2.2)
keys = [(0, DESK_CAM0, None), (1.0, CAM_A, 'out'), (R3(t_17), CAM_A, None), (R3(t_att - 0.05), CAM_T, 'signature'), (R3(t19 - 0.25), CAM_T, None),
        (R3(t19 + 0.65), CAM_B, 'signature'), (R3(t21 - 0.35), CAM_B, None), (R3(t21 + 0.5), CAM_P, 'signature'), (R3(t_arch - 0.15), CAM_P, None),
        (R3(t_arch + 0.45), CAM_D, 'signature'), (R3(t22 - 0.3), CAM_D, None),
        (R3(t22 + 0.5), CAM_E, 'signature'), (R3(t23 + 0.1), CAM_E, None)]

# 3.6 pull-out (gate 4b, 2026-11-29: the old pull ran through three unrelated libraries -- desk on a rug, mezzanine,
# rotunda -- with a double exposure at film 128.0 s; none was the room that opened the unit). The pull now returns to
# the establishing reading room: the opening push run backwards. The desk sits rigidly in the room's world exactly as the
# opening placed it (CAM_END <-> DESK_CAM0, lamp shades matched, gate 3d), so one room-camera path drives both: the desk
# camera rides it until the room plate covers the desk, and the plate is drawn in frame space with the same transform.
# The zoom runs in log space with the signature ease (perceived zoom speed is (dz/dt)/z; gate note 126.5 s).
def _bez(x1, y1, x2, y2):
    def f(x):
        lo, hi = 0.0, 1.0
        for _ in range(40):
            m = (lo + hi) / 2; bx = 3 * (1 - m) ** 2 * m * x1 + 3 * (1 - m) * m * m * x2 + m ** 3
            lo, hi = (m, hi) if bx < x else (lo, m)
        m = (lo + hi) / 2; return 3 * (1 - m) ** 2 * m * y1 + 3 * (1 - m) * m * m * y2 + m ** 3
    return f
SIG = _bez(0.4, 0, 0.2, 1)
C0 = (500, 281.25)
def room_from_desk(cd):          # the room camera that shows the room exactly as desk camera cd shows the desk
    z = cd[2] * CAM_END[2] / DESK_CAM0[2]
    return (CAM_END[0] - (DESK_CAM0[0] - cd[0]) * DESK_CAM0[2] / CAM_END[2], CAM_END[1] - (DESK_CAM0[1] - cd[1]) * DESK_CAM0[2] / CAM_END[2], z)
def desk_from_room(rc):          # inverse: the desk camera equivalent to room camera rc
    zd = DESK_CAM0[2] * rc[2] / CAM_END[2]
    return (DESK_CAM0[0] - (CAM_END[0] - rc[0]) * CAM_END[2] / DESK_CAM0[2], DESK_CAM0[1] - (CAM_END[1] - rc[1]) * CAM_END[2] / DESK_CAM0[2], zd)
RS, RW = room_from_desk(CAM_E), (500, 281.25, 1.0)       # pull start (the tiles shot, in room terms) and the establishing frame
_tp0, _tp1 = R3(t23 + 0.1), R3(t_coll - 0.25)          # the pull lands before the text-birds are born on the shelves (3.6)
import math as _m
def room_cam_at(tt):
    p = SIG(min(1, max(0, (tt - _tp0) / (_tp1 - _tp0))))
    z = RS[2] ** (1 - p) * RW[2] ** p
    if z >= CAM_END[2]:          # leg 1: the tiles shot to the opening's matched framing (desk camera CAM_E -> DESK_CAM0)
        q = (RS[2] - z) / (RS[2] - CAM_END[2]); return (RS[0] + (CAM_END[0] - RS[0]) * q, RS[1] + (CAM_END[1] - RS[1]) * q, z)
    # leg 2: out to the establishing frame. The centre eases in (q^2): the desk plate is still dissolving out just past the
    # match, and a linear centre slid it 4x faster in desk units, so its edges entered the frame (stills, 126.42 s)
    q = ((CAM_END[2] - z) / (CAM_END[2] - RW[2])) ** 2
    return (CAM_END[0] + (RW[0] - CAM_END[0]) * q, CAM_END[1] + (RW[1] - CAM_END[1]) * q, z)
def room_screen(pt, tt):         # a room-world point on screen at time tt
    c = room_cam_at(tt); return ((pt[0] - c[0]) * c[2] + C0[0], (pt[1] - c[1]) * c[2] + C0[1])
PULL_KEYS = [R3(_tp0 + (_tp1 - _tp0) * i / round((_tp1 - _tp0) * 30)) for i in range(round((_tp1 - _tp0) * 30) + 1)]
for tt in PULL_KEYS:             # every pulled frame keeps the room plate over the whole frame
    c = room_cam_at(tt); hw, hh = 500 / c[2], 281.25 / c[2]
    assert c[0] - hw >= -0.01 and c[0] + hw <= 1000.01 and c[1] - hh >= -0.01 and c[1] + hh <= 562.51, ('room plate leaves the frame (I6)', tt, c)
# the room plate dissolves in once the pull has passed the opening's matched framing (desk zoom 0.82: the lamp is in shot),
# and only after the props have left (PROP_OUT, below)
_t_match = next(tt for tt in PULL_KEYS if room_cam_at(tt)[2] <= CAM_END[2])
XF0 = R3(max(t23 + 0.4, _t_match - 0.30)); XF1 = R3(XF0 + 0.35)   # t23 + 0.4: the props are out (PROP_OUT)
for tt in PULL_KEYS:             # the desk plate covers the frame for as long as any of it is drawn (I6: no black edge in the dissolve)
    if tt > XF1 + 1e-6: break
    dc = desk_from_room(room_cam_at(tt)); hw, hh = 500 / dc[2], 281.25 / dc[2]
    assert dc[0] - hw >= DESK_PLATE['at'][0] and dc[0] + hw <= DESK_PLATE['at'][0] + DESK_PLATE['size'][0] and dc[1] - hh >= DESK_PLATE['at'][1] and dc[1] + hh <= DESK_PLATE['at'][1] + DESK_PLATE['size'][1], ('desk plate edge in frame during the pull', tt, dc)
for i, tt in enumerate(k for k in PULL_KEYS if k <= XF1 + 1e-6):
    dc = desk_from_room(room_cam_at(tt))
    keys.append((R3(tt), (R3(dc[0]), R3(dc[1]), R3(dc[2])), 'linear' if i else None))
desk_cam = {ax: [[k[0], k[1][i]] + ([k[2]] if k[2] else []) for k in keys] for i, ax in enumerate(['x', 'y', 'zoom'])}
desk_cam['focus'] = [[0, 1]]
desk_cam['_why'] = 'push eases out on the desk; holds while text is read; single moves to the title (at "Attention", I5), back to the desk (L19), to the paper (L21), to the tiles (L22), then the pull-out begins (3.6)'

nodes = []
nodes.append({'id': 'desk', 'type': 'image', 'space': 'world', 'time': [0, END], 'asset': 'U3-desk', **DESK_PLATE, 'depth': {'d': 1}, 'z': 0,
              '_why': 'I6/I1: the photographed oak desk under the banker\'s lamp (lamp in the plate, top right); every object rests on it at d 1'})
nodes.append({'id': 'lamp-cone', 'type': 'image', 'space': 'world', 'time': [0, END], 'asset': 'U3-lamp-cone', 'at': [-60, -120], 'size': [1180, 663.75], 'blend': 'screen', 'z': 20,
              'depth': {'d': 1}, 'tracks': {'opacity': [[0, 0.55], [2.0, 0.62, 'linear'], [2.4, 0.5, 'linear'], [4.0, 0.6, 'linear'], [R3(t_holy - 0.1), 0.58, 'linear'],
                                                         [R3(t_holy + 0.25), 0.95, 'enter'], [R3(t_holy + 1.0), 0.6, 'exit'], [R3(t23 + 2.0), 0.6, 'linear']]},
              '_why': 'secondary and ambient: the light cone with floating dust over everything on the desk; it flickers faintly and glints at "holy grail" (3.2)'})
# r4 #73: the pencil, cut by the frame's left edge and out of focus, did nothing but clutter the corner; removed. The lamp
# and the desk's near edge carry the near plane (I8).
# (gate 4i: the teacup that sat here, cut by the right frame edge out of focus, read as a stray bright blob at 99.8-126 s,
# and every in-frame spot on the lit desk is taken by the paper, dictionary, tiles, candidates or blocks in some beat; a
# -2 stop falloff grade turned it into a grey lump. Removed: the pencil carries the near plane (I8), with the lamp, the
# desk and the room's back wall behind it.)

# ---- the paper (3.1, then 3.4) ----
PAPER_SMALL_C, PAPER_SMALL = (215, 175), 0.45
paper_tracks = {'frame': [[0, 0], [R3(t_paper + 0.15), 1, 'hold'], [R3(t_paper + 0.45), 2, 'hold']],   # three photographed states, 0.3 s on the half-open one (take 02)
                'x': [[0, 0], [R3(t19 + 0.1), 0], [R3(t19 + 0.9), PAPER_SMALL_C[0] - PAPER_C[0], 'signature']],
                'y': [[0, 0], [R3(t19 + 0.1), 0], [R3(t19 + 0.9), PAPER_SMALL_C[1] - PAPER_C[1], 'signature']],
                'scale': [[0, 1], [R3(t19 + 0.1), 1], [R3(t19 + 0.9), PAPER_SMALL, 'signature']]}
nodes.append({'id': 'paper-shadow', 'type': 'shape', 'shape': 'ellipse', 'space': 'world', 'time': [0, END], 'z': 3, 'depth': {'d': 1}, 'center': [PAPER_C[0] + 18, PAPER_C[1] + 30],
              'radius': [330, 175], 'origin': list(PAPER_C), 'fill': {'radial': {'stops': [[0, '#00000066'], [1, '#00000000']]}},
              'tracks': {k: v for k, v in paper_tracks.items() if k != 'frame'}, '_why': 'contact shadow under the paper (I8)'})
nodes.append({'id': 'paper', 'type': 'image', 'space': 'world', 'time': [0, END], 'frames': ['U3-paper-folded', 'U3-paper-half', 'U3-paper-open-clean'], 'at': PAPER_AT,
              'size': [PAPER_S, PAPER_S], 'origin': list(PAPER_C), 'z': 4, 'frameMode': 'step', 'depth': {'d': 1}, 'tracks': paper_tracks,
              '_why': 'the 2017 paper unfolds through its three photographed states at "paper" (3.1); the open state is U3-paper-open-clean (u3_paper_clean.py: its grey title-block placeholder removed, so the title is not read as type over grey bars, gate 4f); it slides to the upper left for L19 and is stamped in L21. The half-open state holds 0.3 s (take 02: unreadable texture, accepted e2aa7f1); each state is one exposure (compiler step frames)'})
# the title sits in the right page's blank title band (measured on U3-paper-open: centre (0.638, 0.280) of the image, tilted -8.5 deg)
BAND = (R3(PAPER_AT[0] + 0.638 * PAPER_S), R3(PAPER_AT[1] + 0.280 * PAPER_S))
TITLE_W = 26   # world u; at the title camera's zoom 1.75 it is 45.5 u effective (T3 42-63)
nodes.append(text('title', 'title', 'Attention Is\nAll You Need', 'serifBold', TITLE_W, 'T3', 'dark1', [BAND[0], BAND[1]], t_att, R3(t19 + 0.05), ink=True, rot=-8.5,
                  space='world', z=5, lineHeight=1.05, rise=3))
nodes.append(text('byline', 'byline', 'Vaswani et al. · 2017', 'display', 15, 'T2', 'dark1', [R3(BAND[0] - 8), R3(BAND[1] + 68)], R3(t_att + 0.5), R3(t19 + 0.05), ink=True, rot=-8.5,
                  space='world', z=5, rise=3, _why='15 u x 1.75 = 26 u effective (T2 >= 25 and >= 0.6 x 45.5)'))
SFX_LIST = [SFX('sfx-paper-unfold', t_paper, fx_under('sfx-paper-unfold', 'L18'))]

# ---- the dictionary and the two words (3.2) ----
DICT_C, DICT_S = (640, 255), 470
dict_tracks = {'x': [[R3(t19 + 0.2), 520], [R3(t19 + 1.0), 0, 'enter'], [R3(t20 - 0.6), 0], [R3(t20 + 0.1), 560, 'exit']],
               'frame': [[0, 0], [R3(t_und - 0.1), 0], [R3(t_und + 0.35), 1, 'signature']]}
nodes.append({'id': 'dict-shadow', 'type': 'shape', 'shape': 'ellipse', 'space': 'world', 'time': [R3(t19 + 0.2), R3(t20 + 0.1)], 'z': 6, 'depth': {'d': 1},
              'center': [DICT_C[0] + 14, DICT_C[1] + 40], 'radius': [250, 150], 'fill': {'radial': {'stops': [[0, '#00000080'], [1, '#00000000']]}}, 'tracks': {'x': dict_tracks['x']}})
nodes.append({'id': 'dictionary', 'type': 'image', 'space': 'world', 'time': [R3(t19 + 0.2), R3(t20 + 0.1)], 'frames': ['U3-dictionary-closed', 'U3-dictionary-open'],
              'at': [DICT_C[0] - DICT_S / 2, DICT_C[1] - DICT_S / 2], 'size': [DICT_S, DICT_S], 'z': 7, 'depth': {'d': 1}, 'tracks': dict_tracks,
              '_why': 'slides in on the desk and opens at "understand" (3.2); its open pages are take 02 (unreadable texture, accepted e2aa7f1) and stay behind the tiles'})
TILE_H = 72; TILE_IMG = lambda w: [R3(w / 0.84), R3(TILE_H / 0.69)]   # the tile's visible face is 84% x 69% of its image (alpha bbox)
def tile(id_, word_, cx, cy, t0, t1, glow=False, size=36, tracks=None, z=12, extra=None, width=None):
    w = width or max(110, text_width('display', size, word_) + 48); iw, ih = TILE_IMG(w)
    g = {'id': id_, 'type': 'group', 'space': 'world', 'time': [R3(t0), R3(t1)], 'z': z, 'origin': [cx, cy], 'tracks': tracks or {}, 'children': [
        {'id': f'{id_}-img', 'type': 'image', 'asset': 'U3-tile-glow' if glow else 'U3-tile', 'at': [R3(cx - iw / 2), R3(cy - ih / 2)], 'size': [iw, ih]}]}
    if word_:
        COPY[f'tile.{id_}'] = word_
        g['children'].append({'id': f'{id_}-word', 'type': 'text', 'copy': f'tile.{id_}', 'font': 'display', 'size': size, 'color': 'dark1', 'align': 'center', 'tier': 'T1', 'at': [cx, cy - 2]})
    if extra: g['children'] += extra
    return g, w
lift = lambda t0, dx, dy: {'x': [[R3(t0), dx], [R3(t0 + 0.6), 0, 'enter']], 'y': [[R3(t0), dy], [R3(t0 + 0.6), 0, 'enter']],
                           'opacity': [[R3(t0), 0], [R3(t0 + 0.4), 1, 'enter'], [R3(t20 - 0.75), 1], [R3(t20 - 0.4), 0, 'exit']]}   # r4 #67: gone before the sentence row rises into the same place
door, wd = tile('t-door', 'door', 470, 452, t_tra, R3(t20 - 0.4), tracks=lift(t_tra, DICT_C[0] - 470, DICT_C[1] - 452))
puerta, wp = tile('t-puerta', 'puerta', 810, 452, R3(t_tra + 0.12), R3(t20 - 0.4), tracks=lift(t_tra + 0.12, DICT_C[0] - 810, DICT_C[1] - 452))
nodes += [door, puerta]
# the red thread that won't settle: two hand-drawn variants trade places every 0.35 s (L2: 4 u primary)
a_, b_ = 470 + wd / 2 + 4, 810 - wp / 2 - 4
for k, wob in enumerate([[0, -10, 7, -5, 0], [0, 8, -9, 6, 0]]):
    pts = [[R3(a_ + (b_ - a_) * i / 4), R3(452 + wob[i])] for i in range(5)]
    flick = [[R3(t_tra + 0.6), 0]]
    tt = t_tra + 0.6 + 0.35 * k
    while tt < t20 - 0.4:
        flick += [[R3(tt), 0], [R3(tt + 0.12), 1], [R3(tt + 0.35), 1], [R3(tt + 0.47), 0]]; tt += 0.7
    nodes.append({'id': f'thread-{k}', 'type': 'path', 'space': 'world', 'time': [R3(t_tra + 0.6), R3(t20 - 0.4)], 'z': 11, 'depth': {'d': 1}, 'points': pts, 'curve': 'smooth',
                  'draw': [[R3(t_tra + 0.6), 0], [R3(t_tra + 1.0), 1, 'signature']], 'brush': {'width': 6.5, 'color': 'thread', 'roughness': 0.2, 'grain': 0.15, 'substrokes': 2, 'seed': 31 + k},   # r4 #66: 4.5 u read as a hairline at this zoom
                  'strokeRole': 'primary', 'tracks': {'opacity': flick}, '_why': 'translation was a thread that never settled (3.2); 4.5 u, L2 emphasis'})
SFX_LIST.append(SFX('sfx-page-turn', R3(t_und - 0.1), fx_under('sfx-page-turn', 'L19')))

# ---- the sentence on tiles (3.3, 3.5) ----
COVERED = XF1   # the room plate is fully opaque over the desk from here (3.6)
SENT = ['She', 'took', 'the', 'bread', 'out', 'of', 'the']
GAP, ROW_Y = 10, 452
ws = [max(110 if len(w) > 3 else 0, text_width('display', 34, w) + 40) for w in SENT] + [120]
x0 = 500 - (sum(ws) + GAP * (len(ws) - 1)) / 2
centres = []
for w in ws: centres.append(R3(x0 + w / 2)); x0 += w + GAP
assert centres[0] - ws[0] / 2 >= 55 and centres[-1] + ws[-1] / 2 <= 945, ('tiles outside title-safe (T5)', centres)
# the row is out of shot (below the frame) while the camera is on the paper in L21; it is held hidden there so nothing
# off-frame is measured against title-safe (tools/audit.mjs placed these boxes at y 532-577 though the stills show them off-frame)
HIDE = [R3(t21 - 0.35), R3(t22 + 0.5)]   # out before the camera leaves for the paper, back when it has settled on the row (T5 during moves)
row_in = lambda i: {'y': [[R3(t20 - 0.35 + 0.07 * i), 50], [R3(t20 + 0.25 + 0.07 * i), 0, 'enter']], 'opacity': [[R3(t20 - 0.35 + 0.07 * i), 0], [R3(t20 + 0.05 + 0.07 * i), 1, 'enter'], [R3(HIDE[0] - 0.3), 1], [HIDE[0], 0, 'exit'], [HIDE[1], 0], [R3(HIDE[1] + 0.35), 1, 'enter']]}
WEIGHT = {'bread': 8, 'took': 5}                    # thread width by attention weight (3.5; L2 >= 3 u)
tiles = {}
for i, (w, cx) in enumerate(zip(SENT, centres[:-1])):
    tr = row_in(i)
    if w in WEIGHT:   # the weighted words lift 8 u and catch the lamp at "mattered"
        tr['y'] += [[R3(t_matt), 0], [R3(t_matt + 0.4), -8, 'signature']]
        tr['brightness'] = [[R3(t_matt), 1], [R3(t_matt + 0.4), 1.18, 'signature']]
    g, _ = tile(f't{i}', w, cx, ROW_Y, R3(t20 - 0.35), COVERED, size=34, tracks=tr, width=ws[i]); tiles[w if w not in tiles else w + '2'] = (cx, i); nodes.append(g)
BX = centres[-1]
COPY['tile.blank'] = 'oven'
flip_t = R3(t_next22 - 0.15)
blank_tr = {**row_in(7), 'scaleX': [[R3(flip_t), 1], [R3(flip_t + 0.15), 0.02, 'exit'], [R3(flip_t + 0.32), 1, 'enter']]}
blank, _ = tile('t-blank', None, BX, ROW_Y, R3(t20 - 0.35), COVERED, glow=True, tracks=blank_tr, width=ws[-1],
                extra=[{'id': 't-blank-word', 'type': 'text', 'copy': 'tile.blank', 'font': 'display', 'size': 34, 'color': 'dark1', 'align': 'center', 'tier': 'T1',
                        'at': [BX, ROW_Y - 2], 'time': [R3(flip_t + 0.32), COVERED]}])
blank['_why'] = 'the glowing blank waits for the next word; at "next" in L22 it flips to "oven" (3.5)'
nodes.append(blank)
# candidates rise above the blank at "next" (3.3): word (T1 33 u), bar (amber), share (T2 26 u)
LABEL_Z = 21     # readable labels sit above the lamp cone (z 20, screen blend), which washed them to 1.8:1 (T6, measured by R5)
CAND_BAR = 800   # bar start; the longest row (62 u bar + '62%' at 26 u) ends at x ~925, inside title-safe (T5)
CANDS = [('oven', 62), ('bag', 17), ('fridge', 12), ('box', 9)]
for k, (w, p) in enumerate(CANDS):
    y = R3(ROW_Y - 80 - 44 * k); t0 = R3(t_next20 + 0.08 * k); t1 = R3(t21 - 0.35)
    nodes.append(text(f'c-{w}', f'cand.{w}', w, 'display', 34, 'T1', 'textWarm', [R3(CAND_BAR - 12), y], t0, t1, align='right', space='world', z=LABEL_Z))
    nodes.append({'id': f'c-bar-{w}', 'type': 'shape', 'shape': 'rect', 'space': 'world', 'time': [t0, t1], 'z': LABEL_Z, 'depth': {'d': 1},
                  'at': [CAND_BAR, R3(y - 9)], 'size': [R3(1.0 * p), 18], 'fill': 'amber', 'origin': [CAND_BAR, y],
                  'tracks': {'scaleX': [[t0, 0], [R3(t0 + 0.5), 1, 'enter']], 'opacity': [[t0, 0], [R3(t0 + 0.3), 1], [R3(t1 - 0.3), 1], [t1, 0, 'exit']]}})
    nodes.append(text(f'c-p-{w}', f'cand.p.{w}', f'{p}%', 'display', 26, 'T2', 'textWarm', [R3(CAND_BAR + p + 8), y], R3(t0 + 0.25), t1, align='left', space='world', z=LABEL_Z))

# ---- the stamp and the blocks (3.4) ----
# The impression sits wholly on the small paper, tilted with it (its lower edge measures -9.9 deg; -8 leaves a hand-pressed
# 2 deg error), with every side >= 14 u inside the paper's outline: STANDARDS I11 asks >= 5% of the paper's shorter visible
# side (212 u -> 10.6 u). Before this the box's lower right corner hung over the page edge onto the desk (Codex s-codex-027).
MARK_C, MARK_ROT = (216, 198), -8
MARK_VIS = [(9.8 - 95, 21.2 - 30), (179.4 - 95, 21.2 - 30), (179.4 - 95, 73.7 - 30), (9.8 - 95, 73.7 - 30)]   # U3-ink-mark alpha bbox in its 190 x 95 box, about MARK_C
_r = __import__('math').radians(MARK_ROT)
_quad = [(MARK_C[0] + x * __import__('math').cos(_r) - y * __import__('math').sin(_r), MARK_C[1] + x * __import__('math').sin(_r) + y * __import__('math').cos(_r)) for x, y in MARK_VIS]
_small = lambda u, v: (PAPER_SMALL_C[0] + PAPER_SMALL * (PAPER_AT[0] + u * PAPER_S - PAPER_C[0]), PAPER_SMALL_C[1] + PAPER_SMALL * (PAPER_AT[1] + v * PAPER_S - PAPER_C[1]))
MARK_MARGIN = surface_margin('units/03-origin/assets/img/U3-paper-open.png', _small, _quad)
PAPER_SHORT = 212   # the small paper's visible height in world u (measured from the same alpha)
assert MARK_MARGIN >= 0.05 * PAPER_SHORT, ('GOOGLE · 2017 impression leaves the paper (I11)', MARK_MARGIN)
stamp_down = R3(t_google - 0.3)
nodes.append({'id': 'stamp', 'type': 'image', 'space': 'world', 'time': [R3(stamp_down - 0.45), R3(stamp_down + 0.6)], 'asset': 'U3-stamp', 'at': [R3(MARK_C[0] - 70), R3(MARK_C[1] - 120)],
              'size': [140, 140], 'z': 16, 'depth': {'d': 1}, 'origin': list(MARK_C),
              'tracks': {'y': [[R3(stamp_down - 0.45), -170], [R3(stamp_down - 0.33), -180], [stamp_down, 0, 'in'], [R3(stamp_down + 0.08), 0], [R3(stamp_down + 0.6), -200, 'exit']],
                         'rotation': [[0, MARK_ROT]],
                         'opacity': [[R3(stamp_down - 0.45), 0], [R3(stamp_down - 0.3), 1], [R3(stamp_down + 0.45), 1], [R3(stamp_down + 0.6), 0]]},
              '_why': 'anticipation (lifts 10 u), strikes in, holds two frames, lifts away (skill §4); turned with the impression it leaves'})
COPY['stamp'] = 'GOOGLE · 2017'
nodes.append({'id': 'ink', 'type': 'group', 'space': 'world', 'time': [stamp_down, R3(t22 - 0.3)], 'z': 15, 'origin': list(MARK_C),
              'tracks': {'x': [[0, 0]], 'rotation': [[0, MARK_ROT]], 'opacity': [[stamp_down, 0], [R3(stamp_down + 0.05), 1], [R3(t22 - 0.6), 1], [R3(t22 - 0.3), 0, 'exit']]},
              '_why': f'I11: on the paper with {MARK_MARGIN:.1f} u to its nearest edge (needs >= {0.05 * PAPER_SHORT:.1f})', 'children': [
               {'id': 'ink-mark', 'type': 'image', 'asset': 'U3-ink-mark', 'at': [R3(MARK_C[0] - 95), R3(MARK_C[1] - 30)], 'size': [190, 95], 'grade': {'exposure': -0.6, '_why': 'matched to the deeper stamp ink of its text (T6)'}},
               {'id': 'ink-text', 'type': 'text', 'copy': 'stamp', 'font': 'display', 'size': 16.5, 'color': 'stampInk', 'align': 'center', 'tier': 'T2', 'at': [MARK_C[0], R3(MARK_C[1] + 17)],
                '_why': '16.5 u x 2.2 = 36 u effective at the stamp (camera P), 28 u from "architecture" (x 1.7, camera D) (T2 >= 25); stampInk, not inkRed: inkRed under the lamp measured 3.5:1 on the paper (T6, R5)'}]})
SFX_LIST.append(SFX('sfx-stamp', stamp_down, fx_under('sfx-stamp', 'L21')))
BLK = [('U3-block-3', 'attention', 120), ('U3-block-1', 'feed-forward', 120), ('U3-block-2', '× N', 120)]   # top to bottom
BLK_X, base_y = 420, 322
ys = []
for k, (a, lab, s) in enumerate(reversed(BLK)):   # build from the bottom up: each block visible ~61% of its box tall
    h = s * 0.5; ys.append(R3(base_y - h * (k + 0.5)))   # 0.5 of the box: each block sits on the one below (isometric top face hidden)
ys = list(reversed(ys))
for k, (a, lab, s) in enumerate(BLK):
    t0 = R3(t_arch + 0.12 * (2 - k)); y = ys[k]
    tr = {'y': [[t0, -60], [R3(t0 + 0.45), 0, 'enter']], 'opacity': [[t0, 0], [R3(t0 + 0.2), 1]]}
    if lab == 'attention': tr['brightness'] = [[R3(t_attn21 - 0.1), 1], [R3(t_attn21 + 0.4), 1.35, 'signature']]
    nodes.append({'id': f'block-{k}', 'type': 'image', 'space': 'world', 'time': [t0, R3(t22 + 0.5)], 'asset': a, 'at': [R3(BLK_X - s / 2), R3(y - s / 2 - 4)], 'size': [s, s],
                  'z': 17 - k, 'depth': {'d': 1}, 'tracks': tr, '_why': 'the new architecture as stacked wooden blocks; ~73 u tall x zoom 1.7 = 124 u on screen (I9 >= 112)'})
    nodes.append(text(f'block-l{k}', f'block.{k}', lab, 'display', 15.5, 'T2', 'textWarm', [R3(BLK_X + 42), y], R3(t0 + 0.2), R3(t22 - 0.3), align='left', space='world', z=LABEL_Z,
                      _why='15.5 u x 1.7 = 26 u effective (T2)'))
nodes.append({'id': 'block-glow', 'type': 'shape', 'shape': 'ellipse', 'space': 'world', 'time': [R3(t_attn21 - 0.1), R3(t22 + 0.5)], 'z': 18, 'depth': {'d': 1}, 'blend': 'add',
              'center': [BLK_X, ys[0]], 'radius': [70, 55], 'fill': {'radial': {'stops': [[0, '#FFB54788'], [1, '#FFB54700']]}},
              'tracks': {'opacity': [[R3(t_attn21 - 0.1), 0], [R3(t_attn21 + 0.4), 1, 'signature'], [R3(t22 + 0.2), 1], [R3(t22 + 0.5), 0]]}, '_why': 'the attention block glows (3.4)'})

# ---- attention threads from the blank to earlier words, arcing above the row (3.5, I3) ----
TOP = ROW_Y - TILE_H / 2 - 4
for k, (w, (cx, i)) in enumerate(sorted(tiles.items(), key=lambda kv: -abs(kv[1][0] - BX))):
    width = WEIGHT.get(w, 3.2); h = 30 + 0.2 * abs(BX - cx)   # r4 #72: lower arcs, clear of the paper on the desk
    pts = [[R3(BX + (cx - BX) * f), R3(TOP - h * 4 * f * (1 - f))] for f in [i_ / 10 for i_ in range(11)]]   # a parabola over the row
    t0 = R3(t22 + 0.35 + 0.08 * k)
    nodes.append({'id': f'att-{i}', 'type': 'path', 'space': 'world', 'time': [t0, R3(t23 + 0.2)], 'z': 13, 'depth': {'d': 1}, 'points': pts, 'curve': 'smooth',
                  'draw': [[t0, 0], [R3(t0 + 0.5), 1, 'signature']], 'brush': {'width': width, 'color': 'thread', 'roughness': 0, 'grain': 0.05, 'substrokes': 1, 'seed': 70 + i},   # r4 #72: smooth arcs (the wobble read as scribbles)
                  'strokeRole': 'primary', 'tracks': {'opacity': [[t0, 1], [R3(t23 - 0.1), 1], [R3(t23 + 0.2), 0]]},
                  '_why': f'weight shown as thickness: {width} u (L2 >= 3 u); arcs stay above the tiles so no line crosses a word (I3)'})

# ---- hero: lands on the paper, then the blank tile, then rises at the end ----
hero = {'id': 'hero', 'type': 'shape', 'shape': 'dot', 'space': 'world', 'time': [0, R3(t23 + 0.1)], 'z': 30, 'depth': {'d': 1}, 'at': list(HERO_DESK),
        **hero_dot(screen=True), 'streak': {'factor': 0.05, 'max': 26},
        'tracks': {'x': [[0, 0], [0.5, 0, 'out'], [R3(t_paper), 0], [R3(t_paper + 0.6), 300, 'signature'], [R3(t20 - 0.2), 300], [R3(t20 + 0.6), BX - HERO_DESK[0], 'signature']],
                   'y': [[0, 0], [R3(t_paper), 0], [R3(t_paper + 0.6), 90, 'signature'], [R3(t20 - 0.2), 90], [R3(t20 + 0.6), ROW_Y - TILE_H / 2 - 10 - HERO_DESK[1], 'signature']],
                   'opacity': [[0, 1]]},
        '_why': 'hero-back continues it from the pull start (3.6); the hero lands on the paper as it opens, waits at the desk edge, then becomes the light over the blank next word (PLAN §1 character)'}
nodes.append(hero)

# The paper settles onto the desk just after the room -> desk cut (gate 3d): a 10 u drop and fade over 0.35 s ('enter',
# the skill's 15-25 frame text/object reveal kept short so it is down before it unfolds at 0.72 s), its shadow growing
# under it from 90% (a contact shadow tightening as the sheet lands, I8).
SETTLE = 0.35
for n in nodes:
    if n['id'] == 'paper':
        tr = n['tracks']; assert tr['y'][0] == [0, 0] and 'opacity' not in tr, 'paper entrance assumes no earlier opacity keys'
        tr['y'] = [[0, -10], [SETTLE, 0, 'enter']] + tr['y'][1:]
        tr['opacity'] = [[0, 0], [R3(SETTLE - 0.1), 1, 'enter']]
    if n['id'] == 'paper-shadow':
        tr = n['tracks']; assert tr['scale'][0] == [0, 1] and 'opacity' not in tr, 'shadow entrance assumes no earlier opacity keys'
        tr['scale'] = [[0, 0.9], [SETTLE, 1, 'enter']] + tr['scale'][1:]
        tr['opacity'] = [[0, 0], [SETTLE, 1, 'enter']]

# The props leave before the desks dissolve (gate note, film 126.5 s): the close-up's desk and the mezzanine's desk are
# different objects, so tiles and paper dissolving over the room desk's chair read as a double exposure. Every prop live at
# the pull's start fades out from 0.1 s before the mezzanine appears to 0.2 s after (9 frames, inside the skill's 8-12 frame
# exit), on a fast-start curve ('enter': a fade must lose most of its opacity before the room desk is visible under it;
# an ease-in held the tiles at 30% over the chair at film 126.4 s). The desk plate and lamp cone carry the matched dissolve.
PROP_OUT = (R3(t23 + 0.1), R3(t23 + 0.4))   # with the pull start (gate 4b): out before the room dissolves in
for n in nodes:
    if n['id'] in ('desk', 'lamp-cone') or n.get('space') == 'frame' or not (n['time'][0] < PROP_OUT[0] < n['time'][1]): continue
    op = n.setdefault('tracks', {}).setdefault('opacity', [[n['time'][0], 1]])
    if op[-1][1] == 0 and op[-1][0] <= PROP_OUT[1]: continue   # already gone by the end of the prop exit (the attention threads)
    assert op[-1][0] <= PROP_OUT[0], (n['id'], 'opacity keys after the pull start', op[-1])
    op += [[PROP_OUT[0], op[-1][1]], [PROP_OUT[1], 0, 'enter']]
    def _clamp(m):
        if isinstance(m.get('time'), list) and len(m['time']) == 2 and isinstance(m['time'][1], (int, float)): m['time'][1] = min(m['time'][1], PROP_OUT[1])
        for c in m.get('children', []) + m.get('nodes', []): _clamp(c)
    _clamp(n)

# ---- 3.6: pull back out into the reading room (gate 4b) ----
def _pulled(fn):                 # tracks for a frame-space group that draws room-world content under the room camera
    return {'scale': [[k, R3(room_cam_at(k)[2])] + (['linear'] if i else []) for i, k in enumerate(PULL_KEYS)],
            'x': [[k, R3((C0[0] - room_cam_at(k)[0]) * room_cam_at(k)[2])] + (['linear'] if i else []) for i, k in enumerate(PULL_KEYS)],
            'y': [[k, R3((C0[1] - room_cam_at(k)[1]) * room_cam_at(k)[2])] + (['linear'] if i else []) for i, k in enumerate(PULL_KEYS)]}
room_tr = _pulled(None); room_tr['opacity'] = [[XF0, 0], [XF1, 1, 'signature']]
pull = [
 {'id': 'room-back', 'type': 'group', 'space': 'frame', 'time': [XF0, END], 'z': 40, 'origin': list(C0), 'tracks': room_tr,
  '_why': 'gate 4b: the pull-out returns to the reading room that opened the unit (the opening push, backwards); one room camera drives the plate and the desk camera, so the dissolve shares the lamp and the desk',
  'children': [
   {'id': 'room-back-plate', 'type': 'image', 'asset': 'U3-reading-room', 'at': [0, 0], 'size': [1000, 562.5], '_why': 'I6: the same place as 96.25 s'},
   {**{k: v for k, v in lamp_glow.items() if k not in ('space', 'depth', 'time', 'z')}, 'id': 'room-back-lamp-glow',
    'tracks': {'opacity': [[XF0, 0.9], [R3(XF0 + 0.9), 1.0, 'linear'], [R3(XF0 + 1.4), 0.85, 'linear'], [R3(XF0 + 2.2), 1.0, 'linear'], [END, 0.9, 'linear']]},
    '_why': 'ambient layer: the lamp pool breathes as in the opening (PLAN §1 ambient, Unit 3)'}]},
]
# the desk's lamp corner leaves last (the opening's lamp lead, reversed: 4 frames), so one lamp is seen through the dissolve (gate 3d)
_ca = [DESK_PLATE['at'][0] + LAMP_CROP[0] * DESK_PLATE['size'][0], DESK_PLATE['at'][1] + LAMP_CROP[1] * DESK_PLATE['size'][1]]
pull.append({'id': 'xf-back-lamp', 'type': 'image', 'space': 'world', 'depth': {'d': 1}, 'time': [XF0, XF1], 'asset': 'U3-desk', 'crop': list(LAMP_CROP),
             'at': [R3(_ca[0]), R3(_ca[1])], 'size': [R3(LAMP_CROP[2] * DESK_PLATE['size'][0]), R3(LAMP_CROP[3] * DESK_PLATE['size'][1])], 'z': 40.5,
             'edgeFade': {'left': 0.3, 'bottom': 0.35}, 'tracks': {'opacity': [[XF0, 1], [R3(XF1 - LAMP_LEAD), 1], [XF1, 0, 'signature']]},
             '_why': 'the opening lamp lead run backwards (skill §5 shared element: the lamp)'})
# P18: at "collections of text", cream text-birds lift off the room's own shelves (measured on U3-reading-room, plate units =
# frame units once the pull has landed) and wheel over the reading room as one flock; the title repels them (I3)
SHELVES = [[148, 10, 85, 270], [262, 140, 125, 135], [418, 140, 82, 120], [522, 140, 56, 110], [592, 140, 36, 105]]   # below the title box where they share its columns (I3)
TITLE_BOX = [290, 52, 420, 82]   # 'the Transformer' at 54 u centred on (500, 92), with its halo
SPRITE = {'asset': 'U1-starling-sheet', 'frames': 8, 'flapHz': [2.6, 3.4], 'glideFrame': 2, 'glide': {'share': 0.3, 'period': 2.4}, 'tint': 'cream', 'tintAmount': 0.92}   # cream: amber birds on the amber room read as scratches
NB = 520
ORBIT_C = (520, 360)
flock = {'id': 'text-flock', 'type': 'swarm', 'space': 'frame', 'time': [R3(t_coll - 0.2), END], 'z': 47, 'seed': 3323, 'step': 1 / 60,   # z 47: above the lamp dim (46), so the text stays lit as the room darkens
         'populations': [{'id': 'T', 'count': NB, 'colors': ['cream', 'textWarm'], 'weights': [0.7, 0.3], 'size': [4.5, 6.5], 'shape': 'grain',
                          '_why': 'r4 #75: scraps of paper lifting off the shelves (birds flying indoors read as a mistake)',
                          'depthBands': [{'share': 0.6, 'size': 1.0, 'alpha': 0.95, 'parallax': 1.0}, {'share': 0.4, 'size': 0.7, 'alpha': 0.7, 'parallax': 0.9}]}],
         'sources': [{'id': 'src-shelves', 'population': 'T', 'range': [0, NB], 'kind': 'rects', 'rects': SHELVES, 'birth': [R3(t_coll - 0.2), R3(t_coll + 0.9)], 'velocity': [10, 30],
                      '_why': 'the birds are born on the reading room\'s bookcases (left wall and back wall, measured on U3-reading-room), so the text visibly lifts out of the books (P18)'}],
         'render': {'headingRate': 7, 'headingMinSpeed': 25},
         'phases': [{'id': 'wheel', 'time': [R3(t_coll - 0.2), END], 'members': {'population': 'all'},
                     'forces': {'flock': {'topo': 7, 'sep': [10, 0.6], 'ali': [0, 2.4], 'coh': [0, 1.6]}, 'noise': {'scale': 0.01, 'strength': 16, 'drift': 0.25},
                                'orbit': {'center': list(ORBIT_C), 'radius': [110, 175], 'omega': 1.1, 'direction': 1, 'follow': {'k': 6, 'damping': 4}},
                                'repel': {'strength': 900, 'margin': 14, 'rects': [{'rect': TITLE_BOX, 'time': [R3(t_coll - 0.2), END]}], '_rule': 'I3'},
                                'minSpeed': 55, 'maxSpeed': 220, 'turnRate': 4.0,
                                '_why': 'P18: the text the model was built from moves as a flock (topological 7 neighbours), not as static dotted lines; it wheels over the open floor of the room and stays off the title (I3)'}}],
         '_why': 'P18 and 3.6: vast collections of text, gathered as one murmuration in the reading room'}
title23 = text('l-transformer', 'transformer', 'the Transformer', 'serifBold', 54, 'T3', 'textWarm', [500, 92], t_tr, END, space='frame', z=50)
# the hero: from the blank tile it stays through the pull (the same room-world point, so it rides the pull with the desk),
# settles on the lit book by the lamp, is the last light as the lamp dims, then rises to the arched window as dawn floods in
H_DESK = (BX, ROW_Y - TILE_H / 2 - 10)
_hs = desk_screen(H_DESK, (0, 0), CAM_E)[0]                                     # its screen point when the pull starts
H_ROOM = (CAM_END[0] + (desk_screen(H_DESK, (0, 0))[0][0] - 500) / CAM_END[2], CAM_END[1] + (desk_screen(H_DESK, (0, 0))[0][1] - 281.25) / CAM_END[2])
BOOK, WINDOW = (722, 300), (905, 120)                                           # the lit open book and the arched window, room plate units
t_dim = R3(END - 1.35); t_rise = R3(t23e - 0.2)
_hk = []
for tt in PULL_KEYS:             # rides the pull at H_ROOM, gliding to the book over the pull's second half
    f = SIG(min(1, max(0, (tt - (_tp0 + _tp1) / 2) / ((_tp1 - _tp0) / 2))))
    _hk.append((tt, room_screen((H_ROOM[0] + (BOOK[0] - H_ROOM[0]) * f, H_ROOM[1] + (BOOK[1] - H_ROOM[1]) * f), tt)))
hero_back = {'id': 'hero-back', 'type': 'shape', 'shape': 'dot', 'space': 'frame', 'time': [_tp0, END], 'z': 47, 'at': [0, 0], **hero_dot(),
             'streak': {'factor': 0.05, 'max': 8},   # r4 #76: a 26 u streak on the fast rise read as a yellow pill
             'heroMoment': 'the last light rises to the window and grows 4x into the dawn (PLAN 3.6)',
             'tracks': {'x': [[k, R3(p[0])] + (['linear'] if i else []) for i, (k, p) in enumerate(_hk)] + [[t_rise, BOOK[0]], [END, WINDOW[0], 'in']],
                        'y': [[k, R3(p[1])] + (['linear'] if i else []) for i, (k, p) in enumerate(_hk)] + [[t_rise, BOOK[1]], [R3(t_rise + 0.25), BOOK[1] + 6, 'out'], [END, WINDOW[1], 'in']],
                        'scale': [[t_rise, 1], [END, 2.0, 'in']]},
             '_why': 'the character stays in shot through the pull (skill §1.5), rests on the book under the lamp, then rises to the reading-room window (PLAN 3.6 ending; a 6 u dip before the rise is its anticipation, skill §4)'}
assert abs(_hk[0][1][0] - _hs[0]) < 0.5 and abs(_hk[0][1][1] - _hs[1]) < 0.5, ('hero jumps at the pull start', _hk[0], _hs)
ending = [
 {'id': 'dim', 'type': 'shape', 'shape': 'rect', 'space': 'frame', 'time': [t_dim, END], 'z': 46, 'at': [0, 0], 'size': [1000, 562.5], 'fill': '#000000',
  'tracks': {'opacity': [[t_dim, 0], [R3(t_dim + 0.8), 0.6, 'signature']]}, '_why': 'the lamp dims (3.6 ending)'},
 hero_back,
 {'id': 'dawn', 'type': 'shape', 'shape': 'rect', 'space': 'frame', 'time': [R3(END - 0.75), END], 'z': 48, 'at': [0, 0], 'size': [1000, 562.5], 'blend': 'add',
  'fill': {'radial': {'center': list(WINDOW), 'stops': [[0, '#FFE2B0'], [0.55, '#FFB54799'], [1, '#FFB54700']]}}, 'tracks': {'opacity': [[R3(END - 0.75), 0], [END, 0.55, 'in']]},   # r4 #77: a glow from the window, not a full-frame white-out
  '_why': 'dawn floods in through the arched window the hero rose to: the transition into the classroom (Unit 4 resolves out of the flare)'},
]
desk_audio = [clip(desk_u, c, 'voice', fadeIn=0.01, fadeOut=0.02) for c in ['L19', 'L20', 'L21', 'L22', 'L23']]
# A4 (item 17): measured with tools/audioqa.py on the full film at a flat -19.5, the score sat 28.7 / 24.3 / 27.3 / 26.3 /
# 25.2 dB under L19-L23 (target 22). Each line gets its own offset toward 22.5 dB (0.5 dB of margin), ramped in the gap
# before it (A4: music moves between lines, not under words); after L23 it rises to Unit 4's level (+4.5), so the score
# doesn't step at the board. L18 (21.4, in the room unit) keeps the flat gain.
LINE_OFFSET = {'L19': 6.2, 'L20': 1.8, 'L21': 4.8, 'L22': 3.8, 'L23': 2.7}
U4_LEVEL = 4.5
gk, prev_end, prev_off = [], desk_u.t(speech('L18')[1]), 0.0
for cid in ['L19', 'L20', 'L21', 'L22', 'L23']:
    s0, s1 = desk_u.t(speech(cid)[0]), desk_u.t(speech(cid)[1])
    a = max(prev_end, 0.0); b = max(a, R3(s0 - 0.05))
    gk += [[R3(a), prev_off], [R3(b), LINE_OFFSET[cid]]]
    prev_end, prev_off = s1, LINE_OFFSET[cid]
gk += [[R3(prev_end + 0.3), prev_off], [desk_u.duration, U4_LEVEL]]
desk_audio.append(music_clip(desk_u, MUSIC_GAIN, gainTrack=gk))
desk_audio += SFX_LIST   # each placed at its visual contact frame (unit time), 22 dB under the line it lands in
desk_json = {'id': desk_u.id, 'title': 'Unit 3b · the desk under the lamp, and the pull-out (PLAN 3.1-3.6)', 'duration': desk_u.duration, 'copy': 'assets/copy-desk.json',
             'assets': {**ASSETS, 'copy': {'src': 'assets/copy-desk.json', 'kind': 'copy'}},
             'cues': {'L19': t19, 'L20': t20, 'L21': t21, 'L22': t22, 'L23': t23, 'end': END}, 'camera': desk_cam, 'audio': desk_audio, 'duck': DUCK,
             'scenes': [{'id': 'desk', 'time': [0, END], 'nodes': nodes + pull + [flock, title23] + ending}]}

COPY_ROOM = {}
write(U / 'assets/copy-room.json', COPY_ROOM); write(U / 'assets/copy-desk.json', COPY)
write(U / 'room.json', room_json); write(U / 'desk.json', desk_json)
print('room', room_u.duration, 's; desk', desk_u.duration, 's; unit 3 film', U3_START, '-', U3_END)
