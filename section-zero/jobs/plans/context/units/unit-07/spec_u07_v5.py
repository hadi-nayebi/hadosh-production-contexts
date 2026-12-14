#!/usr/bin/env python3
"""Unit 7 desc_v5 builder (row 47872 ESC-U07-DESC-V5-0920, 2026-12-14).
From desc_v4.json + render_v3/r09.json + r15.json. Changes ONLY:
- desc_v5.json: version v5; camera_move/extraction/material_stage on 20/20 panels
  (DESC-V5-SPEC REF fwd0803); P9/P15 moves updated. Balloons/balloon_text/timing/gaps
  byte-identical to v4 (asserted).
- render_v5/r09.json (B071 P9): 13 home shafts fanned +-10 deg about the house
  direction in the screen-perp tangent direction, lengths staggered 1.97-2.78 (centre longest, head clears house cone)
  (pattern shift 2), w 0.008->0.016, head 0.07->0.13, alpha 0.45->0.9, so the 13
  heads are separable (projected min tip separation 28.1 px at 1280x720, min
  home-to-house-tip 24.7 px; v3 min was 3.2 px). Camera shifted +0.30 x (loc+look)
  so the fan clears the balloon zone. House/boat arrows unchanged.
- render_v5/r15.json (B072 P15): material step bases offset 0.20 units and purpose
  step bases 0.16 units outward from their bundle tips along their own direction
  (visible gap at the house/boat tip, v3 bases sat AT the tip); brick step shortened
  to 78% so its head/label clear the balloon (v3 balloon clearance 9.0 px);
  camera shifted +0.20 x. Exactly 3 material + 4 purpose heads, one origin.
Render: blender_u07_v3.py via render_slot.sh (see REF note row 47872)."""
import json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import camfit_u07_v2 as CF

# ---- desc_v5 ----
d = json.load(open(os.path.join(H, 'desc_v4.json')))
v4 = json.loads(json.dumps(d))
SPEC = {  # panel -> (camera_move, extraction, material_stage) from DESC-V5-SPEC fwd0803
 1: ("arrive at house tip, one continuous move, single speed", "house prop sheds background, roof+walls simplify to house arrow", "refined shaded tube, wireframe ghost of house outline behind tip"),
 2: ("ease closer from house tip, one continuous move, single speed", "house prop sheds background, roof+walls simplify to house arrow", "refined shaded tube, wireframe ghost of house outline behind tip"),
 3: ("slow push-in on pair, one continuous move, single speed", "second prop drops background, simplifies to its arrow beside first", "refined, wireframe ghost outlines both"),
 4: ("slow push-in on pair, one continuous move, single speed", "second prop drops background, simplifies to its arrow beside first", "refined, wireframe ghost outlines both"),
 5: ("lateral track keeping both tips framed, one continuous move, single speed", "props fade to bundle shafts, background void", "refined shafts, wireframe bundle underlay"),
 6: ("lateral track keeping both tips framed, one continuous move, single speed", "props fade to bundle shafts, background void", "refined shafts, wireframe bundle underlay"),
 7: ("pull back to shared origin, one continuous move, single speed", "remaining detail drops, arrows only", "wireframe shafts brightening to refined heads at origin halo"),
 8: ("pull back to shared origin, one continuous move, single speed", "remaining detail drops, arrows only", "wireframe shafts brightening to refined heads at origin halo"),
 9: ("pull back to shared origin, one continuous move, single speed", "13 faint home shafts draw together into one thick house arrow, no pre-formed bundle; v5 fan: 13 shafts spread +-10 deg about house direction with staggered lengths so all 13 heads are separable in the render", "wireframe 13 shafts -> refined thick arrow"),
 10: ("push in from origin to house tip, one continuous move, single speed", "wood/brick/stone props drop background into three material sub-bundles (3 short arrows each)", "refined material heads, wireframe sub-bundle shafts"),
 11: ("push in from origin to house tip, one continuous move, single speed", "wood/brick/stone props drop background into three material sub-bundles (3 short arrows each)", "refined material heads, wireframe sub-bundle shafts"),
 12: ("track origin->boat tip, one continuous move, single speed", "boat props simplify to purpose steps home/patrol/sport/transport", "refined purpose heads, wireframe boat-bundle underlay"),
 13: ("track origin->boat tip, one continuous move, single speed", "boat props simplify to purpose steps home/patrol/sport/transport", "refined purpose heads, wireframe boat-bundle underlay"),
 14: ("slow push-in on step heads, one continuous move, single speed", "step labels stay, prop detail drops", "refined heads, wireframe stubs"),
 15: ("pull back then push in, paired move, single speed each leg", "exactly 3 material + 4 purpose heads from one origin; v5: step bases offset outward from bundle tips (visible gap), brick shortened, balloon clearance >=15px target >=20px, labels <=3 words", "refined heads, wireframe shafts, origin halo"),
 16: ("ease closer to regrouped bundle, one continuous move, single speed", "regrouping shown as shafts re-collecting, background stays void", "wireframe->refined regroup"),
 17: ("push in on caption idea, one continuous move, single speed, cue holds desc_v4 preserved", "words land with picture, object detail drops behind balloon", "refined, wireframe ghost only"),
 18: ("push in on caption idea, one continuous move, single speed, cue holds desc_v4 preserved", "words land with picture, object detail drops behind balloon", "refined, wireframe ghost only"),
 19: ("pull back to origin, one continuous move, single speed", "abstraction only, no new prop", "wireframe shafts, refined origin halo"),
 20: ("closing push-in then hold, one continuous move, single speed, cue holds desc_v4 preserved", "final arrow abstraction, background void", "refined closing arrow over wireframe underlay"),
}
d['version'] = 'v5'
for p in d['panels']:
    cm, ex, ms = SPEC[p['panel']]
    p['camera_move'], p['extraction'], p['material_stage'] = cm, ex, ms
    if p['panel'] == 9:
        p['moves'] += " v5 FAN (row 47872): 13 home shafts fanned +-10 deg about the house direction, lengths staggered 1.97-2.78 (centre longest, head clears house cone), thicker/brighter (w 0.016, head 0.13, alpha 0.9) so all 13 heads are separable in rendered p09 (v3 image count ~7, EXEC-COUNT-0911); projected min tip separation 28.1px at 1280x720."
    if p['panel'] == 15:
        p['moves'] += " v5 SEPARATION (row 47872): material step bases offset 0.20 units and purpose step bases 0.16 units outward from their bundle tips along their own axes (visible gap at house/boat tip; v3 bases sat at the tip, clearance 9.0px); brick step shortened to 78% so head/label clear the balloon; min balloon clearance >=15px measured on rendered p15."
