#!/usr/bin/env python3
"""Unit 2 · Work (PLAN.md 2.1-2.11), r3. Writes units/02-work/*.json.

Built in film order as separate unit files joined in video.json (like Unit 1's radio/sky split):
  street.json  2.1-2.3  the night street: the flock lands and lights the windows; push through one lit window to a
                        search; whip along the street to a voice note and a document (L08-L10).
Every time comes from plan/timeline.json; every size cites STANDARDS; images are the delivered plates (or their
labelled placeholders until Codex's -L/-R halves arrive: U2-facade-A, -A-lit; the builder takes the windows from the
lit twin's difference as soon as the real pair is in, see windows_A()).
"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib import *

U = CUT / 'units/02-work'
COPY = {}

# ---------------- timing ----------------
U1_END = R3(json.loads((CUT / 'units/01-scale/radio.json').read_text())['duration'] + json.loads((CUT / 'units/01-scale/sky.json').read_text())['duration'])
L08s, L08e = speech('L08'); L09s, L09e = speech('L09'); L10s, L10e = speech('L10'); L11s, L11e = speech('L11')
st = Unit('u2-street', U1_END, TL['L11']['at'])
s = st.t

IMGU2 = lambda i: img_src('units/02-work', i)
ASSETS = {i: IMGU2(i) for i in ['U2-sky-night', 'U2-skyline-night', 'U2-facade-A', 'U2-facade-A-lit', 'U2-facade-B', 'U2-facade-C', 'U2-street-ground',
                                'U2-power-lines', 'U2-data-cable', 'U2-window-search', 'U2-window-voice', 'U2-window-document']}
ASSETS['U1-starling-sheet'] = {'src': '../01-scale/assets/img/U1-starling-sheet.png', 'kind': 'image'}

# ---------------- the street (world units; camera at rest frames A) ----------------
# Three facades side by side, straight on, all at the focus plane (d 1): A in the middle fills 84% of the frame width
# (I2), B and C show at the edges. Behind: the night sky (d 6) and the far skyline (d 3). In front: the street strip
# (d 0.85) and the overhead power and data lines (d 0.6): the foreground layer that moves fastest (I8).
FA = [80, 30, 840, 472.5]
FB = [FA[0] - FA[2], FA[1], FA[2], FA[3]]
FC = [FA[0] + FA[2], FA[1], FA[2], FA[3]]
NIGHT_AIR = '#16233A'      # the city-glow airlight at night (Koschmieder haze target), sampled from U2-street-night's sky

def windows_A():
    """Window rectangles on facade A in world units. From the lit twin's difference (tools/find_windows.py --lit) once
    the real plates are in; until then a provisional grid on the placeholder, flagged so the gate can't pass it."""
    f = U / 'assets/U2-facade-A.windows.json'
    if f.exists():
        R = json.loads(f.read_text()); return [[FA[0] + x * FA[2], FA[1] + y * FA[3], w * FA[2], h * FA[3]] for x, y, w, h in R], False
    cols, rows, x0, y0, cw, ch = 9, 6, FA[0] + 100, FA[1] + 70, 71, 56
    return [[R3(x0 + c * cw + 18), R3(y0 + r * ch + 8), 34, 40] for r in range(rows) for c in range(cols)], True
