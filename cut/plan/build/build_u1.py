#!/usr/bin/env python3
"""Unit 1 (Scale), r3: PLAN.md beats 1.0-1.14. Writes units/01-scale/radio.json and sky.json.

The unit is split at the window. radio.json: the dark room at dusk, the radio on the sill, the four
agent channels and the push-through (beats 1.0-1.6). sky.json: the dusk sky over the city (beats
1.7-1.14). The outside plates in radio.json are placed by back-projecting sky.json's opening
composition through the room camera at the handoff, so the last room frame and the first sky frame
show the same sky.

Flock (E2) beats are marked TODO(E2): until the bird agents exist, words fade instead of becoming
birds, and the number isn't formed.
"""
import sys, json
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from lib import *

U = CUT / 'units/01-scale'
A1s, A1e = speech('A1'); A2s, A2e = speech('A2'); A3s, A3e = speech('A3'); A4s, A4e = speech('A4'); L01s, L01e = speech('L01')
SKY_EXPOSURE = 0.7
MUSIC_GAIN = -15   # measured: at -22 the real score sat 28.0-32.8 dB under L01-L07; +7 dB puts the closest line (L07) at 21 dB (A3 >= 20, A4 22)
HANDOFF = R3(L01s + 0.14)             # the window fills the frame just after the narrator's first word starts
radio_u = Unit('u1-radio', 0.0, HANDOFF)
sky_end = R3(speech('L08')[0] - 0.75)  # Unit 2 opens 0.75 s before L08 (PLAN 2.1)
sky_u = Unit('u1-sky', HANDOFF, sky_end)

IMG = lambda i: {'src': f'assets/img/{i}.png', 'kind': 'image'}
ASSETS = {i: IMG(i) for i in ['U1-room', 'U1-window-frame', 'U1-radio-front', 'U1-radio-front-dial-glow', 'U1-radio-front-needle',
                              'U1-sky-dusk', 'U1-skyline-far', 'U1-skyline-mid', 'U1-clouds', 'U1-starling-sheet']}

# ---------------- the outside composition (sky.json opens on this; frame units, camera at rest) ----------------
CLOUD_FADE = {'bottom': 0.3}
# Aerial perspective at dusk tends toward the airlight, the bright horizon sky, not toward dark navy (Koschmieder:
# L = L0 t + A (1 - t), A = horizon sky luminance). AIRLIGHT is sampled from U1-sky-dusk at 62% of its height.
AIRLIGHT = '#547275'
# The upper sky in the plate is too dark for a dark murmuration to read (measured 1.3:1 behind the number; T6 needs 3:1
# at T3 size), so the sky plate is exposed up as at the moment the starlings fly (blue hour, minutes after sunset).
SKY_GRADE = {'exposure': SKY_EXPOSURE, '_why': 'T6: dark birds >= 3:1 against the sky behind the number (measured by tools/contrast.py)'}
OUT = {  # id: (asset, at, size, depth d, why)
 'sky':  ('U1-sky-dusk', [-60, -40], [1120, 630], 8, 'farthest plate; the warm band sits low behind the skyline'),
 'clouds': ('U1-clouds', [-420, -30], [1400, 486.1], 6, 'thin clouds drift (ambient layer); the hook-shaped wisp starts out of frame left. Its dense lower band stops at the plate edge (y 456, above the roofs), so the lower 30% fades out (CLOUD_FADE): no hard line across the sky'),
 'skyline-far': ('U1-skyline-far', [-100, 352], [1200, 250], 4, 'far towers at the horizon, hazed by depth; spires stay below y 420 so labels sit in clean sky (I3)'),
 'skyline-mid': ('U1-skyline-mid', [-200, 392], [1500, 416.6], 2.5, 'r4 #28: 50 u right so the left water tower is whole in the sky shots; nearer roofs, water towers and spire along the bottom fifth; 1.25x the plate width so its lower floors still fill the window opening below the sill line during the pull-back and push (coverage checked by cover_check() below)'),
}

RADIO_AT, RADIO_SIZE = [430, 278], [300, 200]          # the radio's layers in their own (pre-scale) box: needle offsets are in these units
# r4 #1-#3 (Hadi 2026-11-30: "look at how it's positioned, slanted, not even placed properly"): the photo was shot from
# a low three-quarter angle, so its base sloped ~3.5 deg and the right foot hung 15 u below the left, in front of the
# sill. U1-radio-front*.png are the same photo rectified to a frontal view (tools/rectify.py, front face
# (40,205)(1810,252)(1810,1250)(40,1151) -> (40,230)(1810,230)(1810,1200)(40,1200) px): both feet now end on image row
# 1297 of 1365 (0.950). The set is scaled to RADIO_W wide, about half the window opening (447-834 u): a tabletop radio
# against a window, not one twice that size; its feet stand on the middle of the sill's lit top face (y 476-488, measured).
RADIO_W, SILL_Y, RADIO_CX = 200, 483, 615
RADIO_S = RADIO_W / RADIO_SIZE[0]
FEET_LOCAL = [RADIO_AT[0] + RADIO_SIZE[0] / 2, RADIO_AT[1] + 0.950 * RADIO_SIZE[1]]          # feet midpoint in the layers' box
RADIO_DX, RADIO_DY = RADIO_CX - FEET_LOCAL[0], SILL_Y - FEET_LOCAL[1]
def radio_world(fx, fy):
    """a point given as fractions of the radio image -> room world units"""
    lx, ly = RADIO_AT[0] + fx * RADIO_SIZE[0], RADIO_AT[1] + fy * RADIO_SIZE[1]
    return [round(FEET_LOCAL[0] + (lx - FEET_LOCAL[0]) * RADIO_S + RADIO_DX, 2), round(FEET_LOCAL[1] + (ly - FEET_LOCAL[1]) * RADIO_S + RADIO_DY, 2)]
RADIO_TOP = radio_world(0.5, 45 / 1365)[1]               # top of the cabinet (first opaque row 45)

# ---------------- the room camera (beats 1.0-1.6) ----------------
CAM_START = (640, 379, 2.32)           # r4 #6: window and radio framed together (no empty wall); radio ~55% of frame height (I2), words in the window's sky above it
CAM_PULL = (600, 320, 1.55)            # pull-back reveals window and city (1.4-1.5)
WIN = (642, 289)                        # window-opening centre in room world units
OPEN_TOP = 121.6                        # window opening's top edge (U1-room alpha, measured), room world units
HAND_ZOOM = 3.75                        # the handoff frame (150 u tall) sits between them with about 3 u (22 px) to spare at each end. At 3.6
                                        # (156.25 u for a 156.4 u gap) the frame top was 4.7 u above the opening: the window head's blurred
                                        # edge showed as a dark band on the last radio frame (fresh-agent gate 4d, 12.133 s). 3.9 breaks cover_check.
