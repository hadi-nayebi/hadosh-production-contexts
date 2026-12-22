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
W['ground'] = {"color": "#1b1d2b", "why": "a dark slate street, lifted like the walls, so the ground never reads as a black hole",
  "poolColor": "#2a3350", "pool": 1.6, "poolRadius": 5.5,
  "pool_why": "round 10 (r9 review B3: the lamp rows read as rails over a flat void): each street light throws a soft pool on the road below it, so the rows read as lamps lighting a street; the pools rise and fall with the lamps' own gain",
  "poolColor_why": "the pools are the lamps' cool lavender-grey, much dimmer than the lamp itself, as light on asphalt is; radius 5.5 m, about a lamp's height"}
W['bloom'] = {"strength": [[0, 0.55], ["@begin.seventeen", 0.55], ["@begin.Need:end", 0.1, "inout"], ["@named:end", 0.1], ["@named:end+0.6", 0.25, "inout"], ["@named:end+4.3", 0.55, "hold"]], "radius": 0.8, "threshold": 0.45,
              "why": "a wide, low glow only around real lights (windows, motes): light spreads into the air the way it does at dusk, and nothing flares to white. "
                     "Round 7: inside the 2017 room the lit paper fills most of the frame and is a surface, not a light, so the glow eases down to 0.1 as the camera comes in "
                     "(at 0.55 the page flared to white and the ink lost its contrast), to 0.25 while the lit page is seen from the street through the glass "
                     "(at 0.55 the window read as a white lightbox behind 'ChatGPT'), and back to 0.55 at the cut to the river"}
W['grade'] = {"knee": 0.55, "lift": "#17141f", "warm": [1.04, 1.0, 0.94],
              "vignette": [[0, 0.16], ["@minds:end+0.85", 0.36, "hold"], ["@begin.trail", 0.16, "sine"], ["@along:end+0.75", 0.28, "hold"], ["@question.how", 0.16, "sine"]],
              "exposure": [[0, 1], ["@minds.power#2:end+0.3", 1], ["@minds:end+0.85", 0.6, "sine"], ["@minds:end+0.851", 1.29, "hold"], ["@begin.motion:end", 1, "sine"], ["@along:end+0.75", 0.98, "hold"], ["@question.how", 1, "sine"]],
              "exposure_why": "round 18 (r17 review N5: the river shot now ends brighter than the sky, 76.5 to 68.1 at the cut, -11%; the round 11 dip of the sky to 0.84 now made it worse): the sky opens at 0.98, so the step is about 5%; round 15 (r14 review B2: brightness still dropped 20% across the cut, 83 to 67 on the r15 stills at 71.55 and 71.70 s): the street opens at 1.35 and settles to 1 over 'How did it begin?', so the step is under 10%; round 12 (r11 review B2: the wide frame over the honey city ends 26% brighter than the 2026 street it cuts to, 91.6 against 68): it dims to 0.6 linear gain (about 20% on screen) over the last 0.55 s, after both captions have left, so the cut lands within about 7%, and the street opens at full exposure; round 11 (r10 review B4; r11 stills: the sky shot opened 15% brighter than the river shot it cuts from, 74 against 64.5, and a deeper vignette moved it by 1%): the sky shot opens at 0.84 linear gain (about 7% darker on screen) and comes up to the film's own exposure as the camera comes in to the token",
              "vignette_why": ("round 11 (r10 review B4: the cut into the last sky rose 15% in brightness): 0.28 at that cut, easing back as the camera comes in; "
                               "0.16 everywhere but the start of act 3 (round 7, review B4: no act change may jump in brightness by more than 10%): "
                               "act 3 opens facing the sunset end of the avenue, so a quarter of its first frame is the brightest sky of the film "
                               "(mean 78 against act 2's last frame, 69); a deeper vignette at the cut holds that sky down, and it eases back "
                               "to the film's own by 'the trail', as the camera comes down out of the sky"),
              "why": "the soft grade over every frame: highlights roll off before white (knee 0.55), the darkest value is lifted to a warm grey-violet "
                     "(about 9%), a slight warmth, and a gentle vignette that keeps the eye in the middle of the frame"}
C = W['city']
C['wall'], C['roof'] = "#272b42", "#20233a"
C['wall_why'] = "slate-blue walls lifted out of black, so buildings have form and the lit windows sit in a surface, not in a void"
C['windows']['color'], C['windows']['cold'] = "#f6cd93", "#a4b8de"
C['windows']['color_why'] = "honey, not orange: warm rooms with people in them"
C['windows']['cold_why'] = "the industrial past keeps its electric blue, muted so it reads as memory, not a warning"
L = C['lights']; L['color'], L['hot'] = "#93a6cf", "#b6c4e4"
L['color_why'] = "the electric grid stays the one cool light in the street, softened toward lavender-grey; round 8 (r7 review B3: rows of lamps read as laser-bright white-blue lanes) the hot centre is a muted blue, not near-white"

