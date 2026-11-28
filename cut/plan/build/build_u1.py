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
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from lib import *

U = CUT / 'units/01-scale'
A1s, A1e = speech('A1'); A2s, A2e = speech('A2'); A3s, A3e = speech('A3'); A4s, A4e = speech('A4'); L01s, L01e = speech('L01')
HANDOFF = R3(L01s + 0.14)             # the window fills the frame just after the narrator's first word starts
radio_u = Unit('u1-radio', 0.0, HANDOFF)
sky_end = R3(speech('L08')[0] - 0.75)  # Unit 2 opens 0.75 s before L08 (PLAN 2.1)
sky_u = Unit('u1-sky', HANDOFF, sky_end)

IMG = lambda i: {'src': f'assets/img/{i}.png', 'kind': 'image'}
ASSETS = {i: IMG(i) for i in ['U1-room', 'U1-window-frame', 'U1-radio', 'U1-radio-dial-glow', 'U1-radio-needle',
                              'U1-sky-dusk', 'U1-skyline-far', 'U1-skyline-mid', 'U1-clouds', 'U1-starling-sheet']}

# ---------------- the outside composition (sky.json opens on this; frame units, camera at rest) ----------------
OUT = {  # id: (asset, at, size, depth d, why)
 'sky':  ('U1-sky-dusk', [-60, -40], [1120, 630], 8, 'farthest plate; the warm band sits low behind the skyline'),
 'clouds': ('U1-clouds', [-420, -30], [1400, 486.1], 6, 'thin clouds drift (ambient layer); the hook-shaped wisp starts out of frame left'),
 'skyline-far': ('U1-skyline-far', [-100, 352], [1200, 250], 4, 'far towers at the horizon, hazed by depth; spires stay below y 420 so labels sit in clean sky (I3)'),
 'skyline-mid': ('U1-skyline-mid', [-100, 392], [1200, 333.3], 2.5, 'nearer roofs, water towers and spire along the bottom fifth'),
}

# ---------------- the room camera (beats 1.0-1.6) ----------------
CAM_START = (540, 340, 2.0)            # radio fills ~71% of frame height (I2), words have the upper third
CAM_PULL = (600, 320, 1.55)            # pull-back reveals window and city (1.4-1.5)
WIN = (642, 289)                        # window-opening centre in room world units
CAM_HAND = (WIN[0], 195, 3.6)           # aim above the radio (radio top y 278): at zoom 3.6 the frame spans y 117-273 and x 503-781, all inside the opening
room_cam = {
 'x': [[0, CAM_START[0]], [radio_u.t(A3s - 0.5), CAM_START[0]], [radio_u.t(A4e), CAM_PULL[0], 'signature'], [radio_u.t(HANDOFF), CAM_HAND[0], 'in']],
 'y': [[0, CAM_START[1]], [radio_u.t(A3s - 0.5), CAM_START[1]], [radio_u.t(A4e), CAM_PULL[1], 'signature'], [radio_u.t(HANDOFF), CAM_HAND[1], 'in']],
 'zoom': [[0, CAM_START[2]], [radio_u.t(A3s - 0.5), CAM_START[2]], [radio_u.t(A4e), CAM_PULL[2], 'signature'], [radio_u.t(HANDOFF), CAM_HAND[2], 'in']],
 'focus': [[0, 1], [radio_u.t(A4e), 1], [radio_u.t(HANDOFF), 2.5, 'signature']],
 '_why': 'hold close on the radio for A1-A2; single-axis pull-back through A3-A4 as the voices recede (P2); then accelerate (ease in) through the window: the push continues into sky.json, which eases it out',
}

