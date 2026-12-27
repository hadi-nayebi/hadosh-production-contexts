#!/usr/bin/env python3
"""REV-U5-ARCS-DASHES independent probes (plain Python, live spec)."""
import copy, json, math, sys
sys.path.insert(0, 'kit'); sys.path.insert(0, 'unit3-build')
a = json.load(open('unit5-build/spec/arrows.json'))
tips = {t['id']: t for t in a['tip_arrows']['items']}
print('tip ids', len(tips))

def runs_overlap(r1, r2):
    return [(max(s1, s2), min(e1, e2)) for s1, e1 in r1 for s2, e2 in r2 if max(s1, s2) <= min(e1, e2)]

# 1. arc window vs tip shaft drawn runs: hand-off overlap/gap per boat
for arc in a['arcs']['items']:
    t = tips[arc['id']]
    shaft_runs = t.get('shaft_drawn_runs') or t.get('drawn_runs')
    print('arc', arc['id'], 'arc_runs', arc['drawn_runs'], 'tip keys', [k for k in t if 'drawn' in k or 'run' in k],
          'shaft_runs', shaft_runs, 'overlap', runs_overlap(arc['drawn_runs'], shaft_runs or []))
    break
# all boats: shaft gap inside arc window?
bad = []
for arc in a['arcs']['items']:
    t = tips[arc['id']]
    sr = t.get('shaft_drawn_runs') or []
    ov = runs_overlap(arc['drawn_runs'], sr)
    if ov: bad.append((arc['id'], ov))
print('arc/shaft overlaps (double-drawn shaft):', bad)

# 2. dash/landed/glow/mean alpha endpoints vs drawn runs
for d in a['dashes']['items'][:1]:
    print('dash keys', sorted(d.keys()))
    print('dash alpha_keys', d.get('alpha_keys'), 'drawn', d.get('drawn_runs'))
for d in a['axis_dashes']['items']:
    print('landed', d['id'], 'color', [round(c,3) for c in d['color']], 'alpha', d['alpha_keys'], 'drawn', d['drawn_runs'],
          'len', round(math.dist(d['start'], d['end']), 6))
m = a['mean_arrow']
print('mean keys', sorted(m.keys()))
print('mean drawn', m['drawn_runs'], 'shaft_d', m['shaft_d'], 'head', m['head_len'], m['head_base_d'])
print('mean shaft_color first/last', m['shaft_color_keys'][0], m['shaft_color_keys'][-1])
print('mean head_color first/last', m['head_color_keys'][0], m['head_color_keys'][-1])
g = a['glow_runs']['items'][0]
print('glow keys', sorted(g.keys()), 'drawn', g.get('drawn_runs'), 'radius', g.get('radius'))
print('common radius', a['arcs']['common']['radius'], 'diameter', 2*a['arcs']['common']['radius'])
# tip shaft diameters for comparison
print('tip shaft_d sample', [(t['id'], t.get('shaft_d')) for t in list(tips.values())[:3]])

# 3. screen-floors classification of the new built names
import check_screen_floors as csf
names = ['Arc | canoe', 'Dash | canoe', 'Glow run | canoe', 'Common run',
         'Mean • shaft', 'Mean • head', 'Axis dash | landed-size-plus',
         'Arc | canoe | start', 'Dash | canoe | mid']
for n in names:
    print('classify', repr(n), '->', csf.classify(n), 'scan', bool(csf.SCAN.search(n)))

# 4. unseen-key plants against plan_layer (builder consumer)
import arrow_layer
spec = json.load(open('unit5-build/spec/arrows.json'))
sets = json.load(open('unit5-build/spec/sets.json'))
def try_plan(mut, label):
    s = copy.deepcopy(spec); mut(s)
    try:
        arrow_layer.plan_layer(s, sets)
        print('plant', label, '-> ACCEPTED (no refusal)')
    except Exception as e:
        print('plant', label, '-> refused:', str(e)[:160])
try_plan(lambda s: s['arcs']['items'][0].update(radius_px=2.0), 'arc unknown key radius_px')
try_plan(lambda s: s['axis_dashes']['items'][0].update(colour=[1,0,0,1]), 'landed unknown key colour')
try_plan(lambda s: s['glow_runs']['items'][0].update(width_px=2.0), 'glow unknown key width_px')
try_plan(lambda s: s['mean_arrow'].update(head_d=0.03), 'mean unknown key head_d')
try_plan(lambda s: s['arcs'].update(itemz=[]), 'arcs unknown section key itemz')
