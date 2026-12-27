#!/usr/bin/env python3
"""U4-C1-COMPARE-TRIAGE analysis: family census + error magnitudes + declaration traces.

From PROJ: render-slot/cpulock --job U4-C1-COMPARE-TRIAGE -- nice -n 15 python3 work/u4-c1-compare-triage/classify.py

The recorded compare (work/u4-compare-fix/compare-c01-680.json, GEN sha
eb1a4de3...) dump was replaced by the running C1 rebuild before this triage
started. Re-running the uncapped compare on the new GEN (sha dcb32235...)
gives 55,222 fails; the delta vs the recorded 49,311 decomposes exactly:
presence +5,796 = 9 axis-title enamel/ink objects x 644 f, matrix +117 =
the same 9 x 13 f, replacement-missing -2 (Origin grid axes object now in
GEN keys, keys 1374->1375), every other kind identical, judged
matrix/presence/colour/head/boat counts identical. So the recorded census
= new census minus those 9 objects' presence/matrix rows plus the 2
replacement-missing rows. This script applies that reconciliation and
asserts the recorded totals, then measures each family.
"""
import collections, json, os, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
p = json.load(open(os.path.join(HERE, 'compare-c01-680-full.json')))
ref = json.load(open(os.path.join(ROOT, 'work', 'u4-compare-fix', 'compare-c01-680.json')))
fails = [tuple(x) for x in p['fails']]
DELTA_OBJECTS = {'SIZE | enamel', 'Ink | SIZE', 'EARLIER | enamel', 'Ink | EARLIER',
                 'RECENT | enamel', 'Ink | RECENT', 'Ink | SIZE#2', 'Ink | EARLIER#2',
                 'Ink | RECENT#2'}
removed = [x for x in fails if x[1] in DELTA_OBJECTS and x[2] in ('presence', 'matrix')]
fails = [x for x in fails if not (x[1] in DELTA_OBJECTS and x[2] in ('presence', 'matrix'))]
fails += [(1, 'Major axis', 'replacement-missing', 'Origin grid | Grid • size and history | axes'),
          (1, 'Major axis.001', 'replacement-missing', 'Origin grid | Grid • size and history | axes')]
by_kind = collections.Counter(x[2] for x in fails)
print('delta rows removed', len(removed), collections.Counter(x[2] for x in removed))
print('reconciled n', len(fails), 'recorded', ref['n_fails'])
print('reconciled by_kind', dict(sorted(by_kind.items())))
print('recorded   by_kind', ref['fails_by_kind'])
assert len(fails) == ref['n_fails'] and dict(by_kind) == ref['fails_by_kind']

# declaration traces
spec = json.load(open(os.path.join(ROOT, 'unit4-build', 'spec', 'intended-differences.json')))
entries = spec['differences']
def declared(name, f=None):
    return [e['id'] for e in entries if name in e.get('objects', [])
            and (f is None or int(e['span'].split('-')[0]) <= f <= int(e['span'].split('-')[1]))]

def family(name):
    n = re.sub(r'\.\d+$', '', name)
    n = re.sub(r'#\d+$', '', n)
    return n

for kind in sorted(by_kind):
    rows = [x for x in fails if x[2] == kind]
    fam = collections.Counter(family(x[1]) for x in rows)
    objs = collections.Counter(x[1] for x in rows)
    print('\n== %s total %d objects %d families %d' % (kind, len(rows), len(objs), len(fam)))
    for famname, n in fam.most_common():
        sample = next(x for x in rows if family(x[1]) == famname)
        fr = [x[0] for x in rows if family(x[1]) == famname]
        print('  %-42s n=%-6d f%d-%d decl=%s eg %s' % (
            famname, n, min(fr), max(fr), declared(sample[1], sample[0]) or '-',
            str(sample[3])[:110]))

# error magnitudes
print('\n-- matrix err by family (max / median)')
for famname in sorted({family(x[1]) for x in fails if x[2] == 'matrix'}):
    errs = [float(x[3].split()[-1]) for x in fails if x[2] == 'matrix' and family(x[1]) == famname]
    print('  %-42s n=%-6d max=%.4g median=%.4g' % (famname, len(errs), max(errs), float(np.median(errs))))

print('\n-- shaft/head error components (max / median over fails carrying it)')
for kind in ('boat-shaft-geometry', 'head-geometry'):
    comp = collections.defaultdict(list)
    for x in fails:
        if x[2] != kind:
            continue
        for k, v in re.findall(r"'(\w+)': ([\d.eE+-]+)", x[3]):
            comp[k].append(float(v))
    for k, vs in sorted(comp.items()):
        print('  %-22s %-24s n=%-6d max=%.4g median=%.4g' % (kind, k, len(vs), max(vs), float(np.median(vs))))

