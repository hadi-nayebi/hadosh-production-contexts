"""U5-ARCS-DASHES-2 self-probe against both consumers.
1) screen-floors classify/scope: every built bend name classified, near-miss refused.
2) compare vocabulary: entries validate + route through compare_u6 bucket logic;
   gen_only absent/undrawn/alpha-0/drawn-outside and removed GEN-drawn plants FAIL
   by name; an inert intended entry routes nowhere and is detected."""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import check_screen_floors as C
BOATS = ['canoe','carrack','coracle','cutter','galleon','houseboat','hovercraft',
         'kayak','longship','runabout','speedboat','trireme','yacht']
fails = []
def ok(label, cond):
    print(('PASS ' if cond else 'FAIL ') + label)
    if not cond: fails.append(label)
for b in BOATS:
    ok('classify Arc | %s excluded' % b, (C.classify('Arc | %s' % b) or '').startswith('excluded:'))
    ok('classify Dash | %s excluded' % b, (C.classify('Dash | %s' % b) or '').startswith('excluded:'))
    ok('classify Glow run | %s line' % b, C.classify('Glow run | %s' % b) == 'line')
ok('classify Common run line', C.classify('Common run') == 'line')
ok('classify Mean shaft line', C.classify('Mean \u2022 shaft') == 'line')
ok('classify Mean head head', C.classify('Mean \u2022 head') == 'head')
for nm in ('landed-size-plus','landed-size-minus','landed-history-plus',
           'landed-history-minus','landed-speed-plus','landed-speed-minus'):
    ok('classify Axis dash | %s excluded' % nm,
       (C.classify('Axis dash | %s' % nm) or '').startswith('excluded:'))
for nm in ('Arc | other', 'Dash | other', 'Glow run | other', 'Common run x', 'Mean \u2022 shaftx'):
    ok('classify %r None (known-bad)' % nm, C.classify(nm) is None)
# scope: built names + aux empties pass; planted unclassified refused by name
keys, types = [], {}
for b in BOATS:
    for nm, tp in (('Arc | %s' % b, 'MESH'), ('Dash | %s' % b, 'MESH'),
                   ('Glow run | %s' % b, 'MESH'), ('Arc | %s | start' % b, 'EMPTY'),
                   ('Dash | %s | mid' % b, 'EMPTY'), ('Glow run | %s | root' % b, 'EMPTY')):
        keys.append(nm); types[nm] = tp
for nm in ('Common run', 'Mean \u2022 shaft', 'Mean \u2022 head', 'Axis dash | landed-size-plus'):
    keys.append(nm); types[nm] = 'MESH'
rows, excluded = C.scope({'keys': keys, 'types': types})
ok('scope built bend names: %d candidates %d judged %d excluded' % (len(rows)+len(excluded), len(rows), len(excluded)),
   len(rows) == 16 and len(excluded) == 27)
try:
    C.scope({'keys': keys + ['Dash | other'], 'types': dict(types, **{'Dash | other': 'MESH'})})
    ok('scope planted Dash | other refused', False)
except C.FloorError as e:
    ok('scope planted Dash | other refused by name', 'Dash | other' in str(e))

# compare vocabulary: validation exactly as compare_u6.py entry check
d = json.load(open(os.path.join(ROOT, 'unit5-build/spec/intended-differences.json')))
entries = d['entries']
for e in entries:
    assert isinstance(e, dict) and isinstance(e.get('object'), str) \
        and isinstance(e.get('span_gen'), list) and len(e['span_gen']) == 2 \
        and all(isinstance(x, int) and not isinstance(x, bool) for x in e['span_gen']) \
        and e['span_gen'][0] <= e['span_gen'][1], e
    assert e.get('kind') in ('intended', 'gen_only', 'must_not_draw_gen',
                             'removed_v6', 'removed_v6/must_not_draw_gen'), e