# outside plates in the room: back-project the sky composition through the handoff camera
outside_room = []
for k, (a, at, size, d, why) in OUT.items():
    wa, ws = depth_unproject(at, size, d, CAM_HAND)
    node = {'id': f'out-{k}', 'type': 'image', 'space': 'world', 'time': [0, radio_u.duration], 'asset': a, 'at': wa, 'size': ws,
            'depth': {'d': d, '_why': why}, 'z': {'sky': 0, 'clouds': 1, 'skyline-far': 2, 'skyline-mid': 3}[k]}
    if k == 'clouds': node['tracks'] = {'x': [[0, 0], [radio_u.duration, -3, 'linear']], 'opacity': [[0, 0.8]]}
    outside_room.append(node)

# ---------------- radio, dial, needle, shadow ----------------
RADIO_AT, RADIO_SIZE = [430, 278], [300, 200]          # feet on the sill (sill top y = 478)
NEEDLE0 = 0                                             # needle x offset (u) at the left of the dial
STATIONS = [16, 38, 58, 76]                              # needle offsets for A1..A4; full sweep ends at 92
def needle_track():
    k = [[0, NEEDLE0]]
    for i, (s, e) in enumerate([(A1s, A1e), (A2s, A2e), (A3s, A3e), (A4s, A4e)]):
        prev_end = [0.30, A1e, A2e, A3e][i]
        k += [[radio_u.t(prev_end + 0.02), k[-1][1]], [radio_u.t(s - 0.05), STATIONS[i], 'signature']]
    k += [[radio_u.t(A4e + 0.04), STATIONS[-1]], [radio_u.t(A4e + 0.69), 92, 'signature']]
    return k
radio_set = {'id': 'room-set', 'type': 'group', 'space': 'world', 'time': [0, radio_u.duration], 'z': 5,
  'depth': {'d': 1, '_why': 'focus plane: wall, window and radio share it'}, 'children': [
   {'id': 'room', 'type': 'image', 'asset': 'U1-room', 'at': [0, 0], 'size': [1000, 562.5]},
   {'id': 'radio-shadow', 'type': 'shape', 'shape': 'ellipse', 'center': [583, 478], 'radius': [158, 9],
    'fill': {'radial': {'stops': [[0, '#000000B3'], [1, '#00000000']]}}, '_why': 'contact shadow on the sill (I8)'},
   {'id': 'radio', 'type': 'image', 'asset': 'U1-radio', 'at': RADIO_AT, 'size': RADIO_SIZE},
   {'id': 'radio-glow', 'type': 'image', 'asset': 'U1-radio-dial-glow', 'at': RADIO_AT, 'size': RADIO_SIZE, 'blend': 'add',
    'tracks': {'opacity': [[0, 0], [0.30, 0], [0.42, 0.85], [0.46, 0.4], [0.52, 1], [radio_u.t(A4e + 0.6), 1], [radio_u.t(A4e + 1.0), 0.15, 'exit']]},
    '_why': 'the dial lamp warms up with a two-frame flicker (1.0) and dims at the final change (1.6)'},
   {'id': 'radio-needle', 'type': 'image', 'asset': 'U1-radio-needle', 'at': RADIO_AT, 'size': RADIO_SIZE, 'tracks': {'x': needle_track()}},
   {'id': 'radio-needle-glow', 'type': 'image', 'asset': 'U1-radio-needle', 'at': RADIO_AT, 'size': RADIO_SIZE, 'blend': 'add',
    'tracks': {'x': needle_track(), 'opacity': [[0, 0], [0.5, 0.8]]}, 'style': {'filter': 'drop-shadow(0px 0px 3px rgba(255,170,90,0.9))'},
    '_why': 'the thin needle gets a glow so it reads at phone size (ASSETS intake note, I9)'},
  ]}

