# Authoring aid: the soft layer (plan/SOFT.md). Run last, after round3_act1/2/3.py. It sets the film's look in one place:
# light, colour, motes, type and motion timing, each with its reason, so the acts keep their choreography and the whole film
# moves from a hard night look to a soft dusk. Every value it writes is a JSON field with a "why".
import json, re
ROOT = '/home/claude/q4/wt/'
W = json.load(open(ROOT + 'units/world.json'))

W['why'] = ("The whole film happens in one city at blue hour, seen by one camera. West (left) is the past, east (right) is the present; "
            "the token stream flows west to east. The look is soft (plan/SOFT.md): lifted shadows, warm light, round motes, slow settling motion.")
W['sky'] = {"top": "#1b2140", "horizon": "#6a5a78", "glow": "#d9926e", "glowDir": [-1, 0.04, -0.25],
            "why": "blue hour: an indigo sky over a mauve horizon, and the last warm afterglow low in the west, where the past is; nothing in it is black"}
W['fog']['color'] = "#4b4866"
def scale_track(v, k):
    if isinstance(v, list): return [[e[0], round(e[1]*k, 6)] + e[2:] for e in v]
    return round(v*k, 6)
W['fog']['density'] = scale_track(W['fog']['density'], 0.72)
W['fog']['soft_why'] = "the haze is 28% thinner than the night look's: a light fog colour needs less density to soften the distance, and the far districts must still read"
W['fog']['why'] = "distance haze in the horizon's mauve: far blocks soften into the sky instead of ending in a hard dark line"
W['ground'] = {"color": "#1b1d2b", "why": "a dark slate street, lifted like the walls, so the ground never reads as a black hole"}
W['bloom'] = {"strength": 0.55, "radius": 0.8, "threshold": 0.45,
              "why": "a wide, low glow only around real lights (windows, motes): light spreads into the air the way it does at dusk, and nothing flares to white"}
W['grade'] = {"knee": 0.55, "lift": "#17141f", "warm": [1.04, 1.0, 0.94], "vignette": 0.16,
              "why": "the soft grade over every frame: highlights roll off before white (knee 0.55), the darkest value is lifted to a warm grey-violet "
                     "(about 9%), a slight warmth, and a gentle vignette that keeps the eye in the middle of the frame"}
C = W['city']
C['wall'], C['roof'] = "#272b42", "#20233a"
C['wall_why'] = "slate-blue walls lifted out of black, so buildings have form and the lit windows sit in a surface, not in a void"
C['windows']['color'], C['windows']['cold'] = "#f6cd93", "#a4b8de"
C['windows']['color_why'] = "honey, not orange: warm rooms with people in them"
C['windows']['cold_why'] = "the industrial past keeps its electric blue, muted so it reads as memory, not a warning"
L = C['lights']; L['color'], L['hot'] = "#93a6cf", "#e2e8f5"
L['color_why'] = "the electric grid stays the one cool light in the street, softened toward lavender-grey"

AMBER, AMBER_HOT = "#e8ad63", "#f7dcae"
CREAM, CREAM_HOT = "#ead2a6", "#f6e9cf"
for p in W['populations']:
    warm = p.get('color') in ('#f2a64a',)
    if warm: p['color'], p['hot'] = AMBER, AMBER_HOT
    else: p['color'], p['hot'] = CREAM, CREAM_HOT
    if p.get('tint') == '#d9bd8c': p['tint'], p['tintHot'] = CREAM, CREAM_HOT
    p['core'], p['soft'] = 0.3, 0.8
    p['streak'] = round(p.get('streak', 0.08)*0.3, 3); p['maxStreak'] = min(p.get('maxStreak', 4), 2)
    p['look_why'] = ("soft motes: round, honey or cream, with only a faint warm centre (core 0.3) and a wide edge (soft 0.8); "
                     "a short trail only when one moves fast, so a token reads as a small piece of something, not a spark")
    if 'flock' in p:
        p['flock']['speed'] = [6, 9]; p['flock']['turn'] = 1.4
        p['flock']['why'] = (p['flock']['why'].replace('speed 10-15 m/s; turn rate at most 2.2 rad/s', 'speed 6-9 m/s; turn rate at most 1.4 rad/s (soft: slow, wide turns)'))
SOFT_PLATE = {'hero_facade': 'stone', 'facade_2017': 'stone', 'window_frame': 'stone', 'window_frame_shop': 'stone', 'room_search': 'room', 'room_voice': 'room',
              'room_document': 'room', 'room_language': 'room', 'room_2017': 'room', 'room_2017_sharp': 'room'}