CAM_HAND = (WIN[0], 199.8, HAND_ZOOM)  # unchanged by r4: the sky unit's first frame is composed from it (outside plates back-project through it)
room_cam = {
 'x': [[0, CAM_START[0]], [radio_u.t(A3s - 0.5), CAM_START[0]], [radio_u.t(A4e), CAM_PULL[0], 'signature'], [radio_u.t(HANDOFF), CAM_HAND[0], 'in']],
 'y': [[0, CAM_START[1]], [radio_u.t(A3s - 0.5), CAM_START[1]], [radio_u.t(A4e), CAM_PULL[1], 'signature'], [radio_u.t(HANDOFF), CAM_HAND[1], 'in']],
 'zoom': [[0, CAM_START[2]], [radio_u.t(A3s - 0.5), CAM_START[2]], [radio_u.t(A4e), CAM_PULL[2], 'signature'], [radio_u.t(HANDOFF), CAM_HAND[2], 'in']],
 'focus': [[0, 1], [radio_u.t(A4e), 1], [radio_u.t(HANDOFF), 2.5, 'signature']],
 '_why': 'hold close on the radio for A1-A2; single-axis pull-back through A3-A4 as the voices recede (P2); then accelerate (ease in) through the window: the push continues into sky.json, which eases it out',
}

# coverage: through the whole room camera move, the nearest outside plate must reach below the window opening's
# lower edge wherever the radio doesn't hide it (no black under the city; slideshow smell "black gaps")
def cover_check():
    import numpy as np
    from PIL import Image
    A = np.asarray(Image.open(CUT / 'units/01-scale/assets/img/U1-room.png'))[:, :, 3]; ys, xs = np.nonzero(A < 20)
    o_bottom = ys.max() * 562.5 / A.shape[0]
    at, size, d = OUT['skyline-mid'][1:4]; wa, ws = depth_unproject(at, size, d, CAM_HAND)
    keys = [CAM_START, CAM_PULL, CAM_HAND]
    for a, b in zip(keys, keys[1:]):
        for f in np.linspace(0, 1, 41):
            cam = tuple(a[i] + (b[i] - a[i]) * f for i in range(3))
            ob = min((o_bottom - cam[1]) * cam[2] + H / 2, H)
            (mx, my), (mw, mh) = depth_project(wa, ws, d, cam)
            assert my + mh >= ob - 0.5, f'outside plate leaves {ob - my - mh:.1f} u of black under the city at camera {cam}'
cover_check()
_ht, _hb_ = CAM_HAND[1] - H / 2 / CAM_HAND[2], CAM_HAND[1] + H / 2 / CAM_HAND[2]
assert _ht >= OPEN_TOP + 3 and _hb_ <= RADIO_TOP - 3, f'handoff frame y {_ht:.1f}-{_hb_:.1f} must clear the opening top {OPEN_TOP} and the radio top {RADIO_TOP} by 3 u (blur margin; gate 4d)'

# outside plates in the room: back-project the sky composition through the handoff camera
outside_room = []
for k, (a, at, size, d, why) in OUT.items():
    wa, ws = depth_unproject(at, size, d, CAM_HAND)
    node = {'id': f'out-{k}', 'type': 'image', 'space': 'world', 'time': [0, radio_u.duration], 'asset': a, 'at': wa, 'size': ws,
            'depth': {'d': d, 'hazeColor': AIRLIGHT, '_why': why}, 'z': {'sky': 0, 'clouds': 1, 'skyline-far': 2, 'skyline-mid': 3}[k]}
    if k == 'sky': node['grade'] = SKY_GRADE
    if k == 'clouds': node['edgeFade'] = CLOUD_FADE
    if k == 'clouds': node['tracks'] = {'x': [[0, 0], [radio_u.duration, -3, 'linear']], 'opacity': [[0, 0.8]]}
    outside_room.append(node)

# ---------------- radio, dial, needle, shadow ----------------
NEEDLE0 = 0                                             # needle x offset (u) at the left of the dial
STATIONS = [16, 38, 58, 76]                              # needle offsets for A1..A4; full sweep ends at 92
CARRIERS = [6, 27, 48, 67, 84, 89]                       # other stations on the band: whistles between ours (and two on the final sweep)
FINAL_SWEEP = 0.75                                       # the last change: A4's end to the dial's end, then the set cuts out
def dial_track():
    """The dial position over time, in needle-offset units. The needle on screen and the tuner in the sound both read
    these keys (tools/synth_audio.py ports the compiler's easing), so what is seen and heard is one radio (P1)."""
    k = [[0, NEEDLE0], [radio_u.t(0.45), NEEDLE0], [radio_u.t(A1s - 0.12), STATIONS[0], 'signature']]  # tune in while the valves warm
    for i, (e, s_next) in enumerate([(A1e, A2s), (A2e, A3s), (A3e, A4s)]):
        k += [[radio_u.t(e - 0.15), STATIONS[i]], [radio_u.t(s_next - 0.10), STATIONS[i + 1], 'signature']]   # the last word sinks as the dial leaves
    k += [[radio_u.t(A4e - 0.10), STATIONS[-1]], [radio_u.t(A4e + FINAL_SWEEP), 92, 'signature']]
    return k
radio_set = {'id': 'room-set', 'type': 'group', 'space': 'world', 'time': [0, radio_u.duration], 'z': 5,
  'depth': {'d': 1, '_why': 'focus plane: wall, window and radio share it'}, 'children': [
   {'id': 'room', 'type': 'image', 'asset': 'U1-room', 'at': [0, 0], 'size': [1000, 562.5]},
   {'id': 'radio-set', 'type': 'group', 'origin': FEET_LOCAL, 'tracks': {'x': [[0, R3(RADIO_DX)]], 'y': [[0, R3(RADIO_DY)]], 'scale': [[0, R3(RADIO_S)]]},
    '_why': 'r4 #1-#4: the rectified radio, half the window wide, feet on the sill top face; the needle keeps its offsets in the layers\' own units', 'children': [
    {'id': 'radio-occlusion', 'type': 'shape', 'shape': 'ellipse', 'center': [FEET_LOCAL[0], R3(FEET_LOCAL[1] - 2)], 'radius': [140, 7],
     'fill': {'radial': {'stops': [[0, '#00000099'], [1, '#00000000']]}}, '_why': 'r4 #4: soft occlusion under the cabinet base (I8)'},
    {'id': 'radio-foot-l', 'type': 'shape', 'shape': 'ellipse', 'center': [R3(RADIO_AT[0] + 0.128 * RADIO_SIZE[0]), R3(FEET_LOCAL[1] + 1)], 'radius': [24, 4],
     'fill': {'radial': {'stops': [[0, '#000000E6'], [1, '#00000000']]}}, '_why': 'r4 #4: contact shadow under each foot'},
    {'id': 'radio-foot-r', 'type': 'shape', 'shape': 'ellipse', 'center': [R3(RADIO_AT[0] + 0.78 * RADIO_SIZE[0]), R3(FEET_LOCAL[1] + 1)], 'radius': [24, 4],
     'fill': {'radial': {'stops': [[0, '#000000E6'], [1, '#00000000']]}}},
    {'id': 'radio', 'type': 'image', 'asset': 'U1-radio-front', 'at': RADIO_AT, 'size': RADIO_SIZE, 'grade': {'exposure': -0.45, 'saturation': 0.9},
     '_why': 'r4 #5: the studio-lit photo graded down to the dusk room it stands in'},
    {'id': 'radio-rim', 'type': 'image', 'asset': 'U1-radio-front', 'at': RADIO_AT, 'size': RADIO_SIZE, 'blend': 'screen', 'grade': {'exposure': -1.2, 'saturation': 0.2},
     'edgeFade': {'bottom': 0.85}, 'tracks': {'opacity': [[0, 0.35]]},
     '_why': 'r4 #5: cool sky light from the window on the cabinet top (the light behind it)'},
    {'id': 'radio-glow', 'type': 'image', 'asset': 'U1-radio-front-dial-glow', 'at': RADIO_AT, 'size': RADIO_SIZE, 'blend': 'add',
     'tracks': {'opacity': [[0, 0], [0.30, 0], [0.42, 0.85], [0.46, 0.4], [0.52, 1], [radio_u.t(A4e + 0.6), 1], [radio_u.t(A4e + 1.0), 0.15, 'exit']]},
     '_why': 'the dial lamp warms up with a two-frame flicker (1.0) and dims at the final change (1.6)'},
    {'id': 'radio-needle', 'type': 'image', 'asset': 'U1-radio-front-needle', 'at': RADIO_AT, 'size': RADIO_SIZE, 'tracks': {'x': dial_track()}},
    {'id': 'radio-needle-glow', 'type': 'image', 'asset': 'U1-radio-front-needle', 'at': RADIO_AT, 'size': RADIO_SIZE, 'blend': 'add',
     'tracks': {'x': dial_track(), 'opacity': [[0, 0], [0.5, 0.8]]}, 'style': {'filter': 'drop-shadow(0px 0px 3px rgba(255,170,90,0.9))'},
     '_why': 'the thin needle gets a glow so it reads at phone size (ASSETS intake note, I9)'},
   ]},
  ]}