WIN_A, PROVISIONAL = windows_A()
W1 = WIN_A[len(WIN_A) // 2 + 1]          # the search window: middle row, just right of centre (the hero's window)

plates = [
  {'id': 'sky', 'type': 'image', 'asset': 'U2-sky-night', 'at': [-400, -160], 'size': [1800, 1012.5], 'depth': {'d': 6, 'hazeColor': NIGHT_AIR}, 'z': 0},
  {'id': 'skyline', 'type': 'image', 'asset': 'U2-skyline-night', 'at': [-500, 40], 'size': [2000, 555.6], 'depth': {'d': 3, 'hazeColor': NIGHT_AIR}, 'z': 1,
   '_why': 'far towers between and above the roofs'},
  {'id': 'facade-B', 'type': 'image', 'asset': 'U2-facade-B', 'at': FB[:2], 'size': FB[2:], 'depth': {'d': 1}, 'z': 2},
  {'id': 'facade-C', 'type': 'image', 'asset': 'U2-facade-C', 'at': FC[:2], 'size': FC[2:], 'depth': {'d': 1}, 'z': 2},
  {'id': 'facade-A', 'type': 'image', 'asset': 'U2-facade-A', 'at': FA[:2], 'size': FA[2:], 'depth': {'d': 1}, 'z': 3},
  {'id': 'street', 'type': 'image', 'asset': 'U2-street-ground', 'at': [-900, 470], 'size': [2800, 437.5], 'depth': {'d': 0.85}, 'z': 7,
   '_why': 'wet asphalt and kerb at the facades\' feet: the nearer layer (I8)'},
  {'id': 'lines', 'type': 'image', 'asset': 'U2-power-lines', 'at': [-600, -110], 'size': [2200, 458.3], 'depth': {'d': 0.6}, 'z': 9,
   'edgeFade': {'bottom': 0.55}, '_why': 'overhead wires: foreground parallax; the electron stream of 2.7 runs along them. The plate\'s lower half is a strip of roofs seen from the street, which would sit over facade A: it fades out, leaving wires and pole'},
]
for p in plates: p.update({'space': 'world', 'time': [0, st.duration]})

# ---------------- 2.1 L08: the flock lands and every window lights (P16 handover, PLAN 1.14 -> 2.1) ----------------
SPRITE = {'asset': 'U1-starling-sheet', 'frames': 8, 'flapHz': [2.6, 3.4], 'glideFrame': 2, 'glide': {'share': 0.25, 'period': 2.4}}
t_every, t_work = word('L08', 'every'), word('L08', 'work')
centres = [[R3(x + w / 2), R3(y + h / 2)] for x, y, w, h in WIN_A]
NB = len(centres) + 1
land = {'id': 'land-birds', 'type': 'swarm', 'space': 'world', 'time': [0, s(t_work + 0.6)], 'z': 8, 'seed': 2208, 'step': 1 / 60,
  'depth': {'d': 1},
  'populations': [{'id': 'B', 'count': NB, 'colors': ['black'], 'weights': [1], 'size': [9, 12], 'shape': 'sprite', 'sprite': {**SPRITE, 'tint': 'textWarm', 'tintAmount': 0.7},
                   '_why': 'at night the birds are lit from below by the street, as the room birds were lit by the dial: dark birds vanish against a night sky',
                   'depthBands': [{'share': 1.0, 'size': 1.0, 'alpha': 0.95, 'parallax': 1.0}]}],
  'hero': {'population': 'B', 'index': 0, 'size': 3.2, 'coreColor': 'heroAmber', 'haloColor': 'heroAmber', 'haloRadius': 10,
           'source': {'fall': {'time': [0, s(t_every)], 'from': [600, -40], 'to': [W1[0] + W1[2] / 2, W1[1] + W1[3] / 2], 'ease': 'signature'}},
           '_why': 'the hero token continues the dive from Unit 1 (x 600) and is the first window to light (PLAN character)'},
  'sources': [{'id': 'dive', 'population': 'B', 'range': [1, NB], 'kind': 'edges', 'birth': [0, 0.8], 'speed': [260, 340],
               'ribbons': [{'from': [500, -60], 'dir': [0.05, 1], 'width': 1100}], '_why': 'the dive continues from above the frame'}],
  'render': {'headingRate': 8, 'headingMinSpeed': 25},
  'phases': [{'id': 'into-windows', 'time': [0, s(t_work + 0.6)], 'members': {'population': 'B', 'range': [1, NB]},
              'forces': {'seek': {'targets': {'points': centres}, 'assign': 'nearest', 'delayBy': 'distance', 'delayRange': [0, R3(s(t_work) - s(L08s) - 0.6)],
                                  'arrive': {'maxSpeed': 380, 'slowRadius': 30, 'k': 48, 'damping': 9}, 'consumeAt': 2.5},
                         '_why': 'each bird flies into one window and is gone; arrivals spread so the last window lights at "work" (2.1)'}}]}
lights = {'id': 'windows-A', 'type': 'lights', 'space': 'world', 'time': [0, st.duration], 'z': 4, 'depth': {'d': 1},
  'at': FA[:2], 'size': FA[2:], 'rects': WIN_A,
  'ignite': {'time': [s(L08s), s(t_work)], 'order': 'wave', 'from': [FA[0], FA[1]], 'ramp': 0.3, 'swarm': 'land-birds', 'pad': 3, '_why': 'a window lights where its bird lands'},
  'flicker': {'amount': 0.05, 'hz': [0.15, 0.5]}, 'level': [0.8, 1.0]}
if PROVISIONAL: lights.update({'color': '#FFCF8A', 'blend': 'screen', '_provisional': 'placeholder facade: colour fills on a provisional grid until U2-facade-A(-lit) arrive'})
else: lights.update({'litAsset': 'U2-facade-A-lit'})

# ---------------- 2.2 L09: push through the hero's window to the search (P13 example in a real window) ----------------
# The interior (U2-window-search) sits behind window W1 and is seen only through it (`through`), slightly deeper than
# the facade (d 1.15), so the frame passes out of shot faster than the room grows (I8). The camera follows the optimal
# zoom-and-pan path (van Wijk & Nuij 2003) so the window stays in view all the way in.
D_IN = 1.15
IN_W = W1[2] * 1.9                                       # interior plate width: covers the window with margin at its depth
IN = [R3(W1[0] + W1[2] / 2 - IN_W / 2), R3(W1[1] + W1[3] / 2 - IN_W * 0.5625 * 0.45), R3(IN_W), R3(IN_W * 0.5625)]
interior = {'id': 'room-search', 'type': 'image', 'asset': 'U2-window-search', 'space': 'world', 'time': [0, st.duration], 'z': 3.5,
  'at': IN[:2], 'size': IN[2:], 'depth': {'d': D_IN}, 'through': {'rect': W1, 'd': 1}}
# laptop screen quad measured on U2-window-search (fractions of the plate): TL .533,.4996  TR .755,.507  BR .741,.7685  BL .513,.744
SC = [IN[0] + 0.6355 * IN[2], IN[1] + 0.6295 * IN[3]]   # screen centre (world, at the interior's depth)
SCW, SCH = 0.222 * IN[2], 0.252 * IN[3]
# final framing: the screen 430 u wide on screen, centred a little above frame centre (camera at the interior's depth)
Z_IN = 430 / SCW                                          # zoom at the interior's plane
Z_CAM = 1 + (Z_IN - 1) * D_IN                             # camera zoom that gives Z_IN at depth D_IN (lib.depth_project)
REST = (W / 2, H / 2)
CAM_SCREEN = (R3(REST[0] + (SC[0] - REST[0]) * D_IN), R3(REST[1] + (SC[1] + SCH * 0.08 - REST[1]) * D_IN), R3(Z_CAM))
TEXT_PX = 34                                              # T1: 34 u effective on screen
tz = TEXT_PX / Z_IN                                       # world size at the interior's depth

t_push0, t_push1 = R3(L09s - 0.75), R3(L09s + 0.55)
t_written = word('L09', 'written')
screen = {'id': 'screen', 'type': 'group', 'space': 'world', 'time': [s(t_push1 - 0.2), st.duration], 'z': 3.6, 'depth': {'d': D_IN},
  'through': {'rect': W1, 'd': 1}, 'origin': SC, 'tracks': {'rotation': [[0, 1.0]], 'skewX': [[0, -8.3]]},
  '_why': 'text laid onto the laptop screen in its own perspective (rotation 1.0, skew -8.3 deg, measured from the quad)',
  'children': [
    {'id': 'screen-on', 'type': 'shape', 'shape': 'rect', 'at': [R3(SC[0] - SCW / 2), R3(SC[1] - SCH / 2)], 'size': [R3(SCW), R3(SCH)], 'fill': '#EEF1F5',
     'tracks': {'opacity': [[s(t_push1 - 0.2), 0], [s(t_push1 + 0.2), 1, 'enter']]}, '_why': 'the screen wakes: dark text on a lit screen gives T6 contrast'},
  ]}
def screen_lines(key_base, lines, t0, t1, cps=None, top=None):
    out = []; lh = tz * 1.25; y0 = SC[1] - SCH / 2 + tz * 1.1 if top is None else top
    for i, ln in enumerate(lines):
        k = f'{key_base}{i}'; COPY[k] = ln
        n = {'id': f'{key_base}{i}', 'type': 'text', 'copy': k, 'font': 'body', 'size': R3(tz), 'color': '#1D2430', 'align': 'left', 'tier': 'T1',
             'at': [R3(SC[0] - SCW / 2 + tz * 0.7), R3(y0 + i * lh)], 'time': [s(t0), s(t1)],
             'tracks': {'opacity': [[s(t0), 0], [s(t0 + 0.15), 1], [s(t1 - 0.25), 1], [s(t1), 0, 'exit']]}}
        if cps: n['reveal'] = {'mode': 'type', 'cps': cps, 'at': s(t0 + sum(len(x) for x in lines[:i]) / cps)}
        out.append(n)
    return out
q_t0 = R3(t_push1 + 0.05)
screen['children'] += screen_lines('q', ['how do I fix a', 'leaking tap?'], q_t0, R3(t_written - 0.05), cps=16)
screen['children'] += screen_lines('a', ['Turn off the water,', 'then replace', 'the washer.'], t_written, R3(L10s - 0.15))

# ---------------- camera ----------------
CAM_WIDE = (500, 266, 1.0)
cam = {'zoomSpace': 'log',
  'x': [[0, CAM_WIDE[0]], [s(t_push0), CAM_WIDE[0]], [s(t_push1), CAM_SCREEN[0]]],
  'y': [[0, CAM_WIDE[1]], [s(t_push0), CAM_WIDE[1]], [s(t_push1), CAM_SCREEN[1]]],
  'zoom': [[0, 1.0], [s(t_push0), 1.06, 'signature'], [s(t_push1), CAM_SCREEN[2]]],
  'paths': [{'time': [s(t_push0), s(t_push1)], 'ease': 'signature', '_why': 'smooth zoom-and-pan into the window'}],
  'focus': [[0, 1], [s(t_push0), 1], [s(t_push1), D_IN, 'signature']],
  '_why': 'hold wide while the windows light (calm, Premium); one continuous push into the hero\'s window'}

street_json = {'id': st.id, 'title': 'Unit 2a · the night street (PLAN 2.1-2.3)', 'duration': st.duration, 'copy': 'assets/copy-street.json',
  'assets': {**ASSETS, 'copy': {'src': 'assets/copy-street.json', 'kind': 'copy'}},
  'cues': {'L08': s(L08s), 'L09': s(L09s), 'L10': s(L10s), 'end': st.duration},
  'camera': cam,
  'audio': [clip(st, 'L08', 'voice'), clip(st, 'L09', 'voice'), clip(st, 'L10', 'voice'), music_clip(st, -15)],
  'duck': [{'bus': 'music', 'under': 'voice', 'depth_dB': -9, 'attack': 0.05, 'release': 0.4, 'threshold_dB': -40, '_rule': 'A4'}],
  'scenes': [{'id': 'street', 'time': [0, st.duration], 'nodes': plates + [lights, interior, screen, land]}]}

write(U / 'assets/copy-street.json', COPY); write(U / 'street.json', street_json)
print(f'street {st.duration} s ({st.start}-{st.end}); windows {len(WIN_A)}{" (provisional)" if PROVISIONAL else ""}; screen zoom {Z_IN:.1f}, text world {tz:.2f}')