# ---------------- agent words (T1 36 u effective; I2/T1/T5) ----------------
COPY = {}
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
              'style': {'filter': 'drop-shadow(0px 1px 3px rgba(0,0,0,0.75))'},
              'tracks': {'y': [[t0, 6], [R3(t0 + 0.4), 0, 'enter'], [radio_u.t(end), -9, 'linear']],
                         'x': [[t0, 0], [radio_u.t(end), 5, 'linear']],
                         'opacity': [[t0, 0], [R3(t0 + 0.4), 1, 'enter'], [radio_u.t(end - 0.3), 1], [radio_u.t(end), 0, 'exit']]},
              '_todo': 'E2: dissolve into birds (text-pixel source) instead of fading'})
            x += wid; wi += 1
    return nodes
words_nodes = []
words_nodes += agent_words('A1', [(330, 252, 3)], 18, A1e + 0.25)
words_nodes += agent_words('A2', [(330, 240, 3), (330, 264, 3)], 18, A2e + 0.25)
words_nodes += agent_words('A3', [(352, 236, 3)], 22, A3e + 0.25)
words_nodes += agent_words('A4', [(372, 238, 5)], 22, A4e + 0.30)

# ---------------- hero ember leaves the dial at the final change (1.6) ----------------
HERO_W0 = [RADIO_AT[0] + 0.62 * RADIO_SIZE[0], RADIO_AT[1] + 0.42 * RADIO_SIZE[1]]
hero_room = {'id': 'hero', 'type': 'shape', 'shape': 'dot', 'space': 'world', 'time': [radio_u.t(A4e + 0.3), radio_u.duration], 'z': 9,
  'depth': {'d': 1}, 'center': HERO_W0, 'radius': 2.0, 'fill': 'heroAmber', 'halo': {'radius': 5, 'color': 'heroAmber'},
  'tracks': {'x': [[radio_u.t(A4e + 0.3), 0], [radio_u.duration, WIN[0] - HERO_W0[0] + 20, 'signature']],
             'y': [[radio_u.t(A4e + 0.3), 0], [radio_u.duration, WIN[1] - HERO_W0[1] - 60, 'signature']],
             'opacity': [[radio_u.t(A4e + 0.3), 0], [radio_u.t(A4e + 0.5), 1]]},
  '_why': 'the hero token leaves the radio with the last channel and heads out of the window (PLAN §1 character)'}

# ---------------- sound (explainer-audio-mix; A3 receding, A4 further; channel changes in the gaps) ----------------
AG = lambda cid, hi, g: clip(radio_u, cid, 'agents', gain_dB=g, fadeIn=0.03, fadeOut=0.06, filter={'type': 'bandpass', 'lo': 300, 'hi': hi})
SFX = lambda i, at, g=0: {'id': f'{i}@{at}', 'asset': f'assets/audio/{i}.wav', 'at': R3(at), 'gain_dB': g, 'bus': 'fx'}
# A3 and A4 recede with the pull-back: -2 dB / 3.6 kHz, then -5 dB / 3.0 kHz (inverse-square law, PLAN 1.4-1.5)
radio_audio = [AG('A1', 3400, 0), AG('A2', 3400, 0), AG('A3', 3600, -2), AG('A4', 3000, -5)]
radio_audio += [SFX('sfx-radio-click', 0.25), SFX('sfx-radio-static', 0.30, -6),
                SFX('sfx-tuning-sweep', radio_u.t(A1e + 0.02)), SFX('sfx-tuning-sweep', radio_u.t(A2e + 0.02)), SFX('sfx-tuning-sweep', radio_u.t(A3e + 0.02)),
                SFX('sfx-tuning-final', radio_u.t(A4e + 0.02))]

radio_json = {'id': radio_u.id, 'title': 'Unit 1a · the radio room (PLAN 1.0-1.6)', 'duration': radio_u.duration, 'copy': 'assets/copy-radio.json',
  'assets': {**ASSETS, 'copy': {'src': 'assets/copy-radio.json', 'kind': 'copy'}},
  'cues': {'A1': radio_u.t(A1s), 'A2': radio_u.t(A2s), 'A3': radio_u.t(A3s), 'A4': radio_u.t(A4s), 'handoff': radio_u.duration},
  'camera': room_cam, 'audio': radio_audio,
  'scenes': [{'id': 'room', 'time': [0, radio_u.duration], 'nodes': outside_room + [radio_set] + words_nodes + [hero_room]}]}

