#!/usr/bin/env python3
"""Unit 5 v7 shots (UPDF-99-U05-V7, 2026-12-14). One colour map (colmap film = the print/film colour of each boat
word, as P120/P121 already use) for the re-rendered first-print targets; new TARGET renders for P104 (both kept prints
recalled, Gemini V4 item 2), P108 (F4 axis growth + F5 low side lift), P122 (F7 turn to head-on), P124 (F8 workshop frame),
P126 (F13 first-print ghost behind the tips), P134 (F14 average grows), P135 (F16 boatness keepsake)."""
import json, os, math
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.dirname(H)
V6 = {s['panel']: s for s in json.load(open(os.path.join(U, 'v6work', 'shots_u05_v6.json')))}
V6B = {s['panel']: s for s in json.load(open(os.path.join(U, 'v6bwork', 'shots_u05_v6b.json')))}
V6C = {s['panel']: s for s in json.load(open(os.path.join(U, 'v6cwork', 'shots_u05_v6c.json')))}
PRINT = os.path.join(U, 'v4work', 'photo_print.png'); PHOTO2 = os.path.join(U, 'v6work', 'ref', 'speed_photo_cut321.jpg')
add = lambda a, b: [x + y for x, y in zip(a, b)]; sub = lambda a, b: [x - y for x, y in zip(a, b)]; mul = lambda a, k: [x * k for x in a]
dot = lambda a, b: sum(x * y for x, y in zip(a, b)); nrm = lambda a: mul(a, 1 / math.sqrt(dot(a, a)))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
S = []
def film(sh, panel, why):
    s = dict(sh); s.pop('col_v4', None); s['colmap'] = 'film'; s['panel'] = panel; s['why'] = 'v7 F7 one colour map: ' + why; S.append(s)
film(V6B.get(101, V6[101]), 101, 'P101 re-render, each arrow in its boat word\'s print/film colour')
film(V6[102], 102, 'P102 re-render'); film(V6[103], 103, 'P103 re-render'); film(V6C[107], 107, 'P107 re-render')
# P104: both kept prints in the void (first print forward, speed print waiting behind, dimmed)
ph1 = dict(V6[101]['photo']); ph2 = {'path': PHOTO2, 'center': [6.2, 4.6, -4.0], 'w': 9.0, 'h': 9.0 * 713 / 1280, 'strength': 0.55, 'alpha': 0.45}
S.append({'panel': 1040, 'kind': 'none', 'res': [960, 540], 'samples': 16, 'photos': [ph1, ph2], 'eye': [1.2, -3.2, 21.0], 'target': [1.6, 1.6, -1.0], 'lens': 35,
          'why': 'P104 B048->B049 Gemini V4 item 2: both kept photographs recalled in the void; the first (B033) comes forward, the speed print (B040) waits dimmed behind'})
# P108: B050 speed, low side camera; axis grows out of the origin; arrows rise/sink; ghosts only for 3 fastest + 3 slowest
ax = lambda h: [{'name': 'speed', 'from': [0, 0, 0], 'to': [0, 0, h], 'col': '#cfd6e2', 'r': 0.018, 'strength': 0.9, 'head': [0.2, 0.06]}]
base = {'kind': 'speed', 'colmap': 'film', 'res': [960, 540], 'samples': 16, 'r': 0.028, 'eye': [-0.6, -9.2, 0.9], 'target': [-0.1, 0.5, 0.25], 'lens': 52, 'core': 0.05}
for k, (zs, h, gh) in enumerate([(0.0, 0.7, False), (0.5, 1.6, False), (1.0, 1.6, True)]):
    s = dict(base, panel=1081 + k, zscale=zs if zs else 0.0001, axes=ax(h), ghost=gh, ghost_only=['speedboat', 'hovercraft', 'runabout', 'houseboat', 'coracle', 'canoe'],
             why='P108 frame %d/3 B050: low side camera (up/down = up/down on screen), speed axis lit tube growing out of the origin, lift animated' % (k + 1))
    S.append(s)
# P122: B052 one continuous swing from the P121 3/4 view to head-on = the speed print's pattern (P120 camera direction)
c12 = V6C[1212]; c10 = V6C[1210]; O = c12['origin']
e0 = sub(c12['eye'], O); e1 = sub(c10['eye'], O); L0 = math.sqrt(dot(e0, e0)); L1 = math.sqrt(dot(e1, e1))
def slerp(t):
    a, b = nrm(e0), nrm(e1); om = math.acos(max(-1, min(1, dot(a, b)))); v = add(mul(a, math.sin((1 - t) * om) / math.sin(om)), mul(b, math.sin(t * om) / math.sin(om)))
    return add(O, mul(nrm(v), L0 + (L1 - L0) * t))