# ---------------- agent words (T1 36 u effective; I2/T1/T5) ----------------
COPY = {}
# T6: a dark halo under readable text on the bright sky (measured by audit --contrast, STANDARDS R5)
halo = lambda size: {'color': '#040A14', 'blur': max(10, round(0.3 * size)), 'passes': 8, 'alpha': 1, '_rule': 'T6, R5: the halo reaches the 0.25 em local background the audit measures'}
# Display text (the transcript) is separate from the spoken script: each display word takes the onset of the
# spoken word it starts on. "Forty-page" starts on spoken "Forty"; "read." is shown though the voice says "red".
DISPLAY = {'A1': [('Forty-page', 0), ('contract', 2), ('read.', 3)],
           'A2': [(w, i) for i, w in enumerate('Translating the shelter notice into Spanish.'.split())],
           'A3': [(w, i) for i, w in enumerate('Both bids compared.'.split())],
           'A4': [(w, i) for i, w in enumerate('I read what comes before.'.split())]}
def agent_words(cid, lines_at, size, lifetime_end):
    """One text node per display word, revealed at its measured onset; drifting toward the window; dissolving at the next change."""
    nodes, spoken = [], words(cid)
    wi = 0
    for li, (x0, y0, n_words) in enumerate(lines_at):
        x = x0
        for _ in range(n_words):
            w, si = DISPLAY[cid][wi]; tw = spoken[si][1]; key = f'{cid}.w{wi}'; COPY[key] = w; wid = text_width('display', size, w + ' ')
            t0 = radio_u.t(tw); end = max(lifetime_end, tw + 0.9)   # every word is readable for at least 0.5 s at full opacity
            nodes.append({'id': f'{cid}-w{wi}', 'type': 'text', 'copy': key, 'font': 'display', 'size': size, 'color': 'textWarm', 'align': 'left',
              'tier': 'T1', 'space': 'world', 'z': 8, 'at': [round(x, 2), y0], 'time': [t0, radio_u.t(end)],
              'style': {'filter': 'drop-shadow(0px 1px 3px rgba(0,0,0,0.75))'}, 'halo': halo(size),
              'tracks': {'y': [[t0, 6], [R3(t0 + 0.4), 0, 'enter']],   # r4 #8: no per-word drift; a line keeps one baseline
                         'opacity': [[t0, 0], [R3(t0 + 0.4), 1, 'enter'], [radio_u.t(end - 0.3), 1], [radio_u.t(end), 0, 'exit']]},
              '_todo': 'E2: dissolve into birds (text-pixel source) instead of fading'})
            x += wid; wi += 1
    return nodes
words_nodes = []
# r4 #7: every line sits in the window's sky (opening x 447-834), clear of the frame and above the radio (top y RADIO_TOP)
words_nodes += agent_words('A1', [(472, 300, 3)], 16, A1e + 0.25)
words_nodes += agent_words('A2', [(472, 288, 3), (472, 311, 3)], 16, A2e + 0.25)
words_nodes += agent_words('A3', [(472, 262, 3)], 22, A3e + 0.25)
words_nodes += agent_words('A4', [(472, 262, 5)], 22, A4e + 0.30)

# ---------------- words become birds (1.2-1.6, P16): one text-pixel source per word ----------------
SPRITE = {'asset': 'U1-starling-sheet', 'frames': 8, 'flapHz': [2.6, 3.4], 'glideFrame': 2, 'glide': {'share': 0.25, 'period': 2.4}}
FLIGHT = {'minSpeed': 55, 'maxSpeed': 190, 'turnRate': 4.0, '_why': 'starlings never hover: speed band and turn-rate limit (skill §6)'}
sources, k0 = [], 0
for wn in words_nodes:
    nchar = len(COPY[wn['copy']]); n = max(10, int(nchar * 4.5)); end = wn['time'][1]
    sources.append({'id': f"src-{wn['id']}", 'population': 'words', 'range': [k0, k0 + n], 'kind': 'textPixels', 'textNode': wn['id'], 'sample': 1.1,
                    'charDelay': 'none', 'birth': [R3(end - 0.42), R3(end - 0.12)], 'velocity': [30, 70]})
    k0 += n
    wn['tracks']['opacity'][-2] = [R3(end - 0.45), 1]; wn['tracks']['opacity'][-1] = [R3(end - 0.15), 0, 'exit']   # the word fades as its birds leave it (I3)
    wn.pop('_todo', None)
# I3 (gate run 1: birds over "bids compared." at 7.4-7.6 s and "before." at 10.4 s): birds from an earlier line milled
# across the next line while it was readable. Each word's box repels the flock from its entrance until its own release
# begins (end - 0.45 s); it starts 0.5 s before the word is written, so its space is clear when it appears (birds
# already there took 0.1-0.2 s to leave when the push started at the onset). So no bird crosses readable text and a word's own birds still lift out of it. The box is the
# drawn box (middle baseline: y +- size/2) grown by the word's drift (x +5, y -9 over its life) and a 4 u pad.
REPEL = {'strength': 900, 'margin': 16, 'rects': [], '_rule': 'I3; strength well above attract (170) and noise (20) inside the 16 u margin'}
for wn in words_nodes:
    sz = wn['size']; w_ = text_width('display', sz, COPY[wn['copy']]); x_, y_ = wn['at']
    REPEL['rects'].append({'rect': [R3(x_ - 4), R3(y_ - sz / 2 - 13), R3(w_ + 13), R3(sz + 17)], 'time': [R3(max(0, wn['time'][0] - 0.5)), R3(wn['time'][1] - 0.45)], 'text': wn['id']})
