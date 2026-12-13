#!/usr/bin/env python3
"""Unit 7 desc v1 (pattern of unit-06/make_desc_v1.py): panels_v1.json (locked balloons, proposed slots on the screen clock, staging
window of the old take) + what is on screen / moving: film panels read from our staging frames (groundtruth/v1/nocap) and node 'why'
fields of b066-071 (dump /tmp/u07/node_whys.txt); NEW VISUAL panels (Hadi 00:23, UNIT.md § 80% GATE) built by code (newvis_u07.py)
from our own frames/assets + intake geometry. One PROPOSED motion idea per beat (labelled, sourced; nothing proposed is in the video).
Keep-outs are panel fractions (x0,y0,x1,y1); balloon spots also avoid the occupancy mask of each panel's own picture."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(H, 'panels_v1.json'))); CL = json.load(open(os.path.join(H, 'clock_v1.json')))
NEWV = set(json.load(open(os.path.join(H, 'newvis_panels_v1.json'))))
K_MAP = [(0.05, 0.08, 0.86, 0.66)]                        # homes map: props + labels left, fan, axis words (B066/B067)
K_MAP3 = [(0.05, 0.25, 0.78, 0.80)]                       # tilted 3D homes map (B068/B068.1)
K_MAP3S = [(0.28, 0.12, 0.80, 0.62)]                      # P5 only: tilted floor + rising axis (compact)
K_TIER = [(0.28, 0.22, 0.95, 0.78)]                       # P8: three material planes + labels at right
K_O = [(0.13, 0.08, 0.38, 0.42), (0.20, 0.50, 0.84, 0.76), (0.74, 0.25, 0.98, 0.35), (0.67, 0.80, 0.87, 0.89)]   # our B064 frame: house arrow+label (+tip arrows), bundle + steps, houseboat, boatness
K_TIP = [(0.30, 0.10, 0.80, 1.0)]
K_C = [(0.10, 0.10, 0.90, 0.99)]                          # 13-direction star with family words
NV = 'NEW VISUAL (not yet in film; built by code from our own frames/assets + intake geometry, then comic-restyled): '
FT = lambda w: f'Film today ({w}): '
MOVES = {
 1: ("Film (built, b066): the camera arrives at the house tip; the local 2D homes map opens like the boats' map did: 13 cream rays from a glowing "
     "centre (12 intake homes + a seeded 13th), 'house' label fading, ceramic timber cabin and stone manor props with name labels; floor area / age "
     "axes draw on. Old take plays (\"…homes spread out…\" wording differs).", K_MAP),
 2: ("Film (built): axis words 'floor area' and 'age' settle at the ends of the thin grey axes on their spoken words; map holds still.", K_MAP),
 3: (NV + "B067. The timber cabin and the stone cottage (new ceramic, same glaze as the film's cabin/manor) sit together at the left; their two "
     "rays land almost on top of each other and glow warm, the other 11 dim (mirrors houseboat/cutter, B042-B043). " + FT('439.8-445.0 s') +
     "map carried over with cabin + manor, no glow, no cottage; old line \"Speed helped us tell boats apart…\".", K_MAP),
 4: (NV + "Held on the pair; the film's own '?' chip (b059-slot-question) pops beside 'age' on \"apart\". Nothing moves to answer yet. " +
     FT('440.0 s') + "the '?' chip is already in b066-071 at this spot.", K_MAP),
 5: (NV + "B068. The map tilts back (pitch 68°, yaw 17°, home_space.py local_geometry) into a see-through floor and a third axis rises straight "
     "up from the centre (mirrors the speed rise, B038), word 'material'. " + FT('445.0-447.6 s') + "flat map, no tilt, no third axis.", K_MAP3S),
 6: ("Film (built, b068): rays recolour by material on the spoken words wood / brick / stone (inks from home_space.py) and the three material "
     "labels appear at the right. Still flat (the third axis of P5 is not in the film yet).", K_MAP),
 7: (NV + "B068.1. The homes lift to their material height (wood +1 / brick 0 / stone -1 tier × 128 px): the cabin rises, the cottage drops, a "
     "white double arrow between them shows the split. " + FT('none') + "no B068.1 slot on staging.", K_MAP3),
 8: (NV + "Same-material homes point together: three faint tinted planes (wood / brick / stone), 13 arrows at the local origin grouped by "
     "material (13-arrow rule). " + FT('none') + "no slot.", K_TIER),
 9: (NV + "B071. Camera pulls back to the shared origin (our B064 framing): the 13 home shafts draw together into the one thick house arrow "
     "(faint dashed in-between copies show the converge). " + FT('448.7-454.7 s') + "black + caption only.", K_O),
 10: (NV + "B076 s1. Back near the house tip: the cluster keeps three small material sub-bundles (wood / brick / stone) around the thick arrow, "
      "each with a faint tinted haze: the differences don't vanish. " + FT('485.3-492.0 s') + "void.", K_TIP),
 11: (NV + "B076 s2. Each material leaves a small step off the house tip; copies slide back to the common origin (like the B063 step copy) "
      "and land as short wood / brick / stone directions. " + FT('void') + "", K_O),
 12: (NV + "B073 s1-2, composed on our B064 frame (unit-06 p19_film.jpg): the boat bundle stays in view nearly flat to the right; the houseboat's "
      "small dashed step brightens (soft glow both ends, small arrowhead) pointing up toward house. No re-zoom into boat space (Hadi 00:21 flip). " + FT('462.4-469.2 s') + "void at B073's old slot.", K_O),
 13: (NV + "B073 s3. Three more small dashed steps branch from the bundle's tips: cutter → 'patrol' (blue, up), 'sport' (pink, down), "
      "'transport' (green). " + FT('void') + "", K_O),
 14: (NV + "B075.1. Soft haze gathers each purpose group of tips (patrol / home / sport / transport, purpose_return.py groups): inside one "
      "category, small steps sort things into kinds. " + FT('479.8-485.3 s') + "void.", K_O),
 15: (NV + "B072. Both clusters in one shot: the house arrow with its material steps and the boat bundle with its purpose steps; dashed traces "
      "run back to the one glowing origin, which brightens. " + FT('454.7-462.4 s') + "only 'house'/'boatness' labels on black.", K_O),
 16: (NV + "B078. Camera re-frames on the origin as a 13-direction star; 'size', 'age', 'speed' arrive with a glow, each its own direction "
      "(13 labelled: boat, house, floor area, age, size, speed, wood, brick, stone, patrol, sport, transport, home). " + FT('498.6-504.9 s') + "void.", K_C),
 17: (NV + "B081 s1-2. Directions start to regroup: wood and stone swing together (dashed ghosts where they were) inside a green haze, word "
      "'nature'. " + FT('525.1-530.9 s') + "void.", K_C),
 18: (NV + "B081 s3-4. Boat / house / brick gather under 'things people make'; size / age / speed under 'how we describe'. " + FT('void') + "", K_C),
 19: (NV + "B082. Patrol / sport / transport gather under 'things people do': four families. " + FT('530.9-536.5 s') + "void.", K_C),
 20: (NV + "B079. Family words fade; the 13 labelled directions hold as our concept space, with many faint ghost arrows between them: room for "
      "many more (the sphere opens next unit). " + FT('504.9-512.2 s') + "void.", K_C),
}
SRC_W = 'HADI_WALKTHROUGH_20261211-1352.md'; SRC_A = 'HADI_ARC_20261211-1635.md ARC-9'; SRC_H = 'assets-intake/computer/home_space.py'
SRC_PR = 'assets-intake/computer/purpose_return.py'
PROPOSED = {
 'B066': ("Keep one continuous camera from B065's fly-in so the map opens out of the house tip (no cut).", SRC_W + ' §14; unit-06 B065 NEW VISUAL'),
 'B067': ("Glow the two rays on \"close together\" and pop the '?' on \"apart\", exactly mirroring the houseboat/cutter pair (B042-B043).", 'TRANSCRIPT_LOCKED.md visual note B067; context/B042.md'),
 'B068': ("Third axis rises on \"third number\"; the map tilts while it rises (one smooth move, like the speed rise at B038).", 'TRANSCRIPT_LOCKED.md B068; ' + SRC_H + ' local_geometry'),
 'B068.1': ("Homes lift/drop to their tier on \"pull apart\"; same-material arrows tighten into three bundles on \"point together\".", 'Hadi 00:42 (split and regroup); ' + SRC_H),
 'B071': ("One pull-back: the 13 shafts converge as the camera retreats, ending on our B064 framing (shared with B072).", 'TRANSCRIPT_LOCKED.md B071; ' + SRC_W + ' §14'),
 'B076': ("Material steps copy back to the origin exactly as the B063 step copy did (same slide, same timing): the viewer recognises the move.", 'TRANSCRIPT_LOCKED.md B076 visual note; unit-06 B063 NEW VISUAL'),
 'B073': ("Stay at the origin framing; the purpose steps draw on their words (house, patrol, sport, transport) without zooming into the boat map.", 'Hadi 00:21 flip; ' + SRC_PR),
 'B075.1': ("Halos pulse once per group on \"kinds\"; nothing else moves.", SRC_PR + ' groups'),
 'B072': ("Both traces run back to the origin together and it flashes once on \"one origin\".", 'TRANSCRIPT_LOCKED.md B072'),
 'B078': ("Size / age / speed fly in from the homes and boats maps they came from (callback), then settle in the star.", SRC_A),
 'B081': ("Family words write on in narration order; arrows swing (not jump) into their families with dashed ghosts.", 'TRANSCRIPT_LOCKED.md B081; ChatGPT family lines (vA5)'),
 'B082': ("Patrol / sport / transport gather last; brief hold on all four families.", 'TRANSCRIPT_LOCKED.md B082'),
 'B079': ("Family words fade; ghost arrows fade in between the 13 on \"room for many more\" (sets up Unit 8's sphere without showing it).", 'Hadi 00:49 (keep "room for many more"); unit-08/UNIT8_UNDERSTANDING.md'),
}
def content_box(n, pad=0.02):
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(os.path.join(H, 'groundtruth/v1/nocap_p', f'p{n:02d}.jpg')).convert('L'), float)
    m = np.zeros_like(a); m[:, :-1] = np.abs(np.diff(a, axis=1)); m[:-1, :] = np.maximum(m[:-1, :], np.abs(np.diff(a, axis=0)))
    ys, xs = np.where(m > 34); h, w = a.shape
    return [(round(max(0, xs.min() / w - pad), 3), round(max(0, ys.min() / h - pad), 3), round(min(1, xs.max() / w + pad), 3), round(min(1, ys.max() / h + pad), 3))]
beats = {}
for p in P:
    p['moves'], p['keepout'] = MOVES[p['panel']]
    if p['keepout'] is K_C: p['keepout'] = content_box(p['panel'])   # star panels: keep-out = the star's own drawn extent (+2%), not a blanket box
    p['img'] = f"p{p['panel']:02d}.jpg"
    if p['panel'] in NEWV: p['status'] = 'new visual'
    b = beats.setdefault(p['beat'], {'t0': p['t0'], 't1': p['t1'], 'text': [], 'status': p['status']})
    b['t1'] = p['t1']; b['text'] += p['balloons']; b['audio_owed'] = True
for b, v in beats.items():
    v['text'] = ' '.join(v['text']); v['proposed'], v['proposed_src'] = PROPOSED[b]
    v['proposed_slot'] = CL[b]['slot']; v['stg_win'] = CL[b]['stg_win']; v['win'] = CL[b]['slot']
D = {'unit': 'unit-07', 'version': 'v1', 'clock_note': 'Screen seconds. Locked order has no staging slots yet: proposed slots back to back from 433.12 s at 5.0 syl/s; stg_win = window of the old (pre-lock) take on staging.', 'panels': P, 'beats': beats}
json.dump(D, open(os.path.join(H, 'desc_v1.json'), 'w'), indent=1, ensure_ascii=False)
print(len(P), 'panels', len(beats), 'beats', 'new visual', sorted(NEWV))
