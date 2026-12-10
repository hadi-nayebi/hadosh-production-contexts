"""Authoring tool (run once, locally): restructure the converted 1D-Approved opening
(opening-1d-source.json, beat-major) into the Beats 001-005 scene (element-major), adding the
per-element clocks measured against the current cut and the elements the cut has that the
1D-Approved timeline lacks (CRT "LLM" text, curl arrow). After this runs, the output JSON is the
source of truth and is edited by hand; this script is provenance only.
"""
import json, copy, sys, pathlib
here = pathlib.Path(__file__).resolve().parent.parent / 'system' / 'scenes'
src = json.loads((here / 'opening-1d-source.json').read_text())
F = 30.0
def clock(pairs):  # pairs of (cut frame, source frame) -> seconds
    return [[round(a / F, 4), round(b / F, 4)] for a, b in pairs]

CLOCKS = {
    'crt-light': clock([(0, 0), (32, 38), (62, 68), (90, 90)]),
    'book': clock([(0, 0), (45, 51), (48, 57), (51, 66), (54, 70), (60, 76), (66, 83), (69, 87), (160, 160), (172, 173), (216, 207), (700, 691)]),
    'words': clock([(0, 0), (46, 51), (48, 55), (51, 65), (54, 70), (57, 74), (63, 78), (66, 82), (69, 87), (78, 90), (87, 92), (160, 160), (700, 700)]),
    'numbers': clock([(0, 0), (58, 58), (61, 73), (64, 88), (67, 92), (82, 93), (85, 98), (88, 102), (94, 108), (160, 160), (172, 170), (184, 173), (300, 300)]),
    'english': clock([(0, 0), (150, 150), (183, 203), (195, 212), (216, 233), (285, 286), (298, 301), (330, 330)]),
    'count': clock([(0, 0), (280, 300), (296, 320), (319, 343), (400, 400), (700, 700)]),
    'writing': clock([(0, 0), (442, 442), (469, 469), (478, 473), (490, 478), (499, 486), (511, 494), (532, 515), (583, 566), (589, 576), (592, 591), (595, 606), (700, 711)]),
}
def element_of(beat, cid):
    if 'meaning' in cid or 'crt-diagram' in cid or 'crt-step' in cid: return None
    if any(k in cid for k in ('crt-bezel', 'crt-glow', 'crt-glare')): return 'crt-light'
    if any(k in cid for k in ('desktop', 'keyboard', 'screen-wakes')): return 'computer'
    if any(k in cid for k in ('book', 'dictionary', 'turning-page')): return 'book'
    if 'words' in cid: return 'words'
    if 'numbers' in cid: return 'count' if beat not in ('beat-01', 'beat-02') else 'numbers'
    if 'english' in cid: return 'english'
    if any(k in cid for k in ('card', 'pencil', 'writing')): return 'writing'
    if cid.endswith('-workshop'): return 'background'
    raise SystemExit('unassigned ' + cid)

ORDER = ['computer', 'crt-text', 'crt-light', 'book', 'words', 'numbers', 'english', 'count', 'arrow', 'writing']
groups = {k: [] for k in ORDER}
bg = None
for beat in src['root']['children']:
    for c in beat['children']:
        e = element_of(beat['id'], c['id'])
        if e is None: continue
        if e == 'background':
            if bg is None: bg = dict(c, id='workshop-still')
            continue
        groups[e].append({'id': e + '@' + beat['id'] + '#' + str(len(groups[e])), 'type': 'group', 'time': beat['time'], 'children': [c]})

CRT_PLANE = 'matrix3d(0.9521992626,0.12779969404,0,-0.00017076397876,0.40056765682,1.0531177432,0,0.00055286661972,0,0,1,0,-43.065863221,-241.67715457,0,1)'
crt_text = [{'id': 'crt-plane', 'type': 'group', 'box': [0, 0, 1, 1], 'style': {'transform': CRT_PLANE}, 'children': [
    {'id': 'crt-llm', 'type': 'image', 'asset': 'crt-llm', 'box': [899, 478, 90, 62],
     'tracks': {'revealRight': [[1.2, 0], [1.66, 1, 'linear']], 'opacity': [[1.2, 0.85], [1.75, 1]]}}]}]
ARROW = 'M512 505 C524 503 541 503 553 512 C563 521 566 537 563 551 C560 565 551 576 540 577 C529 578 519 568 518 555 C517 541 524 523 537 509 C548 497 565 470 575 445'
arrow = [{'id': 'curl-arrow', 'type': 'group', 'time': [9.6, 11.6], 'tracks': {'opacity': [[11.0, 1], [11.5, 0]]}, 'children': [
    {'id': 'curl-arrow-body', 'type': 'path', 'box': [0, 0, 1280, 720], 'path': {'d': ARROW, 'strokes': [
        {'color': '#000', 'width': 16, 'dx': 2, 'dy': 5, 'blur': 2.5, 'opacity': 0.35},
        {'color': '#2f7a63', 'width': 15, 'dy': 2.5},
        {'color': '#6cc0a2', 'width': 13},
        {'color': '#8ad6b8', 'width': 4, 'dy': -2, 'opacity': 0.7}]},
     'tracks': {'draw': [[9.6, 0], [9.8, 0.25, 'linear'], [9.933, 0.45, 'linear'], [10.067, 0.62, 'linear'], [10.2, 0.78, 'linear'], [10.4, 1.0, 'smooth']]}},
    {'id': 'curl-arrow-head', 'type': 'image', 'asset': 'arrow-head', 'box': [-15, -15, 30, 30], 'origin': [0.5, 0.5],
     'motionPath': {'d': ARROW, 'rotate': True},
     'tracks': {'pathProgress': [[9.6, 0], [9.8, 0.25, 'linear'], [9.933, 0.45, 'linear'], [10.067, 0.62, 'linear'], [10.2, 0.78, 'linear'], [10.4, 1.0, 'smooth']]}}]}]