AMBER, AMBER_HOT = "#e8ad63", "#f7dcae"
CREAM, CREAM_HOT = "#ead2a6", "#f6e9cf"
for p in W['populations']:
    warm = p.get('color') in ('#f2a64a',)
    if p.get('color') == '#b9c9ea': p['color'], p['hot'] = '#a9bce2', '#d6e0f3'   # round 16: the electron stream keeps the cold colour of electricity (the 'cold' text tier), softened like the lamps
    elif warm: p['color'], p['hot'] = AMBER, AMBER_HOT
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
              'room_document': 'room', 'room_language': 'room', 'room_2017': 'room', 'room_2017_sharp': 'room',
              'room_search_row': 'room', 'room_voice_row': 'room', 'room_document_row': 'room', 'room_language_row': 'room',
              'room_2017_blank': 'room', 'page_2017': 'room', 'title_2017': 'room', 'wall_2017_l': 'room', 'wall_2017_r': 'room', 'ceil_2017': 'room'}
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
    T['hand'] = {"family": "Lora", "weight": 500, "size": 54, "color": "#efd9ae", "align": "center", "shadow": ["rgba(16,12,24,0.65)", 22, 2], "reveal": 0, "rise": 0,
                 "why": "round 16, beat 7: lines of people's writing (a letter, a recipe, the news): the cream of people's text, printed serif at 54 px when nearest, shrinking with distance as they rise; marked texture where used"}
    v['assets']['window_frame_shop'] = {"src": "assets/world/window_frame_shop.png", "why": "act 2's one-pane shop window frame (tools/author/shop_frame.py)"}
    v['assets']['smoke_plume'] = {"src": "assets/world/smoke_plume.png", "why": "round 19: a power station's smoke plume, drawn in code (tools/assets/smoke_plume.py)"}
    v['assets']['cloud_amber'] = {"src": "assets/world/cloud_amber.png", "why": "round 19: the token cloud's body, a volumetric cumulus rendered in Blender (tools/blender/token_cloud.py amber)"}
    v['assets']['cloud_cream'] = {"src": "assets/world/cloud_cream.png", "why": "round 19: people's text, counted: the same cumulus in cream (tools/blender/token_cloud.py cream)"}
    v['assets']['glow_cold'] = {"src": "assets/world/glow_cold.png", "why": "a soft cold-blue glow, drawn in code (round 7): a horizontal band that is brightest on the district skyline and fades upward (exponential, 16% of its height) and toward both ends; a band, not a disc, so it reads as lit haze and not as an object in the sky"}
    R17 = {"room_2017_blank": ("webp", "the 2017 desk with its front sheet blank and lit 1.3x by the lamp (tools/author/room2017_pages.py, round 7)"),
           "page_2017": ("webp", "one blank page of the 2017 paper, cut from the same render: it lifts off the stack when the next idea begins (round 7)"),
           "title_2017": ("webp", "the paper's first page (title, authors, abstract) as a page of its own, so it can be turned (round 7)"),
           "wall_2017_l": ("png", "the 2017 room's left wall: the render's own darks, lighter toward the lamp at the back"),
           "wall_2017_r": ("png", "the 2017 room's right wall (mirror of the left)"),
           "ceil_2017": ("png", "the 2017 room's ceiling"),
           "roof_2017": ("png", "the roof over the 2017 room, in the city's roof colour, so the room cannot be seen from above")}
    for k, (ext, why) in R17.items(): v['assets'][k] = {"src": "assets/world/%s.%s" % (k, ext), "why": why}
    # ink: words written on the 2017 paper's pages (round 7). The page is lamp-lit paper, so the type is dark and has no shadow (a dark
    # halo on paper reads as a smudge); the model's words keep the token colour family as a deep amber ink (#7a3500, 4.5:1 or more on the page)
    for k, b0 in (('ink', 'must'), ('inkL', 'mustL')):
        st = {kk: vv for kk, vv in T[b0].items() if kk not in ('shadow', 'why')}; st['color'] = '#2a2118'
        st['why'] = "ink on the 2017 paper's pages: Lora 600, 70 px (the must-read size), dark brown, no shadow"; T[k] = st
    T['inkS'] = {"family": "Plex Sans", "weight": 500, "size": 50, "color": "#4a3a28", "align": "center", "reveal": 0.6, "rise": 0.12,
                 "why": "secondary text on the 2017 paper's pages: 50 px (48 minimum), grey-brown ink, no shadow"}
    for r in ('search', 'voice', 'document', 'language'):
        v['assets']['room_%s_row' % r] = {"src": "assets/world/room_%s_row.webp" % r, "why": "the middle 6.2 of 8.4 m of room_%s, so act 2's four shops stand side by side (round 7)" % r}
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