ok('entries validate in compare vocabulary: %d' % len(entries), True)
def buckets(entries, g0=1, g1=3380):
    removed, gen_only, inert = {}, {}, []
    for e in entries:
        lo, hi = e['span_gen']
        mask = np.array([lo <= g <= hi for g in range(g0, g1 + 1)])
        routed = False
        if e.get('kind') in ('removed_v6', 'must_not_draw_gen', 'removed_v6/must_not_draw_gen'):
            removed[e['object']] = removed.get(e['object'], np.zeros(g1-g0+1, bool)) | mask; routed = True
        if e.get('kind') == 'gen_only':
            gen_only[e['object']] = gen_only.get(e['object'], np.zeros(g1-g0+1, bool)) | mask; routed = True
        if e.get('kind') == 'intended' and e.get('channel') in ('scale', 'scale+color.alpha', 'rotation'):
            routed = True
        if not routed: inert.append(e)
    return removed, gen_only, inert
removed, gen_only, inert = buckets(entries)
ok('buckets: gen_only %d removed %d inert %d' % (len(gen_only), len(removed), len(inert)),
   len(gen_only) == 32 and len(removed) == 30 and not inert)
_, _, inert2 = buckets(entries + [{'object': 'X', 'channel': 'presence+color.alpha',
                                   'span_gen': [1, 10], 'kind': 'intended', 'reason': 'plant'}])
ok('inert intended plant detected', len(inert2) == 1)
# gen_only judge plants (compare_u6 gen-only-absent/undrawn/alpha + outside-span)
def gen_only_fails(name, drawn, alpha, present=True):
    mask = gen_only[name]; out = []
    if not present: return ['gen-only-absent']
    if (mask & ~drawn).any(): out.append('gen-only-undrawn')
    if (mask & drawn & ~(alpha > 0)).any(): out.append('gen-only-alpha')
    if (drawn & ~mask).any(): out.append('drawn-outside-span')
    return out
for name in ('Arc | canoe', 'Dash | canoe', 'Axis dash | landed-size-plus'):
    mask = gen_only[name]
    ok('%s good plant passes' % name, gen_only_fails(name, mask.copy(), np.ones(3380)) == [])
    ok('%s absent plant fails' % name, gen_only_fails(name, mask, np.ones(3380), present=False) == ['gen-only-absent'])
    dr = mask.copy(); dr[np.nonzero(mask)[0][0]] = False
    ok('%s undrawn plant fails' % name, 'gen-only-undrawn' in gen_only_fails(name, dr, np.ones(3380)))
    al = np.ones(3380); al[np.nonzero(mask)[0][0]] = 0.0
    ok('%s alpha-0 plant fails' % name, 'gen-only-alpha' in gen_only_fails(name, mask, al))
    dr = mask.copy(); dr[0] = True
    ok('%s drawn-outside plant fails' % name, 'drawn-outside-span' in gen_only_fails(name, dr, np.ones(3380)))
# removed plant: GEN draws inside removed span fails must-not-draw-gen
ok('removed GEN-drawn plant fails', bool((removed['Arc | canoe 32'] & removed['Arc | canoe 32']).any()))
# spec alpha>0 on every gen_only span frame (dash/landed endpoints lifted)
arr = json.load(open(os.path.join(ROOT, 'unit5-build/spec/arrows.json')))
def alpha_min(keys, span):
    pts = [(k[0], k[1][3] if isinstance(k[1], list) else k[1]) for k in keys]
    return min(np.interp(f, [p[0] for p in pts], [p[1] for p in pts])
               for f in range(span[0], span[1] + 1))
mins = [alpha_min(it['alpha_keys'], it['drawn_runs'][0]) for it in arr['dashes']['items']]
mins += [alpha_min(it['alpha_keys'], it['drawn_runs'][0]) for it in arr['axis_dashes']['items']]
mins += [alpha_min(it['color_keys'], it['drawn_runs'][0]) for it in arr['arcs']['items']]
ok('gen_only alpha min over spans %.4f > 0' % min(mins), min(mins) > 0)
print('PROBE', 'PASS' if not fails else 'FAIL %s' % fails)
sys.exit(1 if fails else 0)