groups['crt-text'] = crt_text
groups['arrow'] = arrow

children = [bg]
for e in ORDER:
    g = {'id': 'element-' + e, 'type': 'group', 'children': groups[e]}
    if e in CLOCKS: g['clock'] = CLOCKS[e]
    children.append(g)

assets = dict(src['assets'])
assets['crt-llm'] = {'src': 'assets/opening/muse/crt-llm.svg'}
assets['arrow-head'] = {'src': 'assets/opening/muse/arrow-head.svg'}
assets['sfx-meaning'] = {'src': 'assets/opening/assets/sfx-meaning.wav'}
assets['score-bed'] = {'src': 'assets/opening/muse-derived/score-bed-b001-005.wav', 'note': 'STAND-IN: the current cut soundtrack minus the fitted voice and sfx stems (music bed + residual). Replace with the original score stem when available.'}
used = set()
def walk(n):
    if 'asset' in n: used.add(n['asset'])
    for f in n.get('frames', []): used.add(f[1])
    for c in n.get('children', []): walk(c)
for c in children: walk(c)
# measured grade (cut = gain*src + offset per channel, 0-255 units), as an sRGB colour matrix
def gm(gR, oR, gG, oG, gB, oB):  # per-channel gain/offset (0-255 units) -> sRGB colour matrix
    return [gR, 0, 0, 0, round(oR / 255, 5), 0, gG, 0, 0, round(oG / 255, 5), 0, 0, gB, 0, round(oB / 255, 5), 0, 0, 0, 1, 0]
# measured on prop-free regions: the cut's grade changes at frame 250 (8.333 s), a seam in the current master
G1 = gm(0.9801, -15.8955, 0.9761, -13.1866, 0.9036, -10.2276)
G2 = gm(0.9884, -12.5406, 0.9849, -10.2812, 0.9366, -9.1222)
grade = {'keys': [[0, G1], [8.33, G1], [8.3333, G2, 'hold']]}
AUD = [  # measured against the cut's soundtrack by least squares (offset seconds, gain per channel)
    ('voice-01', 'voice-01', 0.0, 0.988), ('voice-02', 'voice-02', 5.3, 0.985), ('voice-03', 'voice-03', 9.366646, 0.979),
    ('voice-04', 'voice-04', 14.566646, 0.990), ('voice-05', 'voice-05', 16.666646, 0.970),
    ('sfx-words', 'sfx-words', 2.29975, 0.878), ('sfx-numbers', 'sfx-numbers', 2.966563, 0.959), ('sfx-english', 'sfx-english', 6.997375, 0.322),
    ('sfx-meaning-1', 'sfx-meaning', 4.933938, 0.591), ('sfx-meaning-2', 'sfx-meaning', 14.188313, 0.525),
    ('score-bed', 'score-bed', 0.0, 1.0)]
audio = []
import subprocess
for aid, asset, t0, g in AUD:
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(here / assets[asset]['src'])]))
    audio.append({'id': aid, 'asset': asset, 'time': [t0, round(t0 + dur, 6)], 'gain': g})
    used.add(asset)
# keep only the shared tracks and cues the nodes actually use
txt = json.dumps(children)
uses = {k for k in src['tracks'] if json.dumps({'use': k})[1:-1] in txt}
cue_used = {k for k in src['cues'] if json.dumps(k) in txt or any(json.dumps(k) in json.dumps(src['tracks'][u]) for u in uses)}
scene = {
    'format': 'muse-scene/2', 'fps': 30, 'size': [1280, 720], 'duration': 20.3, 'background': '#020409',
    'title': 'Section Zero - Beats 001-005 (0:00.000-0:20.300), faithful rebuild of the current cut',
    'beats': {'001': [0, 5.2667], '002': [5.2667, 9.3667], '003': [9.3667, 14.1], '004': [14.1, 16.2667], '005': [16.2667, 20.3]},
    'provenance': 'Props, poses and motion converted from ChatGPT 1D-Approved timeline.json (read as data); clocks measured against the review cut; crt-llm, curl-arrow authored by Muse to match the cut.',
    'grade': grade,
    'assets': {k: v for k, v in assets.items() if k in used},
    'cues': {k: v for k, v in src['cues'].items() if k in cue_used}, 'tracks': {k: v for k, v in src['tracks'].items() if k in uses}, 'audio': audio,
    'root': {'id': 'film', 'type': 'group', 'children': children},
}
out = here / 'section-zero-b001-005.json'
out.write_text(json.dumps(scene, indent=1))
print('wrote', out, len(scene['assets']), 'assets')