# ---------------- the sky (beats 1.7-1.14) ----------------
s = sky_u.t
sky_cam = {'focus': [[0, 2.5]], 'x': [[0, 500], [s(L01e), 512, 'signature'], [sky_u.duration, 512]],
           'y': [[0, 281.25], [sky_u.duration, 281.25]],
           'zoom': [[0, 1.0], [0.9, 1.06, 'out'], [sky_u.duration, 1.06]],
           '_why': 'focus stays at d 2.5 as the room camera ended; the push through the window eases out here (continuous with radio.json), then a slow 12 u pan right on the parallax layers (1.7); still from L02 on (I5)'}
sky_plates = []
for k, (a, at, size, d, why) in OUT.items():
    n = {'id': k, 'type': 'image', 'space': 'world', 'time': [0, sky_u.duration], 'asset': a, 'at': at, 'size': size, 'depth': {'d': d, '_why': why},
         'z': {'sky': 0, 'clouds': 1, 'skyline-far': 2, 'skyline-mid': 3}[k]}
    if k == 'clouds': n['tracks'] = {'x': [[0, -3], [sky_u.duration, -50, 'linear']], 'opacity': [[0, 0.8]]}
    sky_plates.append(n)

def label(id_, copy_key, text, font, size, tier, color, center, t_in, t_out, shadow=True):
    COPY_SKY[copy_key] = text
    n = {'id': id_, 'type': 'text', 'copy': copy_key, 'font': font, 'size': size, 'color': color, 'align': 'center', 'tier': tier,
         'space': 'frame', 'at': center, 'time': [s(t_in), s(t_out)],
         'tracks': {'y': [[s(t_in), 8], [R3(s(t_in) + 0.6), 0, 'enter']], 'opacity': [[s(t_in), 0], [R3(s(t_in) + 0.6), 1, 'enter'], [R3(s(t_out) - 0.35), 1], [s(t_out), 0, 'exit']]}}
    if shadow: n['style'] = {'filter': 'drop-shadow(0px 2px 6px rgba(4,10,20,0.85))'}
    return n
COPY_SKY = {}
L02s, L02e = speech('L02'); L03s, L03e = speech('L03'); L04s, L04e = speech('L04'); L05s, L05e = speech('L05'); L06s, L06e = speech('L06'); L07s, L07e = speech('L07')
labels = [
 label('l-tokens', 'tokens', 'tokens processed every month', 'display', 36, 'T1', 'textWarm', [500, 318], word('L01', 'tokens'), L03s + 0.2),
 label('l-google', 'google', "Google alone · by Google's own count", 'body', 27, 'T2', 'amber', [500, 362], word('L02', 'Google'), L03s + 0.2),
 label('l-2024', 'y2024', '2024', 'display', 42, 'T1', 'textWarm', [205, 318], L03s + 0.4, L04s - 0.1),
 label('l-2026', 'y2026', '2026', 'display', 42, 'T1', 'textWarm', [760, 318], word('L03', 'three'), L04s - 0.1),
 label('l-x300', 'x300', '×300', 'display', 60, 'T3', 'amber', [760, 110], word('L03', 'times'), L04s - 0.1),
 label('l-300t', 'trillion', '≈ 300 trillion tokens', 'display', 38, 'T1', 'textWarm', [500, 318], word('L04', 'three'), L06s),
 label('l-300t-sub', 'trillionSub', 'all usable public text people have written · Epoch AI estimate', 'body', 25, 'T2', 'cream', [500, 360], word('L04', 'three') + 0.3, L06s),
 label('l-tenth', 'tenth', '1/10', 'display', 48, 'T3', 'amber', [790, 110], word('L05', 'tenth'), L06e + 0.5),
]
# ×1 ... ×10 counter: 10 laps between "ten" and the second "again" (accelerating)
t_ten, t_again2 = word('L07', 'ten'), word('L07', 'again', 2)
laps = [R3(t_ten + (t_again2 - t_ten) * (1 - (1 - k / 10) ** 1.6)) for k in range(1, 11)]
for k, tl in enumerate(laps, 1):
    t_next = laps[k] if k < 10 else L07e + 1.2
    COPY_SKY[f'lap{k}'] = f'×{k}'
    labels.append({'id': f'l-lap{k}', 'type': 'text', 'copy': f'lap{k}', 'font': 'display', 'size': 52, 'color': 'amber', 'align': 'center', 'tier': 'T3',
                   'space': 'frame', 'at': [810, 110], 'time': [s(tl), s(t_next)], 'style': {'filter': 'drop-shadow(0px 2px 6px rgba(4,10,20,0.85))'},
                   'tracks': {'scale': [[s(tl), 1.12], [R3(s(tl) + 0.18), 1, 'enter']]} if k < 10 else {'scale': [[s(tl), 1.2], [R3(s(tl) + 0.3), 1, 'enter']], 'opacity': [[R3(s(t_next) - 0.4), 1], [s(t_next), 0, 'exit']]}})