room_birds = {'id': 'room-birds', 'type': 'swarm', 'space': 'world', 'time': [0, radio_u.duration], 'z': 8,
  'through': {'rect': [446.9, OPEN_TOP, 387.5, R3(RADIO_TOP - OPEN_TOP + 8)], 'd': 1, '_why': 'r4 #10: birds are outside, seen only through the window opening (measured), never over the wall or in front of the radio'}, 'seed': 1207, 'step': 1 / 60,
  'populations': [{'id': 'words', 'count': k0, 'colors': ['black'], 'weights': [1], 'size': [6.5, 8.5], 'shape': 'sprite', 'sprite': {**SPRITE, 'tint': 'textWarm', 'tintAmount': 0.0},
                   '_why': 'r4 #9/#84: dark starlings, the same look as every flock against the dusk sky (the warm tint read as white scratches)',
                   'depthBands': [{'share': 1.0, 'size': 1.0, 'alpha': 0.95, 'parallax': 1.0}]}],
  'sources': sources, 'render': {'headingRate': 7, 'headingMinSpeed': 25},
  'phases': [{'id': 'to-window', 'time': [0, radio_u.duration], 'members': {'population': 'all'},
              'forces': {'flock': {'topo': 7, 'sep': [4, 0.5], 'ali': [0, 2.2], 'coh': [0, 1.4]}, 'noise': {'scale': 0.01, 'strength': 20, 'drift': 0.25},
                         'attract': {'lissajous': {'center': [700, 190], 'amp': [70, 40], 'period': 4.0, 'phase': 0}, 'strength': 170}, 'repel': REPEL, **FLIGHT,
                         '_why': 'the words lift off as birds and circle toward the open window, where the sky flock waits (1.2-1.6)'}}],
  '_why': 'P16: the spoken tokens visibly become the flock'}

# ---------------- hero ember leaves the dial at the final change (1.6) ----------------
HERO_W0 = radio_world(0.62, 0.42)   # the dial, in room units
hero_room = {'id': 'hero', 'type': 'shape', 'shape': 'dot', 'space': 'world', 'time': [radio_u.t(A4e + 0.3), radio_u.duration], 'z': 9,
  'depth': {'d': 1, 'blur': 0, '_why': 'the hero is the subject of 1.6: it stays sharp while the focus racks to the skyline it flies into, so it matches the sharp sky hero at the 12.15 s handoff (I13)'}, 'at': HERO_W0, **hero_dot(screen=True),
  'tracks': {'x': [[radio_u.t(A4e + 0.3), 0], [radio_u.duration, WIN[0] - HERO_W0[0] + 20, 'signature']],
             'y': [[radio_u.t(A4e + 0.3), 0], [radio_u.duration, WIN[1] - HERO_W0[1] - 60, 'signature']],
             'opacity': [[radio_u.t(A4e + 0.3), 0], [radio_u.t(A4e + 0.5), 1]]},
  '_why': 'the hero token leaves the radio with the last channel and heads out of the window (PLAN §1 character)'}

# ---------------- sound: one radio (P1, P2; explainer-audio-mix §4) ----------------
# r3 review (Hadi, 2026-11-28 21:38): the first build was a list of clips, voice / silence / tone / silence / voice, with
# the robots louder than the narrator and tonal "sweeps" that sounded like a horn. The radio is now one continuous
# source rendered by tools/synth_audio.py (kind tuner): stations rise out of the static as the dial reaches them and
# sink back as it leaves; heterodyne whistles glide between; the set's AGC holds the static down on a station.
# Levels (A2, P2, S6): RADIO_GAIN below, measured in the mix (the agents bus adds -3 dB); see plan/locked/u1-radio.json.
# Static between stations sits 8 dB under the
# radio's voices, 18 dB further down under AGC; whistles 14 dB under, and only while the dial moves. The final change sweeps to the end of the dial
# and the set cuts out (0.1 s) as the camera leaves through the window: 0.80 s of silence, then the narrator, clean.
STATION = lambda cid, f: {**{k: v for k, v in clip(radio_u, cid, 'agents').items() if k in ('asset', 'from', 'to', 'at')}, 'id': cid, 'freq': f}
CUT_OFF = R3(A4e + FINAL_SWEEP + 0.05)
# Hadi, 2026-11-29 11:37 ET: "The volume should slowly decrease so that it is barely audible with the last sentence
# of the robotic voice before it switches to my voice." One steady fade, linear in dB (a constant rate of fall, heard
# as one continuous recede), from A1's first word to A4's last: 22 dB, about 2.6 dB a second, so each station is
# clearly quieter than the one before and A4 ends 33 dB under the narrator (with the agents bus): barely audible.
RADIO_GAIN = [[0, -8], [radio_u.t(A1s), -8], [radio_u.t(A4e), -30, 'linear']]
RADIO_RENDER = R3(A4e + 1.44)   # the approved render's length (it ends in silence); fixed, so a longer pause before L01 doesn't re-roll the static
radio_synth = {'id': 'radio', 'kind': 'tuner', 'out': 'assets/audio/radio-tuner.wav', 'duration': RADIO_RENDER, 'seed': 1951,
  'reference': '../../assets/audio/narration/L01.wav', 'dial': dial_track(),
  'stations': [STATION(c, f) for c, f in zip(['A1', 'A2', 'A3', 'A4'], STATIONS)], 'carriers': CARRIERS,
  'tuning': {'clear': 1.0, 'fade': 5.0}, 'band': [300, 3400], 'muffled': [550, 1500], 'speaker': [180, 4500],
  'static': {'level_dB': -8, 'agc_dB': -18, 'crackle': 22, 'pops': 1.5, '_why': 'a faint hiss stays under a station (AGC -18 dB, 26 dB under its voice), so the radio never drops to dead silence between words'},
  'whistle': {'level_dB': -14, 'agc_dB': -30, 'hzPerUnit': 480, 'span': 4.5, '_why': 'whistles only while the dial moves: held down on a station, gone 6 units from a carrier'},
  'power': {'on': 0.10, 'warmup': 0.9, 'click_dB': -10, 'off': CUT_OFF, 'offFade': 0.10},
  'gain': RADIO_GAIN, '_rule': 'A2 (effects and the radio under the narrator), P1, P2'}
# LOCKED (Hadi, 2026-11-28 21:54 ET: "This is what a radio switching channel looks like ... seal this ... so that you
# don't change this again"). The tuner spec and its rendered file must match plan/locked/u1-radio.json; changing them
# needs Hadi's explicit request, after which the lock file is updated in the same commit.
LOCK = json.loads((CUT / 'plan/locked/u1-radio.json').read_text()) if (CUT / 'plan/locked/u1-radio.json').exists() else None
if LOCK:
    assert json.dumps(radio_synth, sort_keys=True) == json.dumps(LOCK['spec'], sort_keys=True), 'Unit 1 radio is locked (plan/locked/u1-radio.json): its spec changed'
    assert R3(speech('L01')[0] - A4e) == LOCK['l01_after_a4'], 'Unit 1 radio is locked: the pause before the narrator changed'
radio_audio = [{'id': 'radio', 'asset': 'assets/audio/radio-tuner.wav', 'at': 0, 'gain_dB': 0, 'bus': 'agents',
                'voiceWindows': [[c, radio_u.t(speech(c)[0]), radio_u.t(speech(c)[1])] for c in ['A1', 'A2', 'A3', 'A4']]}]