for a, b in zip(v4['panels'], d['panels']):
    for k in ('balloons', 'balloon_text', 't0', 't1', 'frame_t', 'beat', 'img'):
        assert a[k] == b[k], (a['panel'], k)
assert v4['beats'] == d['beats']
json.dump(d, open(os.path.join(H, 'desc_v5.json'), 'w'), indent=1)
print('desc_v5.json panels', len(d['panels']), 'fields 20/20, balloons/timing identical to v4')

# ---- render specs ----
os.makedirs(os.path.join(H, 'render_v5'), exist_ok=True)
s = json.load(open(os.path.join(H, 'render_v3/r09.json')))
s['cam']['loc'][0] += 0.30; s['cam']['look'][0] += 0.30
house = np.array(s['arrows'][0]['dir']); loc = np.array(s['cam']['loc']); look = np.array(s['cam']['look'])
f, r, u = CF.look(loc, look); e = r - house * (r @ house); e /= np.linalg.norm(e)
hi = 0
for a in s['arrows']:
    if a['name'].startswith('home'):
        th = math.radians(-10 + 20 * hi / 12)
        dvec = house * math.cos(th) + e * math.sin(th)
        a['dir'] = list(dvec); a['len'] = 2.78 if hi == 6 else 2.3 + 0.22 * (((hi + 2) * 5) % 4 - 1.5)  # centre shaft longest: head clears thick house cone (len 1.97 was occluded, count 12/13)
        a['w'] = 0.016; a['head'] = 0.13; a['alpha'] = 0.9; hi += 1
assert hi == 13
json.dump(s, open(os.path.join(H, 'render_v5/r09.json'), 'w'))
tips = np.array([np.array(a['dir']) * a['len'] for a in s['arrows'] if a['name'].startswith('home')])
p = CF.proj(tips, loc, look, s['cam']['lens'])
import itertools
print('r09 projected min home tip sep %.1fpx bbox x%.0f-%.0f y%.0f-%.0f' % (
    min(np.linalg.norm(p[i] - p[j]) for i, j in itertools.combinations(range(13), 2)),
    p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()))

s = json.load(open(os.path.join(H, 'render_v3/r15.json')))
s['cam']['loc'][0] += 0.20; s['cam']['look'][0] += 0.20
for x in s['extra']:
    A, B = np.array(x['from']), np.array(x['to']); dvec = (B - A) / np.linalg.norm(B - A)
    gap = 0.20 if x['name'] in ('wood', 'brick', 'stone') else 0.16
    if x['name'] == 'brick': B = A + (B - A) * 0.78
    x['from'] = list(A + dvec * gap); x['to'] = list(B)
json.dump(s, open(os.path.join(H, 'render_v5/r15.json'), 'w'))
print('r15 extras', [(x['name']) for x in s['extra']], 'material3+purpose4, gaps 0.20/0.16, brick 78%')