hero_sky = {'id': 'hero', 'type': 'shape', 'shape': 'dot', 'space': 'world', 'time': [0, sky_u.duration], 'z': 9, 'depth': {'d': 1},
  'center': [500, 200], 'radius': 4, 'fill': 'heroAmber', 'halo': {'radius': 10, 'color': 'heroAmber'},
  'tracks': {'opacity': [[0, 1], [sky_u.duration, 1]]}, '_todo': 'E2: fly with the flock and land as the decimal point of 3.2; screen position at t=0 must match the room hero at handoff'}
L01_audio = clip(sky_u, 'L01', 'voice')
sky_audio = [L01_audio] + [clip(sky_u, c, 'voice', fadeIn=0.01, fadeOut=0.02) for c in ['L02', 'L03', 'L04', 'L05', 'L06', 'L07']] + \
  [{'id': 'music', 'asset': '../../assets/audio/music-r3.wav', 'at': 0, 'gain_dB': -22, 'bus': 'music', '_todo': 'real track: set level so music is 22 dB under speech (A4), measured by audioqa'},
   SFX('sfx-wind-gust', s(L07e + 0.15), -3)]
sky_json = {'id': sky_u.id, 'title': 'Unit 1b · the dusk sky over the city (PLAN 1.7-1.14)', 'duration': sky_u.duration, 'copy': 'assets/copy-sky.json',
  'assets': {**ASSETS, 'copy': {'src': 'assets/copy-sky.json', 'kind': 'copy'}},
  'cues': {'L01': s(L01s), 'L02': s(L02s), 'L03': s(L03s), 'L04': s(L04s), 'L05': s(L05s), 'L06': s(L06s), 'L07': s(L07s), 'end': sky_u.duration},
  'camera': {**sky_cam, 'ambientMute': [[s(L06s - 0.2), s(L07s + 0.1)]]}, 'audio': sky_audio,
  'duck': [{'bus': 'music', 'under': 'voice', 'depth_dB': -9, 'attack': 0.05, 'release': 0.4, 'threshold_dB': -40, '_rule': 'A4'}],
  'scenes': [{'id': 'sky', 'time': [0, sky_u.duration], 'nodes': sky_plates + labels + [hero_sky]}]}

write(U / 'assets/copy-radio.json', COPY); write(U / 'assets/copy-sky.json', COPY_SKY)
write(U / 'radio.json', radio_json); write(U / 'sky.json', sky_json)
print('radio', radio_u.duration, 's; sky', sky_u.duration, 's; handoff at', HANDOFF)