SFX = lambda i, at, g=0: {'id': f'{i}@{at}', 'asset': f'assets/audio/{i}.wav', 'at': R3(at), 'gain_dB': g, 'bus': 'fx'}
L01_LEVEL = wav_level('assets/audio/narration/L01.wav')[1]
CLEAR = 0.35
AU = 'units/01-scale/assets/audio/'
def fx_to(name, target_dB):  # an effect's loudest short-term level onto target_dB (measured from the file)
    return R3(target_dB - wav_level(AU + name + '.wav')[1])

radio_json = {'id': radio_u.id, 'title': 'Unit 1a · the radio room (PLAN 1.0-1.6)', 'duration': radio_u.duration, 'copy': 'assets/copy-radio.json',
  'assets': {**ASSETS, 'copy': {'src': 'assets/copy-radio.json', 'kind': 'copy'}},
  'cues': {'A1': radio_u.t(A1s), 'A2': radio_u.t(A2s), 'A3': radio_u.t(A3s), 'A4': radio_u.t(A4s), 'handoff': radio_u.duration},
  'camera': room_cam, 'audio': radio_audio, 'audioSynth': [radio_synth],
  'scenes': [{'id': 'room', 'time': [0, radio_u.duration], 'nodes': outside_room + [radio_set] + words_nodes + [room_birds, hero_room]}]}

# ---------------- the sky (beats 1.7-1.14) ----------------
s = sky_u.t
sky_cam = {'focus': [[0, 2.5]], 'x': [[0, 500], [s(L01e), 512, 'signature'], [sky_u.duration, 512]],
           'y': [[0, 281.25], [sky_u.duration, 281.25]],
           'zoom': [[0, 1.0], [0.9, 1.06, 'out'], [sky_u.duration, 1.06]],
           '_why': 'focus stays at d 2.5 as the room camera ended; the push through the window eases out here (continuous with radio.json), then a slow 12 u pan right on the parallax layers (1.7); still from L02 on (I5)'}
sky_plates = []
for k, (a, at, size, d, why) in OUT.items():
    n = {'id': k, 'type': 'image', 'space': 'world', 'time': [0, sky_u.duration], 'asset': a, 'at': at, 'size': size, 'depth': {'d': d, 'hazeColor': AIRLIGHT, '_why': why},
         'z': {'sky': 0, 'clouds': 1, 'skyline-far': 2, 'skyline-mid': 3}[k]}
    if k == 'sky': n['grade'] = SKY_GRADE
    if k == 'clouds': n['edgeFade'] = CLOUD_FADE
    if k == 'clouds': n['tracks'] = {'x': [[0, -3], [sky_u.duration, -50, 'linear']], 'opacity': [[0, 0.8]]}
    sky_plates.append(n)

def label(id_, copy_key, text, font, size, tier, color, center, t_in, t_out, shadow=True):
    COPY_SKY[copy_key] = text
    n = {'id': id_, 'type': 'text', 'copy': copy_key, 'font': font, 'size': size, 'color': color, 'align': 'center', 'tier': tier,
         'space': 'frame', 'at': center, 'time': [s(t_in), s(t_out)],
         'tracks': {'y': [[s(t_in), 8], [R3(s(t_in) + 0.6), 0, 'enter']], 'opacity': [[s(t_in), 0], [R3(s(t_in) + 0.6), 1, 'enter'], [R3(s(t_out) - 0.35), 1], [s(t_out), 0, 'exit']]}}
    if shadow: n['style'] = {'filter': 'drop-shadow(0px 2px 8px rgba(4,10,20,0.95))', '_why': 'legibility over the bright horizon band (T6)'}
    if shadow: n['halo'] = halo(size)
    n['z'] = LABEL_Z
    return n
# T6: the dusk sky's pink and peach band measured 1.4-2.4:1 behind the labels with the shadow alone (audit --contrast,
# 2026-11-29). The halo darkens each label's own local sky (STANDARDS R5) instead of darkening the whole plate.
LABEL_Z = 7   # above every sky layer and the birds (z 0-6): the labels were drawn under the clouds plate (z 1, opacity 0.8), which tinted them pink (T6, I3)
COPY_SKY = {}
L02s, L02e = speech('L02'); L03s, L03e = speech('L03'); L04s, L04e = speech('L04'); L05s, L05e = speech('L05'); L06s, L06e = speech('L06'); L07s, L07e = speech('L07')
labels = [
 label('l-tokens', 'tokens', 'tokens processed every month', 'display', 36, 'T1', 'textWarm', [500, 318], word('L01', 'tokens'), L03s + 0.2),
 label('l-google', 'google', "Google alone · by Google's own count", 'body', 30, 'T2', 'textWarm', [500, 362], word('L02', 'Google'), L03s + 0.2),
 label('l-2024', 'y2024', '2024', 'display', 42, 'T1', 'textWarm', [172, 318], L03s + 0.4, L04s - 0.1),
 label('l-2026', 'y2026', '2026', 'display', 42, 'T1', 'textWarm', [660, 385],   # gate 4c: centred at 740 it sat on the spire's tip; 660 keeps it under the disk (x 600-880), clear of the spire
  word('L03', 'hundred'), L04s - 0.1),   # gate 4c: at "three" the disk was still entering; "hundred" leaves 2.03 s on screen (T8 >= 2 s)
 label('l-x300', 'x300', '>300×', 'display', 60, 'T3', 'amber', [440, 150], word('L03', 'times'), L04s - 0.1),
 label('l-300t', 'trillion', '≈ 300 trillion tokens', 'display', 38, 'T1', 'textWarm', [340, 276], word('L04', 'three'), L06s),
 label('l-300t-sub1', 'trillionSub1', 'all usable public text people have written', 'body', 30, 'T2', 'textWarm', [340, 314], word('L04', 'three') + 0.3, L06s),
 label('l-300t-sub2', 'trillionSub2', 'Epoch AI estimate', 'body', 30, 'T2', 'textWarm', [340, 350], word('L04', 'three') + 0.3, L06s),
 label('l-tenth', 'tenth', '1/10', 'display', 48, 'T3', 'amber', [300, 105], word('L05', 'tenth'), L06e + 0.5),
]
# r4 #18: the 2024 knot is 1/300 of the 2026 disk (about 11 birds at x 150-190, y 245-270 frame u, probed 22.5-23.5 s);
# at bird size it is easy to miss, so a thin ring marks it while "2024" is up, and the label sits under it.
labels.append({'id': 'knot-ring', 'type': 'shape', 'shape': 'ring', 'space': 'frame', 'center': [172, 258], 'radius': 36, 'stroke': 'textWarm', 'strokeWidth': 2.2,
  'time': [s(L03s + 0.6), R3(s(word('L03', 'three')) + 0.75)], 'z': LABEL_Z, '_rule': 'L1: 2.2 u = 4.2 px; marks the 2024 knot until it leaves for the disk (r4 #18)',
  'tracks': {'opacity': [[s(L03s + 0.6), 0], [R3(s(L03s + 0.6) + 0.4), 0.85, 'enter'], [R3(s(word('L03', 'three')) + 0.45), 0.85], [R3(s(word('L03', 'three')) + 0.75), 0, 'exit']],
             'scale': [[s(L03s + 0.6), 1.4], [R3(s(L03s + 0.6) + 0.4), 1, 'enter']]}})