print('\n-- presence direction by family')
for famname in sorted({family(x[1]) for x in fails if x[2] == 'presence'}):
    dirs = collections.Counter(x[3] for x in fails if x[2] == 'presence' and family(x[1]) == famname)
    print('  %-42s %s' % (famname, dict(dirs)))

print('\n-- look-channel detail frame counts by family')
for famname in sorted({family(x[1].split('|')[1]) for x in fails if x[2] == 'look-channel'}):
    rows = [x for x in fails if x[2] == 'look-channel' and family(x[1].split('|')[1]) == famname]
    ns = [int(re.search(r'on (\d+) frame', x[3]).group(1)) for x in rows]
    print('  %-42s channels=%d frames_each min=%d max=%d first_f=%s' % (
        famname, len(rows), min(ns), max(ns), sorted({x[0] for x in rows})[:6]))
print('\n-- look-channel-missing by material family')
fam = collections.Counter()
for x in fails:
    if x[2] == 'look-channel-missing':
        fam[re.sub(r' \d+$', '', x[1].split('|')[1])] += 1
for k, n in fam.most_common():
    print('  %-42s %d' % (k, n))
    print('     eg', next(x[3] for x in fails if x[2] == 'look-channel-missing'
                           and re.sub(r' \d+$', '', x[1].split('|')[1]) == k)[:160])

# v3 drawn runs for missing filaments + right angle + cutter; GEN (new) runs
def load(prefix):
    h = json.load(open(prefix + '.json'))
    pres = np.fromfile(prefix + '.pres.u8', 'u1').reshape(h['n_frames'], len(h['keys']))
    mw = np.fromfile(prefix + '.mw.f32', '<f4').reshape(h['n_frames'], len(h['keys']), 12)
    scale = np.linalg.norm(mw[:, :, :9].reshape(h['n_frames'], len(h['keys']), 3, 3), axis=3).max(axis=2)
    return h, (pres > 0) & (scale > 1e-3)
rh, rdrawn = load(os.path.join(ROOT, 'unit4-build', 'dump', 'v3'))
gh, gdrawn = load(os.path.join(HERE, 'gen-c01-680', 'gen'))
def runs(h, drawn, name, hi=680):
    if name not in h['keys']:
        return 'absent-from-dump'
    idx = np.nonzero(drawn[:hi, h['keys'].index(name)])[0] + 1
    if not len(idx):
        return 'never drawn 1-%d' % hi
    breaks = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
    return ', '.join('%d-%d' % (b[0], b[-1]) if len(b) > 1 else str(b[0]) for b in breaks)
print('\n-- drawn runs 1-680 (v3 | GEN-new)')
for name in ['Filament | speedboat', 'Filament | houseboat', 'Filament | galleon',
             'Leader thread | houseboat', 'Leader thread | carrack', 'B035 | Copper line',
             'Right angle', 'Right angle.001', 'B047 | Right angle',
             'Shaft | cutter', 'Arrowhead.015', 'Arrowhead | cutter',
             'B007 | LANGUAGE MODELS', 'B007 | LANGUAGE MODELS#2', 'Tag | SPEED',
             'Origin grid | Grid • size and history | axes', 'Major axis',
             'Porcelain pin.090', 'Porcelain pin.091', 'Scale notch']:
    print('  %-46s v3 %-28s gen %s' % (name, runs(rh, rdrawn, name), runs(gh, gdrawn, name)))

# positions: speed grid principal + porcelain pins, GEN vs v3 at settled frames
def pos(h, prefix, name, f):
    mw = np.fromfile(prefix + '.mw.f32', '<f4').reshape(h['n_frames'], len(h['keys']), 12)
    return mw[f - h['frames'][0], h['keys'].index(name), 9:12]
print('\n-- world pos GEN-new vs v3')
for name in ['Principal measure', 'B037 | Parallel to size', 'Porcelain pin.090',
             'Porcelain pin.091', 'Drop | warm core', 'Scale notch']:
    for f in (100, 200, 400, 680):
        try:
            g = pos(gh, os.path.join(HERE, 'gen-c01-680', 'gen'), name, f)
            r = pos(rh, os.path.join(ROOT, 'unit4-build', 'dump', 'v3'), name, f)
            print('  %-28s f%-4d gen %s v3 %s diff %s' % (name, f, np.round(g, 3), np.round(r, 3), np.round(g - r, 3)))
        except Exception as e:
            print('  ', name, f, e)
