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
T_WHIP = R3(word('L10', 'voice') - 0.05)                  # the whip pan to the next window lands on "voice"
st = Unit('u2-street', U1_END, T_WHIP)
wn = Unit('u2-windows', T_WHIP, TL['L11']['at'])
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
# neighbours abut A: each plate's building occupies only part of its frame (alpha, measured: A x .061-.939, B .058-.940,
# C .125-.874), so B's right wall meets A's left wall and C's left wall meets A's right wall
FB = [R3(FA[0] + 0.061 * FA[2] - 0.940 * FA[2] + 6), FA[1], FA[2], FA[3]]   # 6 u under A: no sliver of sky between the walls
FC = [R3(FA[0] + 0.939 * FA[2] - 0.125 * FA[2] - 6), FA[1], FA[2], FA[3]]
FOOT = R3(FA[1] + 0.988 * FA[3])                          # the facades' foot (alpha)
NIGHT_AIR = '#16233A'      # the city-glow airlight at night (Koschmieder haze target), sampled from U2-street-night's sky

def windows_A():
    """Window rectangles on facade A in world units. From the lit twin's difference (tools/find_windows.py --lit) once
    the real plates are in; until then a provisional grid on the placeholder, flagged so the gate can't pass it."""
    f = U / 'assets/U2-facade-A.windows.json'
    if f.exists():
        R = json.loads(f.read_text()); g = 0.08   # bands sit inside the panes' bright core: grow each 8% a side so the lit reveal covers the whole pane
        return [[R3(FA[0] + (x - g * w) * FA[2]), R3(FA[1] + (y - g * h) * FA[3]), R3(w * (1 + 2 * g) * FA[2]), R3(h * (1 + 2 * g) * FA[3])] for x, y, w, h in R], False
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
  {'id': 'street', 'type': 'image', 'asset': 'U2-street-ground', 'at': [-900, R3(FOOT - 0.735 * 437.5)], 'size': [2800, 437.5], 'depth': {'d': 1}, 'z': 1.5,
   '_delivered': 'the plate came with an opaque black band above the kerb (asked: transparent). Until the redo, it sits behind the facades with the wheels of the parked cars (73.5% down) at their foot, so the band is hidden; same depth as the facades so parallax never shows it',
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
  'populations': [{'id': 'B', 'count': NB, 'colors': ['black'], 'weights': [1], 'size': [15, 19], 'shape': 'sprite', 'sprite': {**SPRITE, 'tint': 'textWarm', 'tintAmount': 0.35},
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
# Two-stage push (I8). Stage 1 (smooth zoom-and-pan): from the wide street to window W1 filling the frame with a 6%
# margin, the camera centred on it at the facade's plane: we are at the glass. Stage 2: on into the room, to the laptop
# screen (SCREEN_W u wide on screen). The interior plate is scaled like a room seen through that window (its width at
# the end of stage 1 is 1.5 frame widths, centred) and dissolves in over the lit glass during the second half of stage 1.
REST = (W / 2, H / 2)
W1c = (W1[0] + W1[2] / 2, W1[1] + W1[3] / 2)
Z1 = max(W / W1[2], H / W1[3]) * 1.12
CAM_GLASS = (R3(W1c[0]), R3(W1c[1]), R3(Z1))
ZI1 = 1 + (Z1 - 1) / D_IN
IC = (REST[0] + (W1c[0] - REST[0]) / D_IN, REST[1] + (W1c[1] - REST[1]) / D_IN)   # frame centre on the interior plane at the glass
IN_W = R3(1.5 * W / ZI1)
SQ = {'tl': (.533, .4996), 'tr': (.755, .507), 'br': (.741, .7685), 'bl': (.513, .744)}   # laptop screen quad on U2-window-search (fractions)
SCF = (sum(v[0] for v in SQ.values()) / 4, sum(v[1] for v in SQ.values()) / 4)
SCREEN_W = 460                                             # the screen fills 46% of the frame width at the end (I2: the subject)

def place(k):
    """Interior placement with the frame centre at the glass on plate fraction lerp(centre, screen, k), and the end camera."""
    ax, ay = 0.5 + (SCF[0] - 0.5) * k, 0.5 + (SCF[1] - 0.5) * k
    IN = [R3(IC[0] - ax * IN_W), R3(IC[1] - ay * IN_W * 0.5625), IN_W, R3(IN_W * 0.5625)]
    SC = [R3(IN[0] + SCF[0] * IN[2]), R3(IN[1] + SCF[1] * IN[3])]; SCW, SCH = 0.222 * IN[2], 0.252 * IN[3]
    Z_IN = SCREEN_W / SCW
    CAM = (R3(REST[0] + (SC[0] - REST[0]) * D_IN), R3(REST[1] + (SC[1] + SCH * 0.05 - REST[1]) * D_IN), R3(1 + (Z_IN - 1) * D_IN))
    return IN, SC, SCW, SCH, Z_IN, CAM

def push_ok(IN, CAM_SCREEN):
    """Wherever the interior is visible (from 60% of stage 1), the part of window W1 inside the frame is covered by it;
    in stage 2 the window frame never comes back into shot."""
    lerp3 = lambda a, b, f: tuple(a[q] + (b[q] - a[q]) * f for q in range(3))
    for cam_ in [lerp3((500, 266, 1.0), CAM_GLASS, f) for f in (0.6, 0.7, 0.8, 0.9, 1.0)] + [lerp3(CAM_GLASS, CAM_SCREEN, f / 10) for f in range(11)]:
        (wx, wy), (ww, wh) = depth_project(W1[:2], W1[2:], 1, cam_); (ix, iy), (iw, ih) = depth_project(IN[:2], IN[2:], D_IN, cam_)
        vx0, vy0, vx1, vy1 = max(wx, 0), max(wy, 0), min(wx + ww, W), min(wy + wh, H)
        if vx1 > vx0 and vy1 > vy0 and not (ix <= vx0 + 0.5 and iy <= vy0 + 0.5 and ix + iw >= vx1 - 0.5 and iy + ih >= vy1 - 0.5): return False
        if cam_[2] >= CAM_GLASS[2] - 1e-6 and not (wx <= 0 and wy <= 0 and wx + ww >= W and wy + wh >= H): return False
    return True
# solve: the largest k (screen nearest the window centre, so stage 2 is the shortest move) that keeps both conditions
for k in [x / 20 for x in range(20, -1, -1)]:
    IN, SC, SCW, SCH, Z_IN, CAM_SCREEN = place(k)
    if push_ok(IN, CAM_SCREEN): break
else: raise AssertionError('no interior placement keeps the window covered and its frame out of shot')
interior = {'id': 'room-search', 'type': 'image', 'asset': 'U2-window-search', 'space': 'world', 'time': [0, st.duration], 'z': 4.5,
  'at': IN[:2], 'size': IN[2:], 'depth': {'d': D_IN}, 'through': {'rect': W1, 'd': 1}}
TEXT_PX = 36                                              # T1: 36 u effective on screen (>= 33)
tz = TEXT_PX / Z_IN                                       # world size at the interior's depth

t_push0 = R3(L08e + 0.3); t_glass = R3(t_push0 + 1.0); t_push1 = R3(t_glass + 0.8)   # breathe after "work", 1.0 s to the glass, 0.8 s into the room
t_written = word('L09', 'written')
interior['tracks'] = {'opacity': [[s(t_push0), 0], [s(t_push0 + 0.6 * (t_glass - t_push0)), 0], [s(t_glass), 1, 'signature']]}
interior['_why'] = 'seen only through window W1; the lit glass dissolves into the room behind it in the second half of the approach'
screen = {'id': 'screen', 'type': 'group', 'space': 'world', 'time': [s(t_glass), st.duration], 'z': 4.6, 'depth': {'d': D_IN},
  'through': {'rect': W1, 'd': 1}, 'origin': SC, 'tracks': {'rotation': [[0, 1.0]], 'skewX': [[0, -8.3]]},
  '_why': 'text laid onto the laptop screen in its own perspective (rotation 1.0, skew -8.3 deg, measured from the quad)',
  'children': [
    {'id': 'screen-on', 'type': 'shape', 'shape': 'rect', 'at': [R3(SC[0] - SCW / 2), R3(SC[1] - SCH / 2)], 'size': [R3(SCW), R3(SCH)], 'fill': '#EEF1F5',
     'tracks': {'opacity': [[s(t_glass), 0], [s(t_glass + 0.3), 1, 'enter']]}, '_why': 'the screen wakes: dark text on a lit screen gives T6 contrast'},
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
# the question types as the room comes into focus; the answer arrives on "back" and holds to the whip (>= 2 s, T8)
q_t0 = R3(t_glass + 0.15); t_ans = R3(max(word('L09', 'back'), t_push1 + 0.25))
screen['children'] += screen_lines('q', ['how do I fix a', 'leaking tap?'], q_t0, R3(t_ans - 0.05), cps=30)
screen['children'] += screen_lines('a', ['Turn off the water,', 'then replace', 'the washer.'], t_ans, st.end)
assert st.end - t_ans >= 2.0, 'answer on screen < 2 s (T8)'

# ---------------- camera ----------------
CAM_WIDE = (500, 266, 1.0)
cam = {'zoomSpace': 'log',
  'x': [[0, CAM_WIDE[0]], [s(t_push0), CAM_WIDE[0]], [s(t_glass), CAM_GLASS[0]], [s(t_push1), CAM_SCREEN[0], 'signature'], [R3(st.duration - 0.2), CAM_SCREEN[0]], [st.duration, R3(CAM_SCREEN[0] + 2 * W / CAM_SCREEN[2]), 'in']],
  'y': [[0, CAM_WIDE[1]], [s(t_push0), CAM_WIDE[1]], [s(t_glass), CAM_GLASS[1]], [s(t_push1), CAM_SCREEN[1], 'signature']],
  'zoom': [[0, 1.0], [s(t_push0), 1.06, 'signature'], [s(t_glass), CAM_GLASS[2]], [s(t_push1), CAM_SCREEN[2], 'signature']],
  'paths': [{'time': [s(t_push0), s(t_glass)], 'ease': 'in', '_why': 'smooth zoom-and-pan to the glass, accelerating (ease in) so it flows into stage 2, which eases out'}],
  'focus': [[0, 1], [s(t_push0), 1], [s(t_glass), D_IN, 'signature']],
  '_whip': 'the last 0.2 s: a whip pan right (two frame widths at this zoom), accelerating; the next unit lands it',
  '_why': 'hold wide while the windows light (calm, Premium); one continuous push into the hero\'s window'}

street_json = {'id': st.id, 'title': 'Unit 2a · the night street (PLAN 2.1-2.2)', 'duration': st.duration, 'copy': 'assets/copy-street.json',
  'assets': {**ASSETS, 'copy': {'src': 'assets/copy-street.json', 'kind': 'copy'}},
  'cues': {'L08': s(L08s), 'L09': s(L09s), 'L10': s(L10s), 'end': st.duration},
  'camera': cam,
  'audio': [clip(st, 'L08', 'voice'), clip(st, 'L09', 'voice'), clip(st, 'L10', 'voice'), music_clip(st, -15)],   # L10 starts here and plays on under the windows unit
  'duck': [{'bus': 'music', 'under': 'voice', 'depth_dB': -9, 'attack': 0.05, 'release': 0.4, 'threshold_dB': -40, '_rule': 'A4'}],
  'scenes': [{'id': 'street', 'time': [0, st.duration], 'nodes': plates + [lights, interior, screen, land]}]}

write(U / 'assets/copy-street.json', COPY); write(U / 'street.json', street_json)

# ================= 2.3 L10 "A voice becomes text; a long document, a summary." (u2-windows) =================
# Two real windows on the same street, joined by whip pans (motion-blurred; the cut hides inside the blur). Each
# plate fills the frame (I2): the voice window, then the document window to its right in world space.
w = wn.t; COPY2 = {}
VO, DO = [0, 0, 1000, 562.5], [1000, 0, 1000, 562.5]
t_text, t_long, t_summ = word('L10', 'text'), word('L10', 'long'), word('L10', 'summary')
T_WHIP2 = R3(t_long - 0.12)
# the phone on U2-window-voice (fraction .765, .39); the text settles over the dark wall and sky to the left
PHONE = (VO[0] + 0.765 * VO[2], VO[1] + 0.39 * VO[3])
CAM_V = (565, 262, 1.15)            # the window, the silhouette and the dark wall to its left (view x 130-1000)
CAM_D = (1688, 330, 1.6)            # the report on the desk, lit by the lamp
def wave_points(x0, x1, y, amp, cycles, n=90):
    import math
    return [[R3(x0 + (x1 - x0) * i / n), R3(y + amp * math.sin(i / n * cycles * 2 * math.pi) * math.sin(math.pi * i / n))] for i in range(n + 1)]
WAVE_Y = PHONE[1] - 6
wave = {'id': 'voice-wave', 'type': 'path', 'space': 'world', 'z': 3, 'time': [w(word('L10', 'voice')), w(t_text + 0.45)],
  'points': wave_points(PHONE[0] - 18, 330, WAVE_Y, 22, 7)[::-1], 'curve': 'smooth',
  'draw': [[w(word('L10', 'voice')), 0], [w(t_text), 1, 'out']], 'tip': None,
  'brush': {'width': 4.0, 'color': 'textWarm', 'roughness': 0, 'grain': 0, 'substrokes': 1, 'seed': 7},
  'tracks': {'opacity': [[w(t_text), 1], [w(t_text + 0.45), 0, 'exit']]}, 'strokeRole': 'primary',
  'style': {'filter': 'drop-shadow(0px 1px 4px rgba(0,0,0,0.85))'},
  '_why': 'her voice leaves the phone as a wave across the wall (4 u, L2), then settles into the words it carried'}
wave.pop('tip')
def tline(id_, key, text, size, tier, at, t0, t1, cps=None, font='display', color='textWarm', align='left'):
    COPY2[key] = text
    n = {'id': id_, 'type': 'text', 'copy': key, 'font': font, 'size': size, 'color': color, 'align': align, 'tier': tier, 'space': 'world', 'z': 4,
         'at': at, 'time': [w(t0), w(t1)], 'style': {'filter': 'drop-shadow(0px 2px 6px rgba(0,0,0,0.95))'},
         'tracks': {'opacity': [[w(t0), 0], [w(t0 + 0.2), 1], [w(t1 - 0.25), 1], [w(t1), 0, 'exit']]}}
    if cps: n['reveal'] = {'mode': 'type', 'cps': cps, 'at': w(t0)}
    return n
TV = 36 / CAM_V[2]                  # T1 36 u on screen
voice_text = [tline('v1', 'v1', 'Pick up milk', TV, 'T1', [190, WAVE_Y - TV * 0.7], t_text, T_WHIP2 + 0.1, cps=34),
              tline('v2', 'v2', 'on the way home', TV, 'T1', [190, WAVE_Y + TV * 0.65], R3(t_text + 12 / 34), T_WHIP2 + 0.1, cps=34)]
# the report becomes a summary: the lamp-lit report glows on "long", and a paper card lifts from it on "summary"
REPORT = (DO[0] + 0.585 * DO[2], DO[1] + 0.62 * DO[3])
glow = {'id': 'report-glow', 'type': 'shape', 'shape': 'ellipse', 'space': 'world', 'z': 3, 'time': [w(T_WHIP2), wn.duration], 'blend': 'add',
  'center': [R3(REPORT[0]), R3(REPORT[1])], 'radius': [44, 18], 'fill': {'radial': {'stops': [[0, '#FFD9A066'], [1, '#FFD9A000']]}},
  'tracks': {'opacity': [[w(t_long), 0], [w(t_long + 0.3), 1], [w(t_summ), 1], [w(t_summ + 0.4), 0.4]]}}
TD = 36 / CAM_D[2]; CARD = [R3(REPORT[0] - 95), R3(REPORT[1] - 150), 150, 92]
COPY2['sum'] = 'Summary'; COPY2['sum2'] = '3 key points'
card = {'id': 'summary-card', 'type': 'group', 'space': 'world', 'z': 4, 'time': [w(t_summ - 0.05), wn.duration], 'origin': [R3(REPORT[0]), R3(REPORT[1])],
  'tracks': {'opacity': [[w(t_summ - 0.05), 0], [w(t_summ + 0.35), 1, 'enter']], 'scale': [[w(t_summ - 0.05), 0.25], [w(t_summ + 0.6), 1, 'enter']]},
  '_why': 'the long report folds into one card that lifts off it (2.3); a paper card, no outline (P12)',
  'children': [
    {'id': 'card-paper', 'type': 'shape', 'shape': 'rect', 'at': CARD[:2], 'size': CARD[2:], 'radius': 3, 'fill': 'paper', 'style': {'filter': 'drop-shadow(0px 4px 10px rgba(0,0,0,0.6))'}},
    {'id': 'card-title', 'type': 'text', 'copy': 'sum', 'font': 'display', 'size': R3(TD), 'color': '#1D2430', 'align': 'left', 'tier': 'T1', 'at': [R3(CARD[0] + 10), R3(CARD[1] + 22)]},
    {'id': 'card-sub', 'type': 'text', 'copy': 'sum2', 'font': 'body', 'size': R3(26 / CAM_D[2]), 'color': '#3A4250', 'align': 'left', 'tier': 'T2', 'at': [R3(CARD[0] + 10), R3(CARD[1] + 44)]}] +
    [{'id': f'card-l{i}', 'type': 'shape', 'shape': 'rect', 'at': [R3(CARD[0] + 12), R3(CARD[1] + 58 + i * 10)], 'size': [[110, 92, 70][i], 3.2], 'radius': 1.6, 'fill': '#9AA1AB', '_role': 'texture (T4): unreadable summary lines'} for i in range(3)]}
plates2 = [{'id': 'voice-window', 'type': 'image', 'asset': 'U2-window-voice', 'at': VO[:2], 'size': VO[2:], 'space': 'world', 'z': 1, 'time': [0, wn.duration]},
           {'id': 'document-window', 'type': 'image', 'asset': 'U2-window-document', 'at': DO[:2], 'size': DO[2:], 'space': 'world', 'z': 1, 'time': [0, wn.duration]}]
ARRIVE = 0.3
cam2 = {'zoomSpace': 'log',
  'x': [[0, R3(CAM_V[0] - 2 * W / CAM_V[2])], [ARRIVE, CAM_V[0], 'out'], [w(T_WHIP2), CAM_V[0]], [w(T_WHIP2 + 0.35), CAM_D[0], 'signature']],
  'y': [[0, CAM_V[1]], [w(T_WHIP2), CAM_V[1]], [w(T_WHIP2 + 0.35), CAM_D[1], 'signature']],
  'zoom': [[0, CAM_V[2]], [w(T_WHIP2), R3(CAM_V[2] * 1.06)], [w(T_WHIP2 + 0.35), CAM_D[2], 'signature'], [wn.duration, R3(CAM_D[2] * 1.05)]],
  '_why': 'lands the whip from the search window (eases out), a slow 6% push while she speaks, a whip right to the report, a slow push to the end'}
ASSETS2 = {i: IMGU2(i) for i in ['U2-window-voice', 'U2-window-document']}
windows_json = {'id': wn.id, 'title': 'Unit 2b · two windows on the street (PLAN 2.3)', 'duration': wn.duration, 'copy': 'assets/copy-windows.json',
  'assets': {**ASSETS2, 'copy': {'src': 'assets/copy-windows.json', 'kind': 'copy'}},
  'cues': {'voice': 0, 'long': w(t_long), 'summary': w(t_summ), 'end': wn.duration}, 'camera': cam2,
  'audio': [music_clip(wn, -15)],
  'duck': [{'bus': 'music', 'under': 'voice', 'depth_dB': -9, 'attack': 0.05, 'release': 0.4, 'threshold_dB': -40, '_rule': 'A4'}],
  'scenes': [{'id': 'windows', 'time': [0, wn.duration], 'nodes': plates2 + [wave] + voice_text + [glow, card]}]}
write(U / 'assets/copy-windows.json', COPY2); write(U / 'windows.json', windows_json)
print(f'windows {wn.duration} s ({wn.start}-{wn.end})')
print(f'street {st.duration} s ({st.start}-{st.end}); windows {len(WIN_A)}{" (provisional)" if PROVISIONAL else ""}; glass zoom {Z1:.1f}, end zoom {CAM_SCREEN[2]:.1f}, text world {tz:.2f}')