# ×1 ... ×10 counter: 10 laps between "ten" and the second "again" (accelerating)
t_ten, t_again2 = word('L07', 'ten'), word('L07', 'again', 2)
laps = [R3(t_ten + (t_again2 - t_ten) * k / 10) for k in range(1, 11)]   # one tick per lap of the human flock past the gate
for k, tl in enumerate(laps, 1):
    t_next = laps[k] if k < 10 else L07e + 1.2
    COPY_SKY[f'lap{k}'] = f'×{k}'
    labels.append({'id': f'l-lap{k}', 'type': 'text', 'copy': f'lap{k}', 'font': 'display', 'size': 52, 'color': 'amber', 'align': 'center', 'tier': 'T3',
                   'space': 'frame', 'at': [720, 150], 'time': [s(tl),   # r4 #26: beside the ring (x 280-640), not in the corner
                    s(t_next) if k == 10 else R3(s(t_next) - 0.017)],   # ends half a frame before the next count (the compiler's interval is closed; I3 caught both on one frame)
                   'style': {'filter': 'drop-shadow(0px 2px 6px rgba(4,10,20,0.85))'}, 'halo': halo(52), 'z': LABEL_Z,
                   'tracks': {'scale': [[s(tl), 1.12], [R3(s(tl) + 0.18), 1, 'enter']]} if k < 10 else {'scale': [[s(tl), 1.2], [R3(s(tl) + 0.3), 1, 'enter']], 'opacity': [[R3(s(t_next) - 0.4), 1], [s(t_next), 0, 'exit']]}})
# ---------------- the sky flock (1.7-1.14): Google's murmuration (G) and people's writing (H) ----------------
NG, NH = 2600, 260               # H's disk (r 44) is 1/10 of G's disk (r 140) at the same bird density (1.10-1.11)
t_three = s(word('L01', 'three')); FORM = R3(t_three - 0.15)
t3 = s(L03s); t300 = s(word('L03', 'three')); t_than = s(word('L03', 'than')); t4 = s(L04s); t_use = s(word('L04', 'usable')); t_tenth = s(word('L05', 'tenth')); t7 = s(L07s)
t_ten_u, t_again_u, t7e, END = s(t_ten), s(t_again2), s(L07e), sky_u.duration
HAND_HERO = [round((WIN[0] + 20 - CAM_HAND[0]) * CAM_HAND[2] + W / 2, 1), round((WIN[1] - 60 - CAM_HAND[1]) * CAM_HAND[2] + H / 2, 1)]   # the room hero's end (room world WIN + (20, -60)) through the handoff camera
# The room hero crosses the handoff falling at about (-130, +676) u/s on screen (audit hero log, 12.05-12.10 s; the camera's push
# carries it down). A signature-eased straight fall started from rest, so it stopped dead and reversed in 3 frames. The sky's fall
# now leaves along that velocity on an arc: with the 'outQuint' curve (start slope 1/0.22 = 4.55) over 0.7 s, a quadratic arc's
# start velocity is 2 (via - from) x 4.55 / 0.7, so via = from + v x 0.077 s; it dips about 25 u, slows and turns up (skill §4
# arcs, anticipation; gate 3f follow-up). The 'enter' curve (slope 14) reversed within one frame.
HAND_VIA = [round(HAND_HERO[0] - 130 * 0.077, 1), round(HAND_HERO[1] + 676 * 0.077, 1)]
GATE = [480, 319]                # the front of the lap loop, where the hero waits as the gate (1.13)
G_ALL = {'population': 'G'}
FL = {'topo': 7, 'sep': [5, 0.5], 'ali': [0, 2.4], 'coh': [0, 1.8], '_why': 'topological 7 neighbours (Ballerini et al. 2008); separation metric'}
ARR = lambda k=40, d=8, v=420: {'maxSpeed': v, 'slowRadius': 45, 'k': k, 'damping': d}
NUMBER = {'copy': 'number', 'font': 'display', 'size': 116,   # r4 #15: 130 ran past title-safe at both ends (x 30 and 1870 px)
           'at': [500, 185], 'sample': 2.0}   # centre lowered 25 u into brighter sky (T6)
COPY_SKY['number'] = '3.2 quadrillion'
# T6 (audit 2026-11-29 15:52Z, 0.25 s step): l-tokens measured 4.45:1 at film 15.0 s, entering over the forming murmuration
# while its halo was still fading up with it. A tight outline (spread, as Unit 3's labels) carries it through the entrance.
for n in labels:
    if n['id'] == 'l-tokens': n['halo'] = {**n['halo'], 'spread': 0.04, '_rule': n['halo'].get('_rule', '') + '; spread 0.04 em for the entrance over the flock (T6, R5)'}