for k, t in enumerate([0.0, 0.5, 1.0]):
    S.append({'panel': 1221 + k, 'kind': 'custom', 'res': [960, 540], 'samples': 16, 'origin': O, 'arrows': c12['arrows'], 'r': 0.022, 'core': 0.04,
              'eye': slerp(t), 'target': O, 'lens': c12['lens'], 'why': 'P122 frame %d/3 B052: swing from the P121 3/4 view to head-on, same arrows, same colours' % (k + 1)})
# P124: B052 "no room in the workshop / in here there is": ghost print frame round the head-on fan; the new direction runs out of its plane
f = nrm(sub(c10['eye'], O)); up = [0, 0, 1]; u = nrm(cross(f, up)); v = nrm(cross(u, f))
pu = [dot(sub(a['to'], O), u) for a in c12['arrows']]; pv = [dot(sub(a['to'], O), v) for a in c12['arrows']]
cu, cv = (max(pu) + min(pu)) / 2, (max(pv) + min(pv)) / 2; fw = (max(pu) - min(pu)) * 1.25; fh = max((max(pv) - min(pv)) * 1.25, fw * 604 / 1206)
fc = add(O, add(mul(u, cu), mul(v, cv)))
newdir = {'name': 'new-direction', 'from': O, 'to': add(O, mul(f, 4.2)), 'col': '#fff6dc', 'r': 0.05, 'strength': 2.5, 'head': [0.45, 0.14]}
S.append({'panel': 1241, 'kind': 'custom', 'res': [960, 540], 'samples': 16, 'origin': O, 'arrows': c12['arrows'], 'r': 0.022, 'core': 0.04, 'eye': c10['eye'], 'target': O, 'lens': c12['lens'],
          'frames': [{'center': fc, 'u': u, 'v': v, 'w': fw, 'h': fh, 'alpha': 0.55, 'strength': 1.4, 'r': 0.02}],
          'why': 'P124 frame 1/2 B052 "In the workshop there was no room for it": the print\'s frame as a ghost round the head-on fan'})
rot = lambda vec, axis, ang: add(add(mul(vec, math.cos(ang)), mul(cross(axis, vec), math.sin(ang))), mul(axis, dot(axis, vec) * (1 - math.cos(ang))))
eb = add(O, rot(sub(c10['eye'], O), v, math.radians(-32)))
S.append({'panel': 1242, 'kind': 'custom', 'res': [960, 540], 'samples': 16, 'origin': O, 'arrows': c12['arrows'] + [newdir], 'r': 0.022, 'core': 0.04, 'eye': eb, 'target': add(O, mul(f, 0.8)), 'lens': c12['lens'] * 0.8,
          'frames': [{'center': fc, 'u': u, 'v': v, 'w': fw * 1.3, 'h': fh * 1.3, 'alpha': 0.18, 'strength': 0.8, 'r': 0.016}],
          'why': 'P124 frame 2/2 B052 "In here, there is": camera eases 32 deg, the frame widens and fades, the fourth direction (warm white) runs out of the frame plane'})
# P126: B054 "On the tray, those tips looked far apart": first print ghost behind the tips (P123 camera), print faces the head-on direction
p123 = dict(V6C[123]); p123.update(panel=1261, photo=None, photos=[{'path': PRINT, 'center': [-1.6, 0.0, 0.2], 'w': 8.4, 'h': 8.4 * 604 / 1206, 'rot': [math.pi / 2, 0, math.pi / 2], 'strength': 0.5, 'alpha': 0.24}],
            why='P126 frame 1/2 B054: the P123 off-axis view of the tips, with a faint ghost of the first print (B033 tray) behind them')
p123.pop('photo'); S.append(p123)
# P134: B055 the average grows out of the far origin while the coloured arrows ease to 60% (P109/P131 far side camera)
p109 = V6[109]
for k, (fr, st) in enumerate([(0.35, 0.9), (0.7, 0.75)]):
    s = dict(p109); s.update(panel=1341 + k, strength=st, alpha=st, average={'r': 0.36, 'strength': 1.6, 'frac': fr},
                              why='P134 frame %d/3 B055: average grows from the far origin (%.0f%%), others ease toward 60%%' % (k + 1, fr * 100)); S.append(s)
# P135: B055 "Hold on to that word": close on the tips (P106 camera), arrows dim, average bright
p106 = dict(V6[106]); p106.update(panel=1350, strength=0.55, alpha=0.55, average={'r': 0.07, 'strength': 3.0},
                                  why='P135 B055: tips close-up (P106 camera); arrows dimmed, the average bright; the boatness tag is composed on its tip')
S.append(p106)
json.dump(S, open(os.path.join(H, 'shots_u05_v7.json'), 'w'), indent=1)
print(len(S), [s['panel'] for s in S])
