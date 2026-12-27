"""Print v3 vs fill delta_location curves of Word | speedboat at sample frames + v3 key structure. Run from PROJ."""
import json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit')); sys.path.insert(0, os.path.join(ROOT, 'work/u4-c1-rows-b'))
import spec_eval as E, check_rows_b as C
R = os.path.join(ROOT, 'work/rev-u4-c1-rows-b')
A = json.load(open(os.path.join(R, 'spec-v3/anim.json'))); F = json.load(open(os.path.join(ROOT, 'unit4-build/spec-rows-B-fill.json')))
AF = C.overlay(A, F)
for k in range(3):
    g = lambda an: [c for c in an['channels'] if c['owner'] == 'Word | speedboat' and c['path'] == 'delta_location' and c['index'] == k][0]
    cv, cf = g(A), g(AF)
    ks = cv['keys']; print('delta[%d] v3 keys %d f%d-%d ipo %s' % (k, len(ks), ks[0]['co'][0], ks[-1]['co'][0], sorted({x['ipo'] for x in ks})))
    print('  f    v3      fill')
    for f in list(range(20, 250, 8)) + list(range(490, 545, 6)):
        print('  %3d %7.4f %7.4f' % (f, E.ch_value(cv, f), E.ch_value(cf, f)))
for p, i in (('scale', 0), ('location', 0), ('location', 2), ('rotation_euler', 0)):
    g = lambda an: [c for c in an['channels'] if c['owner'] == 'Word | speedboat' and c['path'] == p and c['index'] == i][0]
    cv, cf = g(A), g(AF)
    d = [(f, E.ch_value(cv, f), E.ch_value(cf, f)) for f in range(1, 700)]
    w = max(d, key=lambda t: abs(t[1] - t[2]))
    diff = [f for f, a, b in d if abs(a - b) > 1e-4]
    print('%s[%d] keys v3 %d fill %d; max|d| %.4f @f%d; differing frames %d %s..%s; fill keys<=40 %s v3 keys<=40 %s' % (
        p, i, len(cv['keys']), len(cf['keys']), abs(w[1] - w[2]), w[0], len(diff), diff[:1], diff[-1:],
        [(x['co'][0], round(x['co'][1], 4), x['h1']) for x in cf['keys'] if x['co'][0] <= 40],
        [x['co'][0] for x in cv['keys'] if x['co'][0] <= 40]))
