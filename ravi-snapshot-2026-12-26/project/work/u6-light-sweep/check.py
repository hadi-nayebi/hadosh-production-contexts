"""U6-LIGHT-SWEEP check (redo U6-LIGHT-SWEEP-2): glow_runs in live spec plan
cleanly, fades have no pop (endpoint alpha 0.0015 > 0 for compare gen_only
alpha rule, per-frame step <= 0.15), tube stays on its path, and every
Light/Glow intended-difference entry routes to a compare_u6 bucket (the
consumer predicates below mirror unit6-build/compare_u6.py bucket routing;
drift guard asserts the consumer source still carries them). Inert-entry
plant must be flagged. Hostile plants refused by name.
Run from PROJ: python3 work/u6-light-sweep/check.py"""
import copy, json, os, sys
import numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL  # noqa
def load(p): return json.load(open(os.path.join(ROOT, p)))
ar = load('unit6-build/spec/arrows.json'); sets = load('unit6-build/spec/sets.json')
tips = AL.plan_tip_arrows(ar, sets['hubs'])
bend = AL.plan_bend(ar, sets['hubs'], tips)
glow = bend['glow']
assert [g['id'] for g in glow] == ['step original', 'house mean'], [g['id'] for g in glow]
for g in glow:
    a, b = g['drawn_runs'][0]
    ks = g['color_keys']
    alphas = [float(np.interp(f, [k[0] for k in ks], [k[1][3] for k in ks]))
              for f in range(a, b + 1)]
    step = float(np.abs(np.diff(alphas)).max())
    assert alphas[0] == 0.0015 and alphas[-1] == 0.0015, (g['id'], alphas[0], alphas[-1])
    assert min(alphas) > 0, (g['id'], 'gen_only alpha<=0 in span', min(alphas))
    assert step <= 0.15 + 1e-9, (g['id'], 'alpha pop step', step)
    print(g['id'], 'span', a, b, 'length', round(g['length'], 6),
          'peak_alpha', round(max(alphas), 6), 'min_alpha', round(min(alphas), 6),
          'max_frame_alpha_step', round(step, 6), 'color_keys', len(ks))

# --- consumer bucket routing (compare_u6.py: removed / gen_only /
# scale_exempt / rotation predicates, verbatim kind+channel tests) ---
compare_src = open(os.path.join(ROOT, 'unit6-build/compare_u6.py')).read()
for frag in ("e.get('kind') in ('removed_v6', 'must_not_draw_gen',",
             "e.get('kind') == 'gen_only'",
             "e.get('kind') == 'intended' and e.get('channel') in ('scale', 'scale+color.alpha')",
             "e.get('kind') == 'intended' and e.get('channel') == 'rotation'"):
    assert frag in compare_src, 'compare bucket predicate drifted: ' + frag
def bucket(e):
    if e.get('kind') in ('removed_v6', 'must_not_draw_gen',
                         'removed_v6/must_not_draw_gen'):
        return 'removed'
    if e.get('kind') == 'gen_only':
        return 'gen_only'
    if e.get('kind') == 'intended' and e.get('channel') in ('scale', 'scale+color.alpha'):
        return 'scale_exempt'
    if e.get('kind') == 'intended' and e.get('channel') == 'rotation':
        return 'rotation'
    return None  # inert: compare routes it nowhere

idf = load('unit6-build/spec/intended-differences.json')
light = [e for e in idf['entries'] if e['object'].startswith('Light on ')]
glow_e = [e for e in idf['entries'] if e['object'].startswith('Glow run')]
assert len(light) == 28 and len({e['object'] for e in light}) == 28, len(light)
for e in light:
    want = [1841, 1872] if 'short step' in e['object'] else [1872, 1898]
    assert bucket(e) == 'removed' and e['channel'] == 'presence' \
        and e['span_gen'] == want, ('inert or wrong Light entry', e)
assert {e['object'] for e in glow_e} == {'Glow run | step original',
                                         'Glow run | house mean'}, glow_e
for e, g in zip(sorted(glow_e, key=lambda x: x['span_gen']),
                sorted(glow, key=lambda x: x['drawn_runs'][0])):
    assert bucket(e) == 'gen_only' and e['channel'] == 'presence' \
        and e['span_gen'] == list(g['drawn_runs'][0]), ('inert or wrong Glow entry', e)
assert 'glow_runs' in idf['must_fix']['MF6']
todo = open(os.path.join(ROOT, 'unit6-build/spec/TODO-FILL.tsv')).read()
assert 'light_sweep' not in todo, 'TODO light_sweep row still present'
print('intended Light removed=28 Glow gen_only=2 inert=0 TODO light_sweep rows 0')

# inert-entry plant: round-1 declaration shape must route nowhere and fail
plant = copy.deepcopy(light[0])
plant['kind'] = 'intended'; plant['channel'] = 'presence+color.alpha'
assert bucket(plant) is None, 'inert plant routed to a bucket'
print('hostile refused by name: inert intended/presence+color.alpha entry -',
      plant['object'], 'routes to no compare bucket')
plant2 = copy.deepcopy(glow_e[0]); plant2['kind'] = 'intended'
plant2['channel'] = 'presence+color.alpha'
assert bucket(plant2) is None, 'inert Glow plant routed to a bucket'
print('hostile refused by name: inert Glow gen_only flipped to intended -',
      plant2['object'], 'routes to no compare bucket')

for name, mutate in [
        ('duplicate glow id', lambda d: d['glow_runs']['items'].append(
            copy.deepcopy(d['glow_runs']['items'][0]))),
        ('alpha above 1', lambda d: d['glow_runs']['items'][0]['color_keys'][1][1].__setitem__(3, 1.5)),
        ('unknown tip id', lambda d: d['glow_runs']['items'][0].__setitem__('id', 'nope')),
        ('zero length', lambda d: d['glow_runs']['items'][0].__setitem__('length', 0)),
        ('missing center_keys', lambda d: d['glow_runs']['items'][0].pop('center_keys'))]:
    d = copy.deepcopy(ar); mutate(d)
    try:
        AL.plan_bend(d, sets['hubs'], tips)
    except AL.LayerError as e:
        print('hostile refused by name:', name, '-', str(e)[:90])
    else:
        raise AssertionError('hostile plant accepted: ' + name)
print('check OK glow=2 removed=28 gen_only=2 inert=0 hostile=7')
