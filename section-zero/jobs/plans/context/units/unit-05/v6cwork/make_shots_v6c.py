#!/usr/bin/env python3
"""v6c shot list (fix round 2: P121 frame-3 axes = F4 lit tubes + cone heads, speed axis inside the crop; P123 ~35 deg off-axis, shafts fade, far origin out of frame). v6b shot list (fix round 1). P120/P121 arrows come from fit_p120.json (MATCH=name camera fit to the speed print)."""
import json, os, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.dirname(H)
F = json.load(open(os.path.join(H, 'fit_p120.json'))); D = json.load(open(os.path.join(H, 'data_u05_v6.json')))
colp = {w['film_word']: w['col'] for w in D['words']}          # the print's arrow colour for each printed tag
O = F['origin']; arrows = [dict(name=n, **{'from': O, 'to': F['tips3d'][n], 'col': colp[n]}) for n in F['names']]
PR = os.path.join(U, 'v4work', 'photo_print.png'); old = {s['panel']: s for s in json.load(open(os.path.join(U, 'v6work', 'shots_u05_v6.json')))}
S = []
cam = dict(eye=F['eye'], target=F['target'], up=F['up'], lens=F['lens_mm'])
S.append(dict(panel=120, kind='custom', res=[1280, 713], samples=24, transparent=True, origin=O, arrows=arrows, r=0.022, core=0.04, **cam,
              why='P120 stage 2/3: our 13 lit arrows through the print camera (fit_p120.json): origin on the print origin, tips on its printed tips'))
# P121 orbit (B051): same arrows, camera orbits about the vertical through the origin, from the print camera to a 3/4 view
e0 = np.array(F['eye']); o = np.array(O); rel = e0 - o; dist = np.linalg.norm(rel)
az0 = math.atan2(rel[1], rel[0]); el0 = math.asin(rel[2] / dist)
for k, (daz, del_) in enumerate([(0, 0), (35, 8), (70, 16)]):
    az = az0 + math.radians(daz); el = el0 + math.radians(del_)
    eye = o + dist * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    sh = dict(panel=1210 + k, kind='custom', res=[960, 540], samples=16, origin=O, arrows=arrows, r=0.022, core=0.04, eye=eye.tolist(), target=O, lens=F['lens_mm'] * 0.9,
              why='P121 B051 one continuous orbit, frame %d/3' % (k + 1))
    if k == 2:
        # v6c: F4 look = lit tube shaft + shaded cone head (thicker than v6b's 0.008 hairline); speed axis 1.45 long so its cone sits inside the panel crop
        sh['axes'] = [dict(name=a, **{'from': O, 'to': (o + np.array(v) * L).tolist()}, col='#cfd6e2', r=0.018, strength=0.9, head=[0.2, 0.06]) for a, v, L in
                      (('size', (1, 0, 0), 2.4), ('history', (0, 1, 0), 2.4), ('speed', (0, 0, 1), 1.45))]
    S.append(sh)
# P114 re-render: one marker, no far-origin glow, camera off-axis
p = dict(old[114]); p.update(gcore=0, r=0.03, mcore=0.13, mstrength=8, malpha=0.7, eye=[6.8, 5.4, -4.6], target=[-2.2, 0, 0], lens=38, stem_strength=0.5, stem_alpha=0.5,
         why='P114 v6b: exactly one ghosted marker (same material/size ratio as P112), global origin hidden, camera ~38 deg off-axis (picked from candidates 1143/1144: 1144) so every cone shows its side')
S.append(p)
for pid, eye in ((1143, [7.4, -6.2, 3.0]), (1144, [6.8, 5.4, -4.6]), (1142, [8.6, 3.6, 2.6])):   # 1142 = first try (cyan still a ball)
      # candidates further off-axis (cyan head side-on)
    q = dict(p); q.update(panel=pid, eye=eye); S.append(q)
# P101 print-only twin (same camera) so the printed tags can sit above the tubes
p = dict(old[101]); p.update(panel=191, kind='print', why='P101 twin: print only, same camera (tag patches)')
pc, pw, ph = p['photo']['center'], p['photo']['w'], p['photo']['h']
def wp(px, py): return [pc[0] + (px / 1206 - 0.5) * pw, pc[1] + (0.5 - py / 604) * ph, 0.0]
TAGS = {'houseboat': (697, 463, 857, 502), 'hovercraft': (882, 455, 1036, 492), 'speedboat': (508, 422, 667, 458), 'yacht': (904, 408, 994, 443)}
p['proj_extra'] = {f'{n}_{c}': wp(*xy) for n, b in TAGS.items() for c, xy in (('tl', (b[0], b[1])), ('br', (b[2], b[3])), ('tr', (b[2], b[1])), ('bl', (b[0], b[3])))}
S.append(p)
# P107 (B049.1) print gone, camera eased oblique, same arrows
p = dict(old[103]); p.update(panel=107, eye=[-0.283, -6.6, 3.6], target=[-0.1, 0.4, 0.25], lens=52, core=0.0001, spheres=[dict(c=[0, 0, 0.25], r=0.05, strength=12, name='origin')], why='P107 B049.1 end: camera eased from top-down to oblique; tags ride with tips')
S.append(p)
# P123 (B052.1) off-axis, shafts run far back, no glow at any crossing
S.append(dict(panel=123, kind='straight', axis=[1, 0, 0], T0=[0, 0, 0], D=60, R=1.6, samples=24, res=[960, 540], eye=[7.6, -5.6, 1.4], target=[0.3, 0.1, 0.0], lens=40, r=0.029, core=0.001, fade=[3.5, 9.0, 18],
              why='P123 v6c B052.1: camera ~39 deg off the axis (measured acos 7.3/9.37; cones show their sides, as P114); shafts full only near the tips then fade to nothing (fade=[full, fade length, steps]); far origin 60 units back, outside the frame; no glow anywhere'))
# P141 base (B056 3.5-6.6 s, settled near head-on): same marker as P114, no far-origin glow, 9 deg off-axis (F9)
p = dict(old[114]); p.update(panel=1141, gcore=0, r=0.03, mcore=0.13, mstrength=8, malpha=0.7, eye=[9.5, 1.6, 1.1], target=[-2.6, 0, 0], lens=40, stem_strength=0.5, stem_alpha=0.5,
         why='P141 base v6b: one marker, global origin hidden, ~9 deg off-axis')
S.append(p)
json.dump(S, open(os.path.join(H, 'shots_u05_v6c.json'), 'w'), indent=1); print([s['panel'] for s in S])