# The radio's word-birds cross the 12.15 s handoff (fresh-agent gate 18:45Z: 452 warm birds vanished in one frame and the sky
# opened empty). Their drawn state on the last radio frame (plan/handoff/u1-room-birds.json, frame units; sky world = frame
# units at the handoff, as HAND_HERO) is advanced one frame and becomes population W: same birds, same tint, same drawn size.
# They are near the camera (23-30 u against the sky flock's 10-13 u), so they lift over it and leave the top of the frame,
# each to its nearest exit point, and are retired there (consumeAt), so they never join the later phases.
_hb = json.load(open(CUT / 'plan/handoff/u1-room-birds.json'))
_dt = HANDOFF - _hb['t']   # from the last radio frame to sky t = 0
W_POINTS = [[round(b['at'][0] + b['v'][0] * _dt, 1), round(b['at'][1] + b['v'][1] * _dt, 1), b['v'][0], b['v'][1], b['size']] for b in _hb['birds']]
NW = len(W_POINTS)
sky_birds = {'id': 'sky-birds', 'type': 'swarm', 'space': 'world', 'time': [0, END], 'z': 6, 'seed': 4417, 'step': 1 / 60,
 'populations': [
   {'id': 'G', 'count': NG, 'colors': ['black'], 'weights': [1], 'size': [10, 13], 'shape': 'sprite', 'sprite': {**SPRITE, 'glide': {'share': 0.3, 'period': 2.4}},
    'depthBands': [{'share': 0.2, 'size': 1.35, 'alpha': 0.95, 'parallax': 1.15}, {'share': 0.55, 'size': 1.0, 'alpha': 0.92, 'parallax': 1.0},
                   {'share': 0.25, 'size': 0.65, 'alpha': 0.62, 'parallax': 0.85, '_why': 'far birds smaller and fainter (I8)'}]},
   {'id': 'H', 'count': NH, 'colors': ['black'], 'weights': [1], 'size': [10, 13], 'shape': 'sprite',
    'sprite': {**SPRITE, 'tint': 'sunlitAmber', 'tintAmount': 1.0}, '_why': 'people\'s writing: the same birds, lit warm by the sunset so the two flocks stay distinct (1.10). I12: heroAmber at 0.55 landed on the sky\'s own luminance (measured 1.2-1.5:1, gate run 1 "faint"); a light sunlit amber clears 3:1 and stays apart from the dark flock',
    'depthBands': [{'share': 1.0, 'size': 1.0, 'alpha': 0.95, 'parallax': 1.0}]},
   {'id': 'W', 'count': NW, 'colors': ['black'], 'weights': [1], 'size': [6.5, 8.5], 'shape': 'sprite', 'sprite': {**SPRITE, 'glide': {'share': 0.25, 'period': 2.4}, 'tint': 'textWarm', 'tintAmount': 0.0},
    'depthBands': [{'share': 1.0, 'size': 1.0, 'alpha': 0.95, 'parallax': 1.0}], '_why': 'the radio\'s word-birds, continued across the 12.15 s handoff (same tint and alpha as radio.json; per-bird drawn size from the handoff file)'}],
 'hero': {'population': 'G', 'index': 0, **hero_swarm(),
          'source': {'fall': {'time': [0, 0.7], 'from': HAND_HERO, 'via': HAND_VIA, 'to': [560, 300], 'ease': 'outQuint'}}, '_why': 'continues from the room hero; becomes the decimal point (1.7)'},
 'sources': [
   {'id': 'src-G', 'population': 'G', 'range': [1, NG], 'kind': 'edges', 'birth': [0.0, 0.9], 'speed': [120, 180],
    'ribbons': [{'from': [-60, 250], 'dir': [1, -0.3], 'width': 120}, {'from': [-60, 140], 'dir': [1, 0.1], 'width': 90}, {'from': [1060, 110], 'dir': [-1, 0.15], 'width': 90}],
    '_why': 'r4 #13: birds stream in from both sides above the roofs (they had poured up through the skyline, a vertical smear in front of the buildings)'},
   {'id': 'src-H', 'population': 'H', 'kind': 'edges', 'birth': [t_use, R3(t_use + 1.2)], 'speed': [90, 140],
    'ribbons': [{'from': [300, 470], 'dir': [0, -1], 'width': 260}], '_why': 'sparks rise from the city\'s lit windows: people\'s writing (1.10)'},
   {'id': 'src-W', 'population': 'W', 'kind': 'points', 'at': 0, 'points': W_POINTS, '_why': 'every radio word-bird is born where it was drawn on the last radio frame, at its velocity and size'}],
 'render': {'headingRate': 7, 'headingMinSpeed': 25, 'breathe': {'radius': 1.5, 'period': [1.6, 2.6]}},
 'phases': [
   {'id': 'murmur', 'time': [0, FORM], 'members': G_ALL, 'forces': {'flock': {**FL, 'mates': 'population', '_mates': 'the radio word-birds (W) pass overhead in the first second; the murmuration flocks with its own birds only'}, 'noise': {'scale': 0.005, 'strength': 26, 'drift': 0.2},
     'attract': {'lissajous': {'center': [500, 175], 'amp': [230, 55], 'period': 7.5, 'phase': 0}, 'strength': 240},
     'contain': {'rect': [-40, -20, 1080, 400], 'strength': 120}, **FLIGHT}},
   {'id': 'overhead', 'time': [0, 3.0], 'members': {'population': 'W'},
    'forces': {'seek': {'targets': {'line': {'from': [-120, -70], 'to': [1120, -70], 'spread': 60}}, 'assign': 'nearest', 'arrive': ARR(30, 6, 380), 'consumeAt': 30}},
    '_why': 'the near word-birds lift over the camera and leave the top of the frame while the flock pours up from the window (handoff continuity, skill section 5)'},
   {'id': 'form-number', 'time': [FORM, t3], 'members': {'population': 'G', 'range': [1, NG]},
    'forces': {'seek': {'targets': {'text': NUMBER}, 'assign': 'nearest', 'delayBy': 'distance', 'delayRange': [0, 0.9], 'arrive': ARR(42, 9)},
               'noise': {'scale': 0.02, 'strength': 5, 'drift': 0.3}, '_why': '"3.2 quadrillion" at 130 u, ~820 u wide (1.7, I2)'}},
   {'id': 'hero-point', 'time': [FORM, t3], 'members': {'hero': True},
    'forces': {'seek': {'targets': {'textChar': {**NUMBER, 'char': 1}}, 'arrive': ARR(42, 9)}, '_why': 'the hero is the decimal point'}},
   {'id': 'knot-2024', 'time': [t3, t300], 'members': {'population': 'G', 'range': [1, 12]},
    'forces': {'orbit': {'center': [205, 250], 'radius': [12, 22], 'omega': 1.3, 'direction': 1, 'follow': {'k': 18, 'damping': 6}}, 'maxSpeed': 400,
               '_why': '2024: 11 birds (1/300 of the flock) (1.9)'}},
   {'id': 'leave', 'time': [t3, t_than], 'members': {'population': 'G', 'range': [12, NG]},
    'forces': {'impulse': {'at': R3(t3 + 0.02), 'from': [500, 160], 'speed': [90, 170], 'mode': 'tangent', 'direction': 1, 'outward': 0.3},
               'seek': {'targets': {'line': {'from': [1045, 110], 'to': [1085, 310], 'spread': 20}}, 'assign': 'nearest', 'delayBy': 'distance', 'delayRange': [0, 0.6], 'arrive': ARR(30, 7, 520)},
               '_why': 'the rest of the flock leaves frame right, so only 2024\'s knot remains. Gate 4c: it waits just past the frame edge (visible right edge x 984 at zoom 1.06, plus a bird length), not at x 1160-1260, from where the disk took 1.5-2 s to fill and "2026" stood over empty sky'}},
   {'id': 'hero-2024', 'time': [t3, t300], 'members': {'hero': True}, 'forces': {'seek': {'targets': {'point': [232, 236]}, 'arrive': ARR(30, 8, 300)}}},
   {'id': 'grow-2026', 'time': [t_than, t4], 'members': {'population': 'G', 'range': [12, NG]},
    'forces': {'seek': {'targets': {'cluster': {'center': [740, 205], 'radius': 140, 'distribution': 'disk', 'jitter': 0.12}}, 'assign': 'nearest', 'delayBy': 'distance', 'delayRange': [0, 0.5], 'arrive': ARR(30, 8, 520)},
               'noise': {'scale': 0.012, 'strength': 18, 'drift': 0.3}, '_why': 'the returning flock fills a disk 300x the knot\'s area, starting at "than" (0.21 s before "three") so the disk is there when "2026" appears (gate 4c)'}},
   {'id': 'grow-2026-knot', 'time': [t300, t4], 'members': {'population': 'G', 'range': [1, 12]},
    'forces': {'seek': {'targets': {'cluster': {'center': [740, 205], 'radius': 140, 'distribution': 'disk', 'jitter': 0.12}}, 'assign': 'nearest', 'delayBy': 'distance', 'delayRange': [0, 0.8], 'arrive': ARR(30, 8, 520)},
               'noise': {'scale': 0.012, 'strength': 18, 'drift': 0.3}, '_why': 'the 2024 knot streams right into the disk at "three hundred" (1.9)'}},
   {'id': 'hero-2026', 'time': [t300, t4], 'members': {'hero': True}, 'forces': {'seek': {'targets': {'point': [700, 262]}, 'arrive': ARR(30, 8, 300)}},
    '_why': 'the hero joins the 2026 disk below the ">300×" label: streaming with the knot it flew through the label (I3, 24.0-24.25 s, once its I13 glow was visible)'},
   {'id': 'hold-2026', 'time': [t4, t_tenth], 'members': G_ALL,
    'forces': {'seek': {'targets': {'cluster': {'center': [740, 205], 'radius': 140, 'distribution': 'disk', 'jitter': 0.12}}, 'assign': 'nearest', 'arrive': ARR(30, 8)},
               'noise': {'scale': 0.012, 'strength': 20, 'drift': 0.3}}},
   {'id': 'people', 'time': [t_use, t7], 'members': {'population': 'H'},
    'forces': {'seek': {'targets': {'cluster': {'center': [300, 205], 'radius': 44, 'distribution': 'disk', 'jitter': 0.15}}, 'assign': 'nearest', 'delayBy': 'distance', 'delayRange': [0, 0.6], 'arrive': ARR(40, 8, 320)},
               'noise': {'scale': 0.02, 'strength': 12, 'drift': 0.3}, '_why': 'all usable public text: a compact warm flock, 1/10 of Google\'s disk (1.10)'}},
   {'id': 'ten-flocks', 'time': [t_tenth, t7], 'members': G_ALL,
    'forces': {'seek': {'targets': {'grid': {'groups': 10, 'cols': 5, 'origin': [520, 120], 'spacing': [95, 105], 'radius': 44, 'distribution': 'disk', 'membersBy': 'index', 'jitter': 0.15}},
               'assign': 'nearest', 'arrive': ARR(40, 8)}, 'noise': {'scale': 0.02, 'strength': 12, 'drift': 0.3},
               '_why': 'Google\'s month divides into ten flocks the size of all human writing (1.11); they hold through "Let me say that again" (1.12)'}},
   {'id': 'river', 'time': [t7, t7e], 'members': G_ALL,
    'forces': {'orbit': {'center': [480, 215], 'radius': [150, 172], 'omega': 0.9, 'direction': 1, 'follow': {'k': 18, 'damping': 6}, 'enter': {'delayBy': 'index', 'delayRange': [0, 0.9]}}, 'maxSpeed': 700,
               '_why': 'the month as a river looping over the city (1.13)'}},
   {'id': 'laps', 'time': [t7, t7e], 'members': {'population': 'H'},
    'forces': {'orbit': {'center': [480, 215], 'radius': [96, 112], 'laps': {'count': 10, 'start': t_ten_u, 'end': t_again_u, 'spread': 3.6}, 'direction': 1, 'follow': {'k': 90, 'damping': 16}},
               '_why': 'all of people\'s writing passes the gate ten times (1.13)'}},
   {'id': 'hero-gate', 'time': [t7, t7e], 'members': {'hero': True}, 'forces': {'seek': {'targets': {'point': GATE}, 'arrive': ARR(40, 8, 300)}}},
   {'id': 'dive', 'time': [t7e, END], 'members': {'population': 'all'},
    'forces': {'seek': {'targets': {'line': {'from': [80, 700], 'to': [920, 700], 'spread': 140}}, 'assign': 'orderX', 'delayBy': 'distance', 'delayRange': [0, 0.8], 'arrive': ARR(50, 7, 900)},
               '_why': 'the flock dives down into the city and out of the bottom of frame; Unit 2 opens on the same birds coming down onto the street (1.14). r4 #89: the old target, a line at y 470, flattened the flock into a bar across the skyline'}},
   {'id': 'hero-dive', 'time': [t7e, END], 'members': {'hero': True}, 'forces': {'seek': {'targets': {'point': [600, 470]}, 'arrive': ARR(50, 7, 900)}}}],
 'gates': [{'id': 'gate', 'time': [t_ten_u, t_again_u + 0.3], 'at': GATE, 'radius': 16, 'members': {'population': 'H'},
            'onPass': {'flash': {'gain': 1.8, 'life': 0.18}}}]}