# ---------------- round 19 review (B4 1:22.57 and B7 2:14.0): no step changes left over from the old cuts ----------------
# The acts' cuts are gone (one continuous camera), but the looks that hid them still stepped in one frame at the old cut times: at 1:22.55
# the haze jumped to 19 times its density, the exposure dipped to 0.6 and flashed to 1.29, the vignette and the softening stepped and the
# act 3 river switched on (the review read it as a hard cut); at 2:13.97 the exposure and vignette stepped again and the lit 'jobs' windows
# went off in one frame. Each is now either removed (it existed only to hide a cut) or eased over at least 1.2 s.
import sys as _sys
_sys.path.insert(0, ROOT + 'tools/author'); import camsim as _cs
W = json.load(open(ROOT + 'units/world.json'))
_R = lambda x: _cs.resolve(x) if isinstance(x, str) else x
_C3, _C4 = _R("@minds:end+0.85"), _R("@along:end+0.75")
def _near(k, t, w=0.05): return abs(_R(k[0]) - t) < w
W['fog']['density'] = [k for k in W['fog']['density'] if not _near(k, _C3)]
W['fog']['density_r19_why'] = "round 19 review B4: the haze no longer thickens at 1:22.55 (it hid a cut that no longer exists); it goes from the wide's thin haze to the street's on the way down"
g = W['grade']
g['vignette'] = [k for k in g['vignette'] if not (_C3 - 0.1 < _R(k[0]) < _C3 + 2.0 or _C4 - 0.1 < _R(k[0]) < _C4 + 2.3)]
g['exposure'] = [k for k in g['exposure'] if not (_C3 - 0.6 < _R(k[0]) < _C3 + 1.3 or _C4 - 0.1 < _R(k[0]) < _C4 + 2.3)]
g['r19_why'] = "round 19 review B4/B7: the exposure dip-and-flash and the vignette pulse at the old cuts (1:22.55, 2:13.97) are removed: with no cut there is nothing to hide"
# (the softening's step at 1:22.55 is eased where it is written, tools/author/round14_city.py, round 19 review B4)
bl = W['bloom']['strength']
for i, k in enumerate(bl):
    if len(k) > 2 and k[2] == 'hold':
        t = _R(k[0]); bl[i] = [round(t, 3), k[1], "inout"]; bl.insert(i, [round(t - 1.2, 3), bl[i - 1][1]]); break
W['bloom']['r19_why'] = "round 19 review: the bloom rises over 1.2 s at 2:00 instead of in one frame"
for p in W['populations']:
    if p['id'] == 'river':
        p['gain'] = [k for k in p['gain'] if not (len(k) > 2 and k[2] == 'hold')]
        for k in p['gain']:
            if k[0] == "@begin.motion:end": k[2] = "inout"
        p['gain_r19_why'] = "round 19 review B4: the river fades in from 1:22.55 to its street level (0.4) by the end of 'How did it begin?' (it switched on at 0.85 in one frame at the old cut)"
    if p['id'] == 'jobs':
        p['gain'] = [k for k in p['gain'] if _R(k[0]) < _C4] + [["@along:end+2.75", 0.55, "inout"]]
        p['gain_r19_why'] = "round 19 review B7 (2:14.0: the lit windows went off in one frame, timed for a cut that no longer exists): they stay lit as the camera rises to the cloud, easing to 0.55 over 2 s; the city keeps working"
for p in W['populations']:
    if p['id'] in ('era_old', 'era_new'):
        p["gain"] = [k for k in p["gain"] if _R(k[0]) < _C3 - 0.9] + [["@minds:end", 0.9], ["@minds:end+1.8", 0, "inout"]]
        p['gain_r19_why'] = "round 19 review: the two eras' lit districts went off in one frame at 1:22.5 (timed for the old cut); they fade over 1.8 s as the camera leaves the wide"
    if p['id'] == 'electron':
        p['gain'] = [k for k in p['gain'] if _R(k[0]) <= _R("@minds:end")] + [["@minds:end+2.3", 0.0, "inout"]]   # round 19 second review N2 (1:23.5-1:25: at 0.3 the current still read at full brightness during the turn back to 2017, beside the river): it fades out with the eras, by 84.0 s, so one stream (the river of years) leads back to 2017
        p['gain_r19_why'] = ("round 19 review B6 (1:59-2:05: the token thread from the 2017 window came down through the white current on the avenue's wire, and "
                             "the river's far lanes met it at the right edge): the current's part of the story ends with the wide of both eras, so it fades from "
                             "the wires on the way back to 2017 (gone as the room is reached); the river of act 3 and 4 is then the only stream on the avenue")
json.dump(W, open(ROOT + 'units/world.json', 'w'), indent=1)
print('round 19: steps at the old cuts removed')
