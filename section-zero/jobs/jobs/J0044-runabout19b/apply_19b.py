# P001 #19b (PLN B021-025 v2.2): runabout hull, shadow and pin ride ONE shared slide (group runabout-set x track),
# one smoothstep local 157.0 -> 158.5 (scene 159.133 -> 160.633); children hold their rest x through the slide.
import json, sys
F = sys.argv[1] + '/system/scenes/section-zero/b021-025.json'
d = json.load(open(F))
def find(n, i):
    if isinstance(n, dict):
        if n.get('id') == i: return n
        for v in n.values():
            r = find(v, i)
            if r: return r
    elif isinstance(n, list):
        for v in n:
            r = find(v, i)
            if r: return r
T0, T1 = 157.0, 158.5
grp = find(d, 'runabout-set')
assert 'x' not in grp['tracks'] and grp['tracks']['y'] == -4, grp['tracks']
hull, sh, pin = find(d, 'runabout'), find(d, 'runabout-shadow'), find(d, 'runabout-pin')
# old values asserted
hx = dict((round(k[0], 3), k[1]) for k in hull['tracks']['x'])
assert abs(hx[157.0] - 498.15) < 0.01 and abs(hull['tracks']['x'][-1][1] - 209.17) < 0.01
assert abs(dict((round(k[0], 3), k[1]) for k in sh['tracks']['x'])[156.5] - 621.18) < 0.01
assert abs(dict((round(k[0], 3), k[1]) for k in pin['tracks']['x'])[156.5] - 677.65) < 0.01
D = 209.16 - 498.15       # hull rest after the old slide minus hull rest before
rest = {'runabout': 498.15, 'runabout-shadow': 621.18, 'runabout-pin': 677.65}
CUT = {'runabout': T0, 'runabout-shadow': 156.7, 'runabout-pin': 156.6}   # where each child's own slide keys began
for n in (hull, sh, pin):
    ks = [k for k in n['tracks']['x'] if k[0] < CUT[n['id']] - 1e-6]
    ks.append([CUT[n['id']], rest[n['id']], 'linear'])
    n['tracks']['x'] = ks       # holds rest x after the cut; the group carries the slide
grp['tracks']['x'] = [[T0, 0], [T1, round(D, 3), 'smooth']]
grp['why'] += ' #19b: hull, shadow and pin slide left as one shared transform (group x, one smoothstep 159.13-160.63 s scene), so they start, ease and stop together.'
json.dump(d, open(F, 'w'), ensure_ascii=False, indent=1); open(F, 'a').write('\n')
print('ok D=', round(D, 3))
