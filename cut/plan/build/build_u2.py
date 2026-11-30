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
  'populations': [{'id': 'B', 'count': NB, 'colors': ['black'], 'weights': [1], 'size': [15, 19], 'shape': 'sprite', 'sprite': {**SPRITE, 'tint': 'sunlitAmber', 'tintAmount': 0.8},   # r4 #31: warm, lit birds at night (a 0.35 grey tint read as white scratches)
                   '_why': 'at night the birds are lit from below by the street, as the room birds were lit by the dial: dark birds vanish against a night sky',
                   'depthBands': [{'share': 1.0, 'size': 1.0, 'alpha': 0.95, 'parallax': 1.0}]}],
  'hero': {'population': 'B', 'index': 0, **hero_swarm(), '_rule': 'I13 (gate 4l: was size 3.2, haloRadius 10: core 1.9 u, field 16 u)',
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
q_t0 = R3(t_glass + 0.3); Q_CPS = 40   # T1: types once the push has the screen near its end zoom, a little faster (gate 4l: from +0.15 at 30 cps it drew 29.8 u)
t_ans = R3(max(word('L09', 'back'), t_push1 + 0.25))
screen['children'] += screen_lines('q', ['how do I fix a', 'leaking tap?'], q_t0, R3(t_ans - 0.05), cps=Q_CPS)
screen['children'] += screen_lines('a', ['Turn off the water,', 'then replace', 'the washer.'], t_ans, st.end)
assert st.end - t_ans >= 2.0, 'answer on screen < 2 s (T8)'
assert q_t0 + 26 / Q_CPS <= t_ans - 0.05, 'question still typing when the answer arrives'

# ---------------- camera ----------------
CAM_WIDE = (500, 266, 1.0)
cam = {'zoomSpace': 'log',
  'x': [[0, CAM_WIDE[0]], [s(t_push0), CAM_WIDE[0]], [s(t_glass), CAM_GLASS[0]], [s(t_push1), CAM_SCREEN[0], 'signature'], [R3(st.duration - 0.2), CAM_SCREEN[0]], [st.duration, R3(CAM_SCREEN[0] + 2 * W / CAM_SCREEN[2]), 'in']],
  # r4 #29: the film cut from the dusk sky to a flat facade with nothing shared. The street now opens on the sky above the
  # roofs, where the flock is coming down, and tilts down onto the facade as the birds land (the flock carries across).
  'y': [[0, -40], [0.9, CAM_WIDE[1], 'signature'], [s(t_push0), CAM_WIDE[1]], [s(t_glass), CAM_GLASS[1]], [s(t_push1), CAM_SCREEN[1], 'signature']],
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
  'points': wave_points(PHONE[0] - 18, 400, WAVE_Y, 22, 6), 'curve': 'smooth',   # r4 #35: drawn from the phone outward, and only across the wall (x 375-590), not over the street view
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
# One short line, typed fast, so it is whole and readable before the whip (r3 render: the two-line note was
# still typing 'on th' when the camera left).
voice_text = [tline('v1', 'v1', 'Pick up milk', TV, 'T1', [398, WAVE_Y - TV * 0.7], t_text, T_WHIP2 + 0.1, cps=40)]   # r4 #36: on the wall where the wave ends, not on the street
# the report becomes a summary: the lamp-lit report glows on "long", and a paper card lifts from it on "summary"
REPORT = (DO[0] + 0.585 * DO[2], DO[1] + 0.62 * DO[3])
glow = {'id': 'report-glow', 'type': 'shape', 'shape': 'ellipse', 'space': 'world', 'z': 3, 'time': [w(T_WHIP2), wn.duration], 'blend': 'add',
  'center': [R3(REPORT[0]), R3(REPORT[1])], 'radius': [44, 18], 'fill': {'radial': {'stops': [[0, '#FFD9A066'], [1, '#FFD9A000']]}},
  'tracks': {'opacity': [[w(t_long), 0], [w(t_long + 0.3), 1], [w(t_summ), 1], [w(t_summ + 0.4), 0.4]]}}
TD = 40 / CAM_D[2]; CARD = [R3(REPORT[0] - 95), R3(REPORT[1] - 150), 150, 92]
# one must-read word, the word the narration says (s-codex-047: the card is settled about 0.36 s before the whip, too short to read a
# second line on first viewing; the three key points are shown as three bulleted texture lines instead of words)
COPY2['sum'] = 'Summary'
card = {'id': 'summary-card', 'type': 'group', 'space': 'world', 'z': 4, 'time': [w(t_summ - 0.05), wn.duration], 'origin': [R3(REPORT[0]), R3(REPORT[1])],
  'tracks': {'opacity': [[w(t_summ - 0.05), 0], [w(t_summ + 0.35), 1, 'enter'], [R3(wn.duration - 0.22), 1], [R3(wn.duration - 0.1), 0, 'exit']], 'scale': [[w(t_summ - 0.05), 0.85], [w(t_summ + 0.35), 1, 'enter']]}, '_rule': 'T1/T2: a lift from 0.85, so its text never draws under tier while it is visible (gate 4l: from 0.25 it drew 25.6 u)',
  '_why': 'the long report folds into one card that lifts off it (2.3); a paper card, no outline (P12)',
  'children': [
    {'id': 'card-paper', 'type': 'shape', 'shape': 'rect', 'at': CARD[:2], 'size': CARD[2:], 'radius': 3, 'fill': 'paper', 'style': {'filter': 'drop-shadow(0px 4px 10px rgba(0,0,0,0.6))'}},
    {'id': 'card-title', 'type': 'text', 'copy': 'sum', 'font': 'display', 'size': R3(TD), 'color': '#1D2430', 'align': 'left', 'tier': 'T1', 'at': [R3(CARD[0] + 10), R3(CARD[1] + 22)], '_rule': 'T1 34 u at the lift\'s 0.85 (gate 4l: 36 u drew 31.6 u at scale 0.88)'}] +
    [{'id': f'card-b{i}', 'type': 'shape', 'shape': 'rect', 'at': [R3(CARD[0] + 12), R3(CARD[1] + 46 + i * 14)], 'size': [4.4, 4.4], 'radius': 2.2, 'fill': '#5A6270', '_role': 'texture (T4): the bullet of one key point'} for i in range(3)] +
    [{'id': f'card-l{i}', 'type': 'shape', 'shape': 'rect', 'at': [R3(CARD[0] + 22), R3(CARD[1] + 46.6 + i * 14)], 'size': [[108, 90, 70][i], 3.2], 'radius': 1.6, 'fill': '#9AA1AB', '_role': 'texture (T4): unreadable summary lines, three bullets = the key points'} for i in range(3)]}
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

# ======================================================================================================================
# 2.4-2.11. Shared helpers.
import copy, math, random
from PIL import Image as _Im
def plate(id_, asset, rect, z, d=1, unit_dur=None, **kw):
    n = {'id': id_, 'type': 'image', 'asset': asset, 'space': 'world', 'at': [R3(rect[0]), R3(rect[1])], 'size': [R3(rect[2]), R3(rect[3])],
         'z': z, 'depth': {'d': d}, 'time': [0, unit_dur]}
    n.update(kw); return n
def grid_rects(F, f, g=0.08):
    R = json.loads((U / 'assets' / f).read_text())
    return [[R3(F[0] + (x - g * w) * F[2]), R3(F[1] + (y - g * h) * F[3]), R3(w * (1 + 2 * g) * F[2]), R3(h * (1 + 2 * g) * F[3])] for x, y, w, h in R]
def label(id_, key, text, at, t0, t1, copyd, size=36, tier='T1', space='world', z=12):
    copyd[key] = text
    return {'id': id_, 'type': 'text', 'copy': key, 'font': 'display', 'size': size, 'color': 'textWarm', 'align': 'center', 'tier': tier, 'space': space, 'z': z,
            'at': at, 'time': [t0, t1], 'style': {'filter': 'drop-shadow(0px 2px 8px rgba(4,10,20,0.95))'},
            'tracks': {'opacity': [[t0, 0], [R3(t0 + 0.4), 1, 'enter'], [R3(t1 - 0.3), 1], [t1, 0, 'exit']]}}
def unit_json(u, title, copyf, assets, cam, audio, nodes, cues=None):
    return {'id': u.id, 'title': title, 'duration': u.duration, 'copy': f'assets/{copyf}',
            'assets': {**{i: IMGU2(i) for i in assets}, 'copy': {'src': f'assets/{copyf}', 'kind': 'copy'}},
            'cues': {**(cues or {}), 'end': u.duration}, 'camera': cam, 'audio': audio,
            'duck': [{'bus': 'music', 'under': 'voice', 'depth_dB': -9, 'attack': 0.05, 'release': 0.4, 'threshold_dB': -40, '_rule': 'A4'}],
            'scenes': [{'id': u.id, 'time': [0, u.duration], 'nodes': nodes}]}
VOICE = lambda u, *ids: [clip(u, i, 'voice') for i in ids]

# the windows unit leaves on a whip to the left, which the street pull-back lands
cam2['x'] += [[R3(wn.duration - 0.2), CAM_D[0]], [wn.duration, R3(CAM_D[0] - 2 * W / CAM_D[2]), 'in']]
write(U / 'windows.json', windows_json)

# ================= 2.4-2.6 (u2-city): L11 street pull-back, L12 the city from above, L13 the shelter notice =================
L11s, L11e = speech('L11'); L12s, L12e = speech('L12'); L13s, L13e = speech('L13')
cu = Unit('u2-city', TL['L11']['at'], TL['L14']['at']); c = cu.t; C3 = {}
street = [copy.deepcopy(p) for p in plates]
for p in street:
    p['time'] = [0, cu.duration]
    if p['id'] == 'sky': p.update({'at': [-700, -420], 'size': [2400, 1350]})
GLYPH_W = 2.8   # L3: 2 u at the city pull-back's widest zoom 0.75 is 2.67 u world, plus 5%
def facade_lights(id_, F, lit, f, z, t_on):
    return {'id': id_, 'type': 'lights', 'space': 'world', 'time': [0, cu.duration], 'z': z, 'depth': {'d': 1}, 'at': F[:2], 'size': F[2:], 'rects': grid_rects(F, f),
            'litAsset': lit, 'ignite': {'time': [t_on, R3(t_on + 0.5)], 'order': 'random', 'ramp': 0.25}, 'flicker': {'amount': 0.05, 'hz': [0.15, 0.5]}, 'level': [0.8, 1.0],
            'content': {'kind': 'wave-to-lines', 'time': [c(L11s), c(L11e - 0.6)], 'dur': 1.3, 'share': 0.6, 'color': 'white', 'alpha': 0.85, 'width': GLYPH_W},
            'strokeRole': 'secondary', '_rule': 'L3: inner detail of a window, >= 2 u at zoom 0.75 (gate 4l: 1.6 u world drew 1.21 u)',
            '_why': '2.4: in hundreds of windows a small speech wave settles into lines of text (secondary layer)'}
ASSETS.update({i: IMGU2(i) for i in ['U2-facade-B-lit', 'U2-facade-C-lit']})
city_lights = [facade_lights('lights-A', FA, 'U2-facade-A-lit', 'U2-facade-A.windows.json', 4, 0),
               facade_lights('lights-B', FB, 'U2-facade-B-lit', 'U2-facade-B.windows.json', 2.5, 0),
               facade_lights('lights-C', FC, 'U2-facade-C-lit', 'U2-facade-C.windows.json', 2.6, 0)]
# 2.5: a vertical whip up from the street lands on the city seen from above (U2-city-aerial-night), placed above the
# street in world space; billions of answers flicker cyan across it
AER = [0, -1500, 1000, 562.5]
T_UP = R3(L11e + 0.12)
rng = random.Random(12)
aer_r = json.loads((U / 'assets/U2-city-aerial.lights.json').read_text()); rng.shuffle(aer_r); aer_r = aer_r[:900]   # r4 #40: 2600 fast cyan flickers read as noise sprinkled on the map; 900 slower ones read as activity
aer_lights = {'id': 'answers', 'type': 'lights', 'space': 'world', 'time': [0, cu.duration], 'z': 6, 'depth': {'d': 1}, 'at': AER[:2], 'size': AER[2:],
  'rects': [[R3(AER[0] + x * AER[2]), R3(AER[1] + y * AER[3]), R3(max(w * AER[2], 1.4)), R3(max(h * AER[3], 1.4))] for x, y, w, h in aer_r],
  'color': '#8FF3FF', 'blend': 'screen', 'glow': 4, 'ignite': {'time': [c(word('L12', 'searches')), c(word('L12', 'words'))], 'order': 'random', 'ramp': 0.15},
  'flicker': {'amount': 0.3, 'hz': [0.6, 1.6]}, 'level': [0.55, 1.0], '_why': '2.5: billions of searches answered: answer-light flickers in every lit spot of the city'}
# 2.6: whip right to the shelter entrance; the notice on the wall reads in English, then the Spanish writes in beneath
SH = [1100, -1500, 1000, 562.5]
BD = [SH[0] + 0.823 * SH[2], SH[1] + 0.242 * SH[3], 0.124 * SH[2], 0.344 * SH[3]]   # the notice board (measured on the plate)
T_SH = R3(L12e + 0.15)
CAM_SH0, CAM_SH1 = (SH[0] + 1000 - 500 / 2.15, BD[1] + BD[3] / 2, 2.15), (SH[0] + 1000 - 500 / 2.4, BD[1] + BD[3] / 2, 2.4)   # T1 from the landing (gate 4l: 1.7 drew 26.6 u)
TS = R3(34 / CAM_SH0[2])   # T1: 34 u at the landing zoom, larger as the push goes on
def board_lines(keyp, lines, y0, t0, color, cps=None):
    out = []
    for i, ln in enumerate(lines):
        k = f'{keyp}{i}'; C3[k] = ln
        n = {'id': k, 'type': 'text', 'copy': k, 'font': 'body', 'size': TS, 'color': color, 'align': 'left', 'tier': 'T1', 'space': 'world', 'z': 8,
             'at': [R3(BD[0] + 8), R3(y0 + i * TS * 1.15)], 'time': [c(t0), cu.duration]}
        if cps: n['reveal'] = {'mode': 'type', 'cps': cps, 'at': c(t0 + sum(len(x) for x in lines[:i]) / cps)}
        else: n['tracks'] = {'opacity': [[c(t0), 0], [c(t0 + 0.3), 1, 'enter']]}
        out.append(n)
    return out
# The Spanish types on "another", but must finish and hold >= 1 s before the whip to the power lines
# (r3 render: it was cut mid-word at 'la'). 34 cps; start no later than end - 1.0 - typing time.
ES_CPS = 34
ES_LEN = sum(len(x) for x in ['Entrada del', 'refugio:', 'use la puerta', 'lateral.'])
T_ES = R3(min(word('L13', 'another'), cu.end - 1.0 - ES_LEN / ES_CPS))
notice = board_lines('en', ['Shelter', 'entrance:', 'use the side', 'door.'], BD[1] + 12 + 1.6 * TS, T_SH + 0.4, '#1D2430') + \
         board_lines('es', ['Entrada del', 'refugio:', 'use la puerta', 'lateral.'], BD[1] + 12 + 1.6 * TS + 4 * TS * 1.15 + 9, T_ES, '#08183F', cps=ES_CPS)   # T6: navy ink, relative luminance 0.011 (gate 4l: #1F4E9A measured 2.38:1 on the sign)
for n in notice: assert text_width('body', n['size'], C3[n['copy']]) <= BD[2] - 14, f'notice line too wide: {C3[n["copy"]]}'
CAM_CW = (500, 260, 1.5); CAM_CP = (500, 230, 0.75); CAM_AER = (500, AER[1] + AER[3] / 2, 1.0)
cam_c = {'zoomSpace': 'log',
  'x': [[0, R3(CAM_CW[0] + 2 * W / CAM_CW[2])], [0.2, CAM_CW[0], 'out'], [max(0.21, c(L11s)), CAM_CW[0]], [c(T_UP), CAM_CP[0], 'signature'], [c(T_UP + 0.35), CAM_AER[0]],
        [c(T_SH), CAM_AER[0]], [c(T_SH + 0.35), R3(CAM_SH0[0]), 'signature'], [cu.duration, R3(CAM_SH1[0]), 'signature']],
  'y': [[0, CAM_CW[1]], [c(L11s), CAM_CW[1]], [c(T_UP), CAM_CP[1], 'signature'], [c(T_UP + 0.35), R3(CAM_AER[1]), 'signature'], [c(T_SH), R3(CAM_AER[1])],
        [c(T_SH + 0.35), R3(CAM_SH0[1]), 'signature']],
  'zoom': [[0, CAM_CW[2]], [c(L11s), CAM_CW[2]], [c(T_UP), CAM_CP[2], 'signature'], [c(T_UP + 0.35), 1.0, 'signature'], [c(T_SH), 1.12],
           [c(T_SH + 0.35), CAM_SH0[2], 'signature'], [cu.duration, CAM_SH1[2], 'signature']],
  '_why': '2.4 pull back across the block (1.5 -> 0.75); a vertical whip up to the city from above, a slow push; a whip right to the shelter and a push in on the notice'}
city_nodes = street + city_lights + [plate('aerial', 'U2-city-aerial-night', AER, 5, unit_dur=cu.duration), aer_lights,
              plate('shelter', 'U2-window-shelter', SH, 5, unit_dur=cu.duration)] + notice
write(U / 'assets/copy-city.json', C3)
write(U / 'city.json', unit_json(cu, 'Unit 2c · the street pulls back, the city answers, a notice in two languages (PLAN 2.4-2.6)', 'copy-city.json',
      ['U2-sky-night', 'U2-skyline-night', 'U2-facade-A', 'U2-facade-A-lit', 'U2-facade-B', 'U2-facade-B-lit', 'U2-facade-C', 'U2-facade-C-lit', 'U2-street-ground',
       'U2-power-lines', 'U2-city-aerial-night', 'U2-window-shelter'], cam_c, VOICE(cu, 'L11', 'L12', 'L13') + [music_clip(cu, -15)], city_nodes,
      {'L11': c(L11s), 'L12': c(L12s), 'L13': c(L13s)}))
print(f'city {cu.duration} s ({cu.start}-{cu.end})')

# ================= 2.7 (u2-energy) L14: the electron stream and the token stream =================
L14s, L14e = speech('L14')
eu = Unit('u2-energy', TL['L14']['at'], TL['L15']['at']); e = eu.t; C4 = {}
t_el, t_tok, t_int = word('L14', 'electron'), word('L14', 'token'), word('L14', 'intelligence')
PL = [-700, -10, 2400, 500]                     # the overhead lines plate: wires, pole, low buildings at its foot
WIRE_Y = lambda x: R3(PL[1] + 0.42 * PL[3] - max(0, x - 560) * 0.08)   # the lowest main wire (measured: 42% down, rising toward the pole)
LOADS = [('U2-load-bulb', 170), ('U2-load-motor', 390), ('U2-load-heater', 610), ('U2-load-radio', 830)]
LS = 175                                         # each load 175 u (its subject fills ~75% of the image, so >= 120 u on screen: I9 >= 112)
DROP = 46                                        # drop cable length above each load's image
# where each object starts down its image's centre line (measured from the alpha, threshold 120): the cable runs to it,
# so no load floats below a short cable (r3 render: motor, heater and radio hung in the air)
LOAD_TOP = {'U2-load-bulb': 0.0, 'U2-load-motor': 0.202, 'U2-load-heater': 0.455, 'U2-load-radio': 0.48}
t_pulse0, t_pulse1 = R3(t_el - 0.1), R3(t_el + 1.5)
px = lambda x: t_pulse0 + (x + 80) / (1080 + 80) * (t_pulse1 - t_pulse0)    # when the pulse passes x (linear run along the wire)
energy = [plate('sky', 'U2-sky-night', [-800, -700, 2600, 1462.5], 0, d=6, unit_dur=eu.duration, depth={'d': 6, 'hazeColor': NIGHT_AIR}),
          plate('lines', 'U2-power-lines', PL, 2, unit_dur=eu.duration)]
for i, (a, x) in enumerate(LOADS):
    y0 = WIRE_Y(x); ta = px(x)
    sway = [[0, 0]] + [[R3(k * 0.9), (1.6 if k % 2 else -1.6), 'smooth'] for k in range(1, int(eu.duration / 0.9) + 1)]
    grp = {'id': f'load-{i}', 'type': 'group', 'space': 'world', 'z': 5, 'depth': {'d': 0.95}, 'time': [0, eu.duration], 'origin': [x, y0],
           'tracks': {'rotation': sway}, '_why': 'hangs from the line on its drop cable and sways (ambient layer)', 'children': [
        {'id': f'drop-{i}', 'type': 'path', 'points': [[x, y0], [x, R3(y0 + DROP + LOAD_TOP[a] * LS + 4)]], 'draw': [[0, 1]], 'brush': {'width': 3, 'color': '#141414', 'roughness': 0, 'grain': 0, 'substrokes': 1, 'seed': 1}, 'strokeRole': 'secondary'},
        {'id': f'load-{i}-dim', 'type': 'image', 'asset': a, 'at': [R3(x - LS / 2), R3(y0 + DROP)], 'size': [LS, LS], 'grade': {'exposure': -1.2, 'saturation': 0.6}},   # r4 #56: idle loads darker, not black
        {'id': f'load-{i}-lit', 'type': 'image', 'asset': a, 'at': [R3(x - LS / 2), R3(y0 + DROP)], 'size': [LS, LS], 'tracks': {'opacity': [[e(ta), 0], [e(ta + 0.25), 1, 'enter']]}},
        {'id': f'load-{i}-glow', 'type': 'shape', 'shape': 'ellipse', 'center': [x, R3(y0 + DROP + LS * 0.5)], 'radius': [LS * 0.75, LS * 0.75], 'blend': 'add',
         'fill': {'radial': {'stops': [[0, '#FFD9A055' if i != 0 else '#FFE2A088'], [1, '#FFD9A000']]}}, 'tracks': {'opacity': [[e(ta), 0], [e(ta + 0.3), 1, 'enter']]}}]}
    energy.append(grp)
    energy.append({'id': f'spark-{i}', 'type': 'shape', 'shape': 'ellipse', 'space': 'world', 'z': 6, 'depth': {'d': 0.95}, 'time': [e(ta), e(ta + 0.25)], 'blend': 'add',
                   'center': [x, y0], 'radius': [9, 9], 'fill': {'radial': {'stops': [[0, '#E8F4FFFF'], [1, '#9CD0FF00']]}},
                   'tracks': {'y': [[e(ta), 0], [e(ta + 0.22), R3(DROP + LOAD_TOP[a] * LS), 'in']], 'opacity': [[e(ta), 1], [e(ta + 0.25), 0]]}})
# the current: a blue-white pulse runs the line left to right with a short glowing tail
pulse_x = [[e(t_pulse0), -80], [e(t_pulse1), 1080, 'linear']]
pulse_y = [[e(t_pulse0), WIRE_Y(-80)]] + [[e(px(x)), WIRE_Y(x), 'linear'] for x in (560, 1080)]
for k, (r, a) in enumerate([(7, 'FF'), (5, 'AA'), (3.5, '66')]):   # r4 #45: a small fast spark on the wire (16 u read as a UFO)
    energy.append({'id': f'pulse-{k}', 'type': 'shape', 'shape': 'ellipse', 'space': 'world', 'z': 6, 'time': [e(t_pulse0), e(t_pulse1 + 0.1)], 'blend': 'add',
                   'center': [0, 0], 'radius': [r * 2.6, r], 'fill': {'radial': {'stops': [[0, f'#E8F4FF{a}'], [0.4, f'#7FC4FF{a}'], [1, '#7FC4FF00']]}},
                   'tracks': {'x': [[t, v - 14 * k] for t, v, *z in pulse_x], 'y': pulse_y}, 'strokeRole': 'primary'})
energy.append(label('lab-e', 'le', 'electron stream → energy', [500, 40], e(t_el - 0.1), e(t_tok - 0.55), C4))   # T5: gone before the tilt carries it out of frame (gate 4l)
# the token stream: tilt down past the low roofs to the data cable running along a cornice; tokens flow along it and the
# building's windows light, each doing language work (the 2.1 building, seen again)
DC = [-500, 600, 2000, 277.8]; FA2 = [80, 760, 840, 472.5]
CABLE_Y = R3(DC[1] + 0.33 * DC[3])
energy += [plate('cable', 'U2-data-cable', DC, 7, unit_dur=eu.duration),
           plate('facade-A2', 'U2-facade-A', FA2, 4, unit_dur=eu.duration),
           {'id': 'windows-A2', 'type': 'lights', 'space': 'world', 'time': [0, eu.duration], 'z': 4.5, 'depth': {'d': 1}, 'at': FA2[:2], 'size': FA2[2:], 'rects': grid_rects(FA2, 'U2-facade-A.windows.json'),
            'litAsset': 'U2-facade-A-lit', 'ignite': {'time': [e(t_tok + 0.5), e(t_int + 0.2)], 'order': 'wave', 'from': [500, 760], 'ramp': 0.3}, 'flicker': {'amount': 0.05, 'hz': [0.15, 0.5]},
            'level': [0.85, 1.0], 'content': {'kind': 'wave-to-lines', 'time': [e(t_tok + 0.7), e(L14e)], 'dur': 1.2, 'share': 0.7, 'color': 'white', 'alpha': 0.85, 'width': GLYPH_W},
            'strokeRole': 'secondary', '_rule': 'L3 (gate 4l: 1.6 u drew 1.62 u)'}]
for k in range(28):
    t0 = t_tok + 0.15 + k * 0.07; x0 = -60 if k % 2 else 1060
    energy.append({'id': f'token-{k}', 'type': 'shape', 'shape': 'ellipse', 'space': 'world', 'z': 8, 'time': [e(t0), e(t0 + 1.4)], 'blend': 'add', 'center': [0, 0],
                   'radius': [5, 5], 'fill': {'radial': {'stops': [[0, '#FFE3A8FF'], [0.45, '#FFB547CC'], [1, '#FFB54700']]}},
                   'tracks': {'x': [[e(t0), x0], [e(t0 + 1.2), 500 + (k - 14) * 22, 'out']], 'y': [[e(t0), CABLE_Y + (k % 5 - 2) * 3], [e(t0 + 1.2), CABLE_Y + 150 + (k % 4) * 40, 'in']],
                                 'opacity': [[e(t0), 0], [e(t0 + 0.1), 1], [e(t0 + 1.2), 1], [e(t0 + 1.4), 0]]}})
energy.append(label('lab-t', 'lt', 'token stream → intelligence', [500, 600], e(t_tok + 0.25), eu.duration, C4))   # T5 inside title-safe, above the overhead wire (I3; at 640 the plate's wire ran through it); skill §5 shown after the tilt lands (gate 4l: y 588 drew at the frame top, doubled by blur)
CAM_E = (500, 220, 1.0); CAM_T = (500, 820, 1.0)   # lands 20 u higher than r3's 840 so the label clears the wire inside title-safe (gate 4l)
cam_e = {'x': [[0, 500]], 'y': [[0, CAM_E[1]], [e(t_tok - 0.55), CAM_E[1]], [e(t_tok + 0.25), CAM_T[1], 'signature']],
         'zoom': [[0, 1.0], [e(t_tok - 0.55), 1.06, 'signature'], [e(t_tok + 0.25), 1.0, 'signature'], [eu.duration, 1.04, 'signature']],
         '_why': 'hold on the line while the current runs (1.00 -> 1.06, the labels never crop, P14); a tilt down to the token cable at "token"'}
write(U / 'assets/copy-energy.json', C4)
write(U / 'energy.json', unit_json(eu, 'Unit 2d · the electron stream and the token stream (PLAN 2.7)', 'copy-energy.json',
      ['U2-sky-night', 'U2-power-lines', 'U2-load-bulb', 'U2-load-motor', 'U2-load-heater', 'U2-load-radio', 'U2-data-cable', 'U2-facade-A', 'U2-facade-A-lit'],
      cam_e, VOICE(eu, 'L14') + [music_clip(eu, -15)], energy, {'L14': e(L14s), 'electron': e(t_el), 'token': e(t_tok)}))
print(f'energy {eu.duration} s ({eu.start}-{eu.end})')

# ================= 2.8-2.9 (u2-earth) L15: from the street to the whole Earth; L16 "Think about it." holds still =================
L15s, L15e = speech('L15'); L16s, L16e = speech('L16')
ou = Unit('u2-earth', TL['L15']['at'], TL['L17']['at']); o = ou.t; C5 = {}
EASES = json.loads((CUT / 'video.json').read_text())['easings']
def bez(x1, y1, x2, y2):
    def f(x):
        t = x
        for _ in range(30):
            cx = 3 * x1 * t * (1 - t) ** 2 + 3 * x2 * t * t * (1 - t) + t ** 3; dx = 3 * x1 * (1 - t) ** 2 + 6 * (x2 - x1) * t * (1 - t) + 3 * (1 - x2) * t * t
            t = min(1, max(0, t - (cx - x) / (dx or 1e-6)))
        return 3 * y1 * t * (1 - t) ** 2 + 3 * y2 * t * t * (1 - t) + t ** 3
    return f
def zoompan(v0, v1, rho, p):   # van Wijk & Nuij, the compiler's camera paths (same formula)
    (x0, y0, w0), (x1, y1, w1) = v0, v1; dx, dy = x1 - x0, y1 - y0; d2 = dx * dx + dy * dy; d1 = math.sqrt(d2); r2 = rho * rho
    if d1 < 1e-6: return x0, y0, w0 * (w1 / w0) ** p
    b0 = (w1 * w1 - w0 * w0 + r2 * r2 * d2) / (2 * w0 * r2 * d1); b1 = (w1 * w1 - w0 * w0 - r2 * r2 * d2) / (2 * w1 * r2 * d1)
    r0 = math.log(math.sqrt(b0 * b0 + 1) - b0); r1 = math.log(math.sqrt(b1 * b1 + 1) - b1); S = (r1 - r0) / rho; s_ = p * S
    cr = math.cosh(r0); uu = w0 / r2 * (cr * math.tanh(rho * s_ + r0) - math.sinh(r0))
    return x0 + dx * uu / d1, y0 + dy * uu / d1, w0 * cr / math.cosh(rho * s_ + r0)
def zoom_times(cam0, cam1, t0, t1, ease, thresholds):
    """Film times at which the path's zoom crosses each threshold (zoom falling from cam0 to cam1)."""
    f = bez(*EASES[ease]); out = []
    for z in thresholds:
        lo, hi = 0.0, 1.0
        for _ in range(50):
            m = (lo + hi) / 2; zz = W / zoompan((cam0[0], cam0[1], W / cam0[2]), (cam1[0], cam1[1], W / cam1[2]), 1.42, f(m))[2]
            if (zz > z) == (cam0[2] > cam1[2]): lo = m
            else: hi = m
        out.append(R3(t0 + (t1 - t0) * (lo + hi) / 2))
    return out
# nested plates, all in one world: Earth (a 4096 px square, globe ~93.5% of it), the region inside it, the city inside that
GE = 1000.0; EARTH = [0, 0, GE, GE]; GC = (0.496 * GE, 0.4945 * GE); GD = 0.935 * GE
cities = json.loads((U / 'assets/U2-earth.cities.json').read_text())
anchor = min(cities, key=lambda p: (p[0] - 0.62) ** 2 + (p[1] - 0.30) ** 2)        # a lit region in the northern hemisphere, toward the viewer
RG = [R3(anchor[0] * GE - 40), R3(anchor[1] * GE - 22.5), 80, 45]                    # the region plate: 80 u of Earth
AE = [R3(RG[0] + 40 - 4), R3(RG[1] + 22.5 - 2.25), 8, 4.5]                           # the city plate inside it
CAM_O0 = (AE[0] + 4, AE[1] + 2.25, W / AE[2] * 1.02)                                 # the city fills the frame (continues 2.4's aerial view)
CAM_O1 = (GC[0], GC[1], 0.7 * H / GD)                                                # Earth fills 70% of the frame height at "scale"
t_o0, t_scale = R3(L15s - 0.2), word('L15', 'scale')
tz = zoom_times(CAM_O0, CAM_O1, t_o0, t_scale, 'signature', [W / AE[2] * 0.7, W / AE[2] * 0.35, W / RG[2] * 0.7, W / RG[2] * 0.35])
tz_s = zoom_times(CAM_O0, CAM_O1, t_o0, t_scale, 'signature', [W / GD * 1.3, W / GD * 0.9])
STARS = lambda id_, unit_dur, op: {'id': id_, 'type': 'image', 'asset': 'U2-starfield', 'space': 'frame', 'at': [0, 0], 'size': [W, H], 'z': 0, 'time': [0, unit_dur],
    'tracks': {'opacity': op}, '_why': 'r4 #52: space behind the Earth (tools/starfield.py); frame space, so it holds still while the Earth shrinks, as distant stars would'}
earth = [STARS('stars', ou.duration, [[0, 0], [o(tz_s[0]), 0], [o(tz_s[1]), 1, 'smooth']]),
         plate('earth', 'U2-earth-night', EARTH, 1, unit_dur=ou.duration),
         plate('region', 'U2-region-night', RG, 2, unit_dur=ou.duration, tracks={'opacity': [[o(tz[2]), 1], [o(tz[3]), 0, 'smooth']]}, edgeFade={'left': 0.15, 'right': 0.15, 'top': 0.15, 'bottom': 0.15}),
         plate('city', 'U2-city-aerial-night', AE, 3, unit_dur=ou.duration, tracks={'opacity': [[o(tz[0]), 1], [o(tz[1]), 0, 'smooth']]}, edgeFade={'left': 0.12, 'right': 0.12, 'top': 0.12, 'bottom': 0.12})]
# token arcs between lit cities: 30 short hops, drawn in a wave as the Earth comes into view, then holding still ("Think about it")
rng = random.Random(15); vis = [p for p in cities if (p[0] * GE - GC[0]) ** 2 + (p[1] * GE - GC[1]) ** 2 < (0.43 * GE) ** 2]
t_arc0, t_arc1 = R3(word('L15', 'processing') - 0.2), R3(t_scale + 0.6)
NARC = 30
mids = []
for k in range(NARC):
    for tries in range(4000):   # short and medium hops between lit cities (long chords across the disc read as a ball of yarn)
        a, b = rng.sample(vis, 2)
        if not 0.06 < math.hypot(a[0] - b[0], a[1] - b[1]) < 0.22: continue
        m_ = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        # r4 #54: 48 random hops knotted over Europe and North America. Each hop's midpoint keeps 0.07 of the disc from the others'
        # (relaxed only if no hop fits), so the arcs spread over the lit land instead of tangling.
        if all(math.hypot(m_[0] - p_[0], m_[1] - p_[1]) > (0.07 if tries < 3000 else 0.035) for p_ in mids): break
    mids.append(m_)
    ax, ay, bx, by = a[0] * GE, a[1] * GE, b[0] * GE, b[1] * GE
    mx, my = (ax + bx) / 2, (ay + by) / 2; nx, ny = mx - GC[0], my - GC[1]; nl = math.hypot(nx, ny) or 1; L_ = math.hypot(bx - ax, by - ay)
    cx_, cy_ = mx + nx / nl * L_ * 0.22, my + ny / nl * L_ * 0.22
    pts = [[R3((1 - u) ** 2 * ax + 2 * u * (1 - u) * cx_ + u * u * bx), R3((1 - u) ** 2 * ay + 2 * u * (1 - u) * cy_ + u * u * by)] for u in [i / 24 for i in range(25)]]
    t0 = t_arc0 + (t_arc1 - t_arc0 - 0.8) * k / (NARC - 1)
    earth.append({'id': f'arc-{k}', 'type': 'path', 'space': 'world', 'z': 5, 'time': [o(t0), ou.duration], 'points': pts, 'curve': 'smooth',
                  'draw': [[o(t0), 0], [o(t0 + 0.8), 1, 'out']], 'brush': {'width': R3(3 / CAM_O1[2]), 'color': 'heroAmber', 'roughness': 0, 'grain': 0, 'substrokes': 1, 'seed': k},
                  'style': {'filter': 'drop-shadow(0px 0px 6px rgba(255,181,71,0.9))'}, 'strokeRole': 'secondary'})
cam_o = {'zoomSpace': 'log', 'x': [[0, CAM_O0[0]], [o(t_o0), CAM_O0[0]], [o(t_scale), CAM_O1[0]]], 'y': [[0, CAM_O0[1]], [o(t_o0), CAM_O0[1]], [o(t_scale), CAM_O1[1]]],
         'zoom': [[0, R3(CAM_O0[2])], [o(t_o0), R3(CAM_O0[2])], [o(t_scale), R3(CAM_O1[2])]], 'paths': [{'time': [o(t_o0), o(t_scale)], 'ease': 'signature'}],
         '_why': 'one log-space zoom out from the city to the whole Earth (van Wijk path), then stillness through "Think about it" (2.9: everything holds)'}
write(U / 'assets/copy-earth.json', C5)
write(U / 'earth.json', unit_json(ou, 'Unit 2e · the whole Earth; Think about it (PLAN 2.8-2.9)', 'copy-earth.json', ['U2-starfield', 'U2-earth-night', 'U2-region-night', 'U2-city-aerial-night'],
      cam_o, VOICE(ou, 'L15', 'L16') + [music_clip(ou, -15)], earth, {'L15': o(L15s), 'L16': o(L16s)}))
print(f'earth {ou.duration} s ({ou.start}-{ou.end}); zoom {CAM_O0[2]:.0f} -> {CAM_O1[2]:.2f}')

# ================= 2.10-2.11 (u2-power) L17: physical power, cognitive power; the library window =================
L17s, L17e = speech('L17')
U3_START = R3(speech('L18')[0] - 0.75)
pu = Unit('u2-power', TL['L17']['at'], U3_START); q = pu.t; C6 = {}
t_phys, t_era, t_cog = word('L17', 'physical'), word('L17', 'era'), word('L17', 'cognitive')
t_lib = R3(L17e + 0.15)   # the whip to the library window
T_LOB = R3(t_era + 1.3)   # across the river and into the lit lobby, landing before "cognitive"
IND = [0, 0, 1000, 562.5]; TOW = [1000, 0, 1000, 562.5]; LIB = [2100, 0, 1000, 562.5]
# the descent: the industrial waterfront is a spot on the Earth we left; the globe is placed so that spot is IND, and the
# camera falls from the whole Earth (as 2.9 ended) onto it
SPOT = min(cities, key=lambda p: (p[0] - 0.53) ** 2 + (p[1] - 0.29) ** 2)
K = 160.0                                                                     # Earth is K x the plate's width
side = K * 1000                                      # world size of the Earth plate's side
EARTH2 = [R3(500 - SPOT[0] * side), R3(281.25 - SPOT[1] * side), side, side]
GD2 = 0.935 * side; GC2 = (EARTH2[0] + 0.496 * side, EARTH2[1] + 0.4945 * side)
CAM_P0 = (GC2[0], GC2[1], 0.7 * H / GD2); CAM_P1 = (500, 281.25, 1.0)
t_fall0, t_fall1 = pu.start, R3(pu.start + min(1.2, q(t_phys) - 0.4))   # film times
# r4 #55/#87: the fall went straight from the whole Earth to the quay, so the Earth plate was blown up ~100x past its
# resolution (1-2 s of orange mush) and the quay came in as a floating rectangle. It now falls through the same nested
# plates the zoom out used (2.8): a region plate, 8% of the Earth, then the city aerial at 0.8% (1280 u, just larger
# than the quay plate), then the quay. Each comes in between 35% and 70% of filling the frame, feathered 15%.
RG2 = [R3(500 - 0.04 * side), R3(281.25 - 0.0225 * side), R3(0.08 * side), R3(0.045 * side)]
AE2 = [R3(500 - 0.004 * side), R3(281.25 - 0.00225 * side), R3(0.008 * side), R3(0.0045 * side)]
tf = zoom_times(CAM_P0, CAM_P1, t_fall0, t_fall1, 'signature', [W / RG2[2] * 0.35, W / RG2[2] * 0.7, W / AE2[2] * 0.35, W / AE2[2] * 0.7, 0.75, 0.97])
FEATHER = {'left': 0.15, 'right': 0.15, 'top': 0.15, 'bottom': 0.15}
tp_s = zoom_times(CAM_P0, CAM_P1, t_fall0, t_fall1, 'signature', [W / GD2 * 0.9, W / GD2 * 1.3])
power = [STARS('stars', pu.duration, [[0, 1], [q(tp_s[0]), 1], [q(tp_s[1]), 0, 'smooth']]),
         plate('earth', 'U2-earth-night', EARTH2, 1, unit_dur=pu.duration, tracks={'opacity': [[q(tf[1]), 1], [R3(q(tf[1]) + 0.05), 0]]}),
         plate('region', 'U2-region-night', RG2, 2, unit_dur=pu.duration, tracks={'opacity': [[0, 0], [q(tf[0]), 0], [q(tf[1]), 1, 'smooth'], [q(tf[5]), 1], [R3(q(tf[5]) + 0.05), 0]]}, edgeFade=FEATHER),   # held under the city plate's feathered edges until the quay is full (r4 #55)
         plate('city2', 'U2-city-aerial-night', AE2, 3, unit_dur=pu.duration, tracks={'opacity': [[0, 0], [q(tf[2]), 0], [q(tf[3]), 1, 'smooth'], [q(tf[5]), 1], [R3(q(tf[5]) + 0.05), 0]]}, edgeFade=FEATHER),
         plate('industrial', 'U2-industrial', IND, 4, unit_dur=pu.duration, tracks={'opacity': [[0, 0], [q(tf[4]), 0], [q(tf[5]), 1, 'smooth']]}, edgeFade=FEATHER),
         # r4 #86: the 6% edge fade softens the plate as it comes out of the Earth, but once the camera lands at zoom 1 it left a
         # dark border round the frame. An unfaded copy takes over as the fall lands (same picture, so only the edges change).
         plate('industrial-solid', 'U2-industrial', IND, 4, unit_dur=pu.duration, tracks={'opacity': [[0, 0], [q(t_fall1), 0], [R3(q(t_fall1) + 0.3), 1, 'smooth']]}),
         # r4 #87: the towers plate sat beside the quay plate as a second rectangle during the fall; it appears after the landing
         plate('towers', 'U2-towers', TOW, 2, unit_dur=pu.duration, tracks={'opacity': [[0, 0], [q(t_fall1), 0], [R3(q(t_fall1) + 0.3), 1]]}),
         plate('library', 'U2-library-window', LIB, 2, unit_dur=pu.duration, tracks={'opacity': [[0, 0], [q(t_fall1), 0], [R3(q(t_fall1) + 0.3), 1]]})]   # r4 #87: it showed as a lit rectangle beside the spot during the fall
# four machines on the quay come to life in turn at "physical". Gate 4n (4): one scale and contact shadows. Every machine
# stands on the ground plane at its real size: k u per metre at the front row, and smaller with distance by the ground's
# perspective, (foot - HORIZON) / (FRONT - HORIZON), HORIZON measured on U2-industrial where the quay edge and the rails
# converge (about y 300 u). The locomotive stands on the rails further back, so it reads larger in life and smaller on
# screen, as it should. Each image is sized from its alpha box (threshold 120) so the subject, not the canvas, has the
# stated height, and its feet sit on the ground at `foot`. I9: every subject >= 112 u on its longer side.
HORIZON, FRONT, KM = 300.0, 480.0, 54.0          # KM: u per metre at the front row (the 2.1 m loom stands 112 u tall: I9 on height)
MACH = [  # asset, x centre, foot y (u), real height (m), alpha box [x0, y0, x1, y1] as fractions of the canvas, motion
  ('U2-steam-engine', 505, 482, 3.0, (0.078, 0.199, 0.915, 0.815), 'rock'),   # x: left foot on the paving, clear of the quay edge (x 359 u at y 482)
  ('U2-loom', 705, 478, 2.1, (0.07, 0.168, 0.948, 0.826), 'rock'),
  ('U2-locomotive', 300, 372, 4.4, (0.042, 0.255, 0.94, 0.74), 'roll'),
  ('U2-printing-press', 865, 486, 2.2, (0.053, 0.154, 0.938, 0.857), 'rock')]
for i, (a, x, foot, hm, bb, mode) in enumerate(MACH):
    persp = (foot - HORIZON) / (FRONT - HORIZON)
    hu = hm * KM * persp                          # subject height on screen
    MS = R3(hu / (bb[3] - bb[1]))                 # canvas size that gives it
    ax, ay = R3(x - MS * (bb[0] + bb[2]) / 2), R3(foot - MS * bb[3])
    wu = MS * (bb[2] - bb[0])
    assert max(hu, wu) >= 112 and (hu >= 112 or persp < 0.8), f'{a}: subject {hu:.0f} x {wu:.0f} u under I9'
    ta = t_phys + 0.1 + i * 0.35; osc = [[q(ta), 0]] + [[R3(q(ta) + k * 0.18), (0.6 if k % 2 else -0.6), 'smooth'] for k in range(1, 40) if q(ta) + k * 0.18 < pu.duration]
    tr = {'rotation': osc} if mode == 'rock' else {'x': [[q(ta), 0], [pu.duration, R3(25 * persp), 'linear']]}
    power.append({'id': f'machine-{i}', 'type': 'group', 'space': 'world', 'z': 4 if foot > 400 else 3.5, 'time': [0, R3(q(t_era) + 1.4)], 'origin': [x, foot], 'tracks': tr,
      '_rule': f'I9 subject {max(hu, wu):.0f} u; one scale ({hm} m at {KM} u/m x perspective {persp:.2f}); gate 4n (4)', 'children': [
        {'id': f'm{i}-shadow', 'type': 'shape', 'shape': 'ellipse', 'center': [x, R3(foot - 2)], 'radius': [R3(wu * 0.55), R3(max(4, wu * 0.07))], 'blend': 'multiply',
         'fill': {'radial': {'stops': [[0, '#000000B0'], [0.6, '#00000060'], [1, '#00000000']]}}, '_why': 'contact shadow on the paving (I8 cast and contact shadows; gate 4n (4))',
         'tracks': {'opacity': [[0, 0], [q(tf[5]), 0], [q(tf[5] + 0.3), 1]]}},
        {'id': f'm{i}-dim', 'type': 'image', 'asset': a, 'at': [ax, ay], 'size': [MS, MS], 'grade': {'exposure': -1.3, 'saturation': 0.45},   # r4 #56: at -2.2 stops the idle machines read as black holes in the quay
         'tracks': {'opacity': [[0, 0], [q(tf[5]), 0], [q(tf[5] + 0.3), 1]]}},
        {'id': f'm{i}-lit', 'type': 'image', 'asset': a, 'at': [ax, ay], 'size': [MS, MS], 'tracks': {'opacity': [[q(ta), 0], [q(ta + 0.3), 1, 'enter']]}},
        {'id': f'm{i}-glow', 'type': 'shape', 'shape': 'ellipse', 'center': [x, R3(foot - hu * 0.45)], 'radius': [R3(wu * 0.6), R3(hu * 0.6)], 'blend': 'add',
         'fill': {'radial': {'stops': [[0, '#FFB86A44'], [1, '#FFB86A00']]}}, 'tracks': {'opacity': [[q(ta), 0], [q(ta + 0.3), 1, 'enter']]}}]})
    print(f'  {a}: subject {hu:.0f} x {wu:.0f} u, canvas {MS} u, perspective {persp:.2f}')
power.append(label('lab-p', 'lp', 'physical power', [500, 62], q(t_phys - 0.1), q(t_era), C6))   # gone before the pan: its zoom-and-pan path pulls out to 0.91 mid-move (32.9 u, T1); on screen about 2.5 s (T8)
# across the river: the towers; inside the lit lobby four people do four kinds of thinking work (150 u each, I9)
LOB = [TOW[0] + 0.62 * TOW[2], TOW[1] + 0.447 * TOW[3], 0.30 * TOW[2], 0.087 * TOW[3]]   # the lit lobby rooms (measured on a render: world y 251-300)
COG = ['U2-cog-doctor', 'U2-cog-scientist', 'U2-cog-translator', 'U2-cog-engineer']; CS = 50   # x zoom 4.2 = 210 u; each person ~75% of it, >= 150 u (I9)
# Gate 4n (4), the cognitive side: each person stands in their own lit opening of the lobby, feet on its floor line,
# clipped by that opening (`through`), never across the mullions. The openings were measured on a full-size frame at
# 91.2 s (camera on CAM_LOB, zoom 4.25: world = centre + (px / 1.92 - frame centre) / zoom), in world units.
OPEN = [(1669.5, 253.8, 1707.5, 297.4), (1713.0, 250.2, 1754.7, 294.9), (1763.9, 246.5, 1809.5, 291.6), (1817.2, 245.3, 1853.3, 290.0)]
COG_BB = {'U2-cog-doctor': (0.297, 0.115, 0.709, 0.88), 'U2-cog-scientist': (0.181, 0.187, 0.832, 0.833),
          'U2-cog-translator': (0.016, 0.175, 0.986, 0.833), 'U2-cog-engineer': (0.169, 0.173, 0.861, 0.83)}   # alpha boxes (threshold 120)
for i, a in enumerate(COG):
    ox0, oy0, ox1, oy1 = OPEN[i]; bb = COG_BB[a]; ta = T_LOB - 0.1 + i * 0.3
    CSi = R3(min(35 / (bb[3] - bb[1]), 0.92 * (ox1 - ox0) / (bb[2] - bb[0])))   # subject 35 u world tall (149 u at zoom 4.25), or as wide as the opening allows
    x = (ox0 + ox1) / 2; foot = oy1 - 1.0
    assert (bb[3] - bb[1]) * CSi * 4.2 >= 112, f'{a} under I9'
    power.append(plate(f'cog-{i}', a, [R3(x - CSi * (bb[0] + bb[2]) / 2), R3(foot - CSi * bb[3]), CSi, CSi], 3, unit_dur=pu.duration,
                       through={'rect': [R3(ox0 + 0.5), R3(oy0 + 0.5), R3(ox1 - ox0 - 1), R3(oy1 - oy0 - 1)], 'd': 1},
                       tracks={'opacity': [[q(ta), 0], [q(ta + 0.35), 1, 'enter']]}, _rule=f'I9 {(bb[3] - bb[1]) * CSi * 4.2:.0f} u at zoom 4.2; inside its own opening (gate 4n (4))'))
    for m in range(5):
        tm = ta - 0.5 + m * 0.08
        power.append({'id': f'cog-{i}-mote-{m}', 'type': 'shape', 'shape': 'ellipse', 'space': 'world', 'z': 5, 'time': [q(tm), q(tm + 0.6)], 'blend': 'add', 'center': [R3(x + (m - 2) * 4), R3(oy0 - 8)],   # starts on the lintel, below "cognitive power" (I3, T6)
                      'radius': [2.2, 2.2], 'fill': {'radial': {'stops': [[0, '#FFE3A8FF'], [1, '#FFB54700']]}},
                      'tracks': {'y': [[q(tm), 0], [q(tm + 0.55), 30, 'in']], 'opacity': [[q(tm), 0], [q(tm + 0.1), 1], [q(tm + 0.6), 0]]}})
power.append(label('lab-c', 'lc', 'cognitive power', [500, 141],   # r4 #61: on the dark floor band above the lobby, not over the lit windows
                    q(T_LOB - 0.1), q(t_lib + 0.15), C6, space='frame'))
power[-1]['_why'] = 'frame space while the camera is pushed in on the lobby (T1 36 u effective)'
# 2.11: a whip right finds the library's tall lit window; push through its glass (Unit 3 opens inside)
WIN = (LIB[0] + 0.522 * LIB[2], LIB[1] + 0.43 * LIB[3]); ZW = 1000 / (0.175 * LIB[2]) * 1.1
CAM_TOW = (TOW[0] + 500, 281.25, 1.0); CAM_LOB = (LOB[0] + LOB[2] / 2, LOB[1] + LOB[3] / 2, 4.2)
cam_p = {'zoomSpace': 'log',
  'x': [[0, R3(CAM_P0[0])], [q(t_fall1), 500], [q(t_era), 500], [q(T_LOB), R3(CAM_LOB[0])], [q(t_lib), R3(CAM_LOB[0])], [q(t_lib + 0.4), R3(WIN[0]), 'signature']],
  'y': [[0, R3(CAM_P0[1])], [q(t_fall1), 281.25], [q(t_era), 281.25], [q(T_LOB), R3(CAM_LOB[1])], [q(t_lib), R3(CAM_LOB[1])], [q(t_lib + 0.4), R3(WIN[1]), 'signature']],
  'zoom': [[0, round(CAM_P0[2], 7)], [q(t_fall1), 1.0], [q(t_era), 1.05, 'signature'], [q(T_LOB), 4.2], [q(t_lib), 4.3, 'linear'], [q(t_lib + 0.4), 1.0, 'signature'], [pu.duration, R3(ZW), 'in']],
  'paths': [{'time': [0, q(t_fall1)], 'ease': 'signature'}, {'time': [q(t_era), q(T_LOB)], 'ease': 'signature', '_why': 'across the river and up into the lit lobby in one move'}],
  '_why': 'fall to the waterfront; a single-axis pan across the river at "era"; a push in on the lit lobby at "cognitive"; a whip to the library window and a push through its glass'}
write(U / 'assets/copy-power.json', C6)
write(U / 'power.json', unit_json(pu, 'Unit 2f · physical power, cognitive power; the library window (PLAN 2.10-2.11)', 'copy-power.json',
      ['U2-starfield', 'U2-earth-night', 'U2-region-night', 'U2-city-aerial-night', 'U2-industrial', 'U2-towers', 'U2-library-window'] + [m[0] for m in MACH] + COG,
      cam_p, VOICE(pu, 'L17') + [music_clip(pu, -15)], [n for n in power if n], {'L17': q(L17s), 'physical': q(t_phys), 'era': q(t_era), 'cognitive': q(t_cog)}))
print(f'power {pu.duration} s ({pu.start}-{pu.end}); Earth side {side:.0f} u, fall zoom {CAM_P0[2]:.5f}')