for p in W['plates']:
    if p['asset'] in SOFT_PLATE:
        p['asset'] = p['asset'] + '_soft'
        p['soft_why'] = ("graded into the dusk palette by tools/author/soft_plates.py (%s rule): " % SOFT_PLATE[p['asset'][:-5]] +
                         ("the stone loses its navy cast and lifts to the street's wall tone" if SOFT_PLATE[p['asset'][:-5]] == 'stone'
                          else "the lamp-lit room keeps its colour and its blacks lift to a warm plum, a warm place seen from the street"))
json.dump(W, open(ROOT + 'units/world.json', 'w'), indent=1)

# backings: the same quiet zone behind text, in the dusk's own dark (violet-grey, not blue-black), with a wider feather
def soft_backing(o):
    if isinstance(o, dict):
        if o.get('type') == 'rect' and o.get('fill') == '#f2a64a':
            o['fill'] = '#e9bb7f'; o['fill_why'] = 'a word tile in soft honey, like a glazed clay tile, with dark brown type'
        if 'backing' in o:
            b = o['backing']
            if isinstance(b, str) or isinstance(b, dict):
                bd = {"fill": b} if isinstance(b, str) else dict(b)
                m = re.match(r'rgba\((\d+),(\d+),(\d+),([\d.]+)\)', str(bd.get('fill', 'rgba(6,8,14,0.7)')).replace(' ', ''))
                a = float(m.group(4)) if m else 0.7
                bd['fill'] = "rgba(22,18,30,%.2f)" % min(0.8, a + 0.04)
                bd['feather'] = round(bd.get('feather', 30)*1.35, 1)
                o['backing'] = bd
        for v in o.values(): soft_backing(v)
    elif isinstance(o, list):
        for v in o: soft_backing(v)
for u in ['a1', 'a2', 'a3', 'a4']:
    f = ROOT + 'units/%s.json' % u
    try: d = json.load(open(f))
    except FileNotFoundError: continue
    soft_backing(d); json.dump(d, open(f, 'w'), indent=1, ensure_ascii=False)

# type and motion
WORD_TIERS = ['title', 'titleL', 'titleAmberL', 'must', 'mustL', 'amber', 'amberL', 'cold', 'amberS', 'tile', 'tileC']
for vf in ['scratch.video.json', 'video.json']:
    v = json.load(open(ROOT + vf)); T = v['style']['type']
    fams = {(f['family'], f['weight']) for f in v['fonts']}
    for w, fn in [(500, 'Lora-Medium.ttf'), (600, 'Lora-SemiBold.ttf')]:
        if ('Lora', w) not in fams: v['fonts'].append({"family": "Lora", "weight": w, "src": "assets/fonts/" + fn})
    for k, st in T.items():
        if k in WORD_TIERS:
            st['family'] = 'Lora'; st['weight'] = 600
            st['size'] = max(st.get('size', 68), 70)
            st['soft_why'] = "words people say or write are set in a warm serif (Lora), as the series sets its words in printed serif; 70 px keeps the line height over 7% of the frame"
        if k.startswith('source'):
            st['color'] = '#ffd9a0' if 'Amber' in k else '#c9c3d4'
        if k in ('amber', 'amberL', 'titleAmberL', 'sourceAmberL', 'amberS', 'number'):
            st['color'] = '#f7d29b'
        if k in ('title', 'titleL', 'must', 'mustL', 'cold'):
            st['color'] = '#f6ead6' if k != 'cold' else '#b9c9ea'
        if k in ('tile', 'tileC'): st['color'] = '#3a2412'
        if 'shadow' in st: st['shadow'] = ["rgba(16,12,24,0.65)", 30, 2]
        st['reveal'] = 0.6; st['rise'] = 0.12
    v['assets']['window_frame_shop'] = {"src": "assets/world/window_frame_shop.png", "why": "act 2's one-pane shop window frame (tools/author/shop_frame.py)"}
    for k in SOFT_PLATE:
        if k in v['assets']:
            src = v['assets'][k]['src']; stem, ext = src.rsplit('.', 1)
            v['assets'][k + '_soft'] = {"src": stem + '_soft.' + ext}
    M = v['style']['motion']
    M['dur'] = {"quick": 0.5, "std": 0.9, "slow": 1.8}
    M['presets']['rise'] = {"opacity": 0, "y": 14, "blur": 4}
    M['soft_why'] = "soft timing: every duration about 25% longer and entrances rise only 14 px, so words and objects arrive like a thought, not a slide change"
    v['style']['soft'] = {"doc": "plan/SOFT.md", "why": "Hadi (Dec 14): the cuts read sharp; the series is soft. Light, colour, motes, type and timing are set in one place: tools/author/round3_soft.py writes them with their reasons."}
    json.dump(v, open(ROOT + vf, 'w'), indent=1, ensure_ascii=False)
print('soft layer applied')