L01_audio = clip(sky_u, 'L01', 'voice')
# A4 (item 17): measured with tools/audioqa.py on the full film at the flat MUSIC_GAIN, the score sat 24.1 / 24.0 / 24.4 /
# 21.2 / 24.6 / 24.8 / 20.8 dB under L01-L07 (target 22). As in Unit 3, each line gets its own offset toward 22.5 dB
# (0.5 dB of margin), ramped in the gap before it, never under a word (A4: music moves between lines).
SKY_LINE_OFFSET = {'L01': 1.6, 'L02': 1.5, 'L03': 1.9, 'L04': -0.7, 'L05': 2.1, 'L06': 2.3, 'L07': -1.7}
SKY_MUSIC_TRACK, _prev_end, _prev_off = [], 0.0, SKY_LINE_OFFSET['L01']
for _cid in ['L01', 'L02', 'L03', 'L04', 'L05', 'L06', 'L07']:
    _s0, _s1 = s(speech(_cid)[0]), s(speech(_cid)[1])
    _a = max(_prev_end, 0.0); _b = max(_a, R3(_s0 - 0.05))
    assert _cid == 'L01' or _b - _a >= 0.1, ('A4: no gap to move the score in before', _cid, _a, _b)
    SKY_MUSIC_TRACK += [[R3(_a), _prev_off], [R3(_b), SKY_LINE_OFFSET[_cid]]]
    _prev_end, _prev_off = _s1, SKY_LINE_OFFSET[_cid]
sky_audio = [L01_audio] + [clip(sky_u, c, 'voice', fadeIn=0.01, fadeOut=0.02) for c in ['L02', 'L03', 'L04', 'L05', 'L06', 'L07']] + \
  [music_clip(sky_u, MUSIC_GAIN, fadeIn=1.2, gainTrack=SKY_MUSIC_TRACK, _why='the score enters with the narrator after the silent final channel change (explainer-audio-mix §4); MUSIC_GAIN from audioqa: 22 dB under speech, never under 20 (A3, A4)'),
   SFX('sfx-wind-gust', s(L07e + CLEAR), fx_to('sfx-wind-gust', L01_LEVEL - 14))]   # the flock's rush in the gap after L07: an effect stays well under the voice (A2), 14 dB down
sky_json = {'id': sky_u.id, 'title': 'Unit 1b · the dusk sky over the city (PLAN 1.7-1.14)', 'duration': sky_u.duration, 'copy': 'assets/copy-sky.json',
  'assets': {**ASSETS, 'copy': {'src': 'assets/copy-sky.json', 'kind': 'copy'}},
  'cues': {'L01': s(L01s), 'L02': s(L02s), 'L03': s(L03s), 'L04': s(L04s), 'L05': s(L05s), 'L06': s(L06s), 'L07': s(L07s), 'end': sky_u.duration},
  'camera': {**sky_cam, 'ambientMute': [[s(L06s - 0.2), s(L07s + 0.1)]]}, 'audio': sky_audio,
  'duck': [{'bus': 'music', 'under': 'voice', 'depth_dB': -9, 'attack': 0.05, 'release': 0.4, 'threshold_dB': -40, '_rule': 'A4'}],
  'scenes': [{'id': 'sky', 'time': [0, sky_u.duration], 'nodes': sky_plates + labels + [sky_birds]}],
  'qa': {'allowStill': [[['L06', -0.16], 'L07']],
         '_note': "PLAN 1.12 designed stillness: the birds slow to 5% and everything holds from just before 'Let me say that again' until 'Every' (L07)."}}

write(U / 'assets/copy-radio.json', COPY); write(U / 'assets/copy-sky.json', COPY_SKY)
write(U / 'radio.json', radio_json); write(U / 'sky.json', sky_json)
print('radio', radio_u.duration, 's; sky', sky_u.duration, 's; handoff at', HANDOFF)
