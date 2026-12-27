"""REV-U6-LIGHT-SWEEP independent probe (plain python, no Blender).
Run from PROJ: python3 work/rev-u6-light-sweep/probe.py
Checks per glow_run, every frame in drawn_runs:
- alpha LINEAR interp (kit _key_color): endpoints 0, max per-frame step, peak
- centre via kit _eval_tip_curve; tube ends centre +- length/2 * unit(tip-centre)
  (kit build_bend aims root at tip): end overshoot past tip, back-end behind
  start point (hub for house mean; mean tip for step original), centre speed
- tip/start motion over span; census glow ids vs tip ids; unseen spelling plant
"""
import copy, json, math, os, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL
def load(p): return json.load(open(os.path.join(ROOT, p)))
ar = load('unit6-build/spec/arrows.json'); sets = load('unit6-build/spec/sets.json')
tips = AL.plan_tip_arrows(ar, sets['hubs']); by = {t['id']: t for t in tips}
bend = AL.plan_bend(ar, sets['hubs'], tips)
print('tip_ids', len(by), 'glow_ids', [g['id'] for g in bend['glow']])
starts = {'step original': lambda f: AL.tip_at(by['mean'], f),
          'house mean': lambda f: tuple(sets['hubs']['Hub | local'])}
for g in bend['glow']:
    a, b = g['drawn_runs'][0]
    alphas, centres, overs, behind, speeds = [], [], [], [], []
    for f in range(a, b + 1):
        ks = g['color_keys']
        al = None
        for (f0, c0), (f1, c1) in zip(ks, ks[1:]):
            if f0 <= f <= f1:
                al = c0[3] + (c1[3] - c0[3]) * (f - f0) / (f1 - f0); break
        alphas.append(al)
        c = tuple(AL._eval_tip_curve(g['center_curves'][ax], f) for ax in 'xyz')
        tip = AL.tip_at(g['tip'], f); st = starts[g['id']](f)
        d = tuple(tip[i] - c[i] for i in range(3)); ln = math.sqrt(sum(x * x for x in d))
        u = tuple(x / ln for x in d)
        end = tuple(c[i] + u[i] * g['length'] / 2 for i in range(3))
        back = tuple(c[i] - u[i] * g['length'] / 2 for i in range(3))
        axis = tuple(tip[i] - st[i] for i in range(3)); path = math.sqrt(sum(x * x for x in axis))
        au = tuple(x / path for x in axis)
        overs.append(sum((end[i] - tip[i]) * au[i] for i in range(3)))
        behind.append(sum((st[i] - back[i]) * au[i] for i in range(3)))
        if centres: speeds.append(math.dist(c, centres[-1]))
        centres.append(c)
    tip_move = math.dist(AL.tip_at(g['tip'], a), AL.tip_at(g['tip'], b))
    start_move = math.dist(starts[g['id']](a), starts[g['id']](b))
    print(g['id'], 'span', a, b, 'alpha_endpoints', alphas[0], alphas[-1],
          'peak', round(max(alphas), 6),
          'max_step', round(max(abs(y - x) for x, y in zip(alphas, alphas[1:])), 6),
          'end_overshoot_max', round(max(overs), 6),
          'back_behind_start_max', round(max(behind), 6),
          'centre_speed_max', round(max(speeds), 6),
          'centre_travel', round(sum(speeds), 6),
          'tip_move', round(tip_move, 6), 'start_move', round(start_move, 6),
          'shaft_d', g['tip']['shaft_d'], 'length', g['length'])
# unseen spelling plants (not in builder's 5): case variant + double space + trailing space
for plant in ('STEP ORIGINAL', 'step  original', 'house mean '):
    d = copy.deepcopy(ar); d['glow_runs']['items'][0]['id'] = plant
    try:
        AL.plan_bend(d, sets['hubs'], tips); print('plant ACCEPTED', repr(plant))
    except AL.LayerError as e:
        print('plant refused_by_name', repr(plant), '-', str(e)[:80])
# alpha plant: NaN / bool-ish shapes in color_keys
for name, val in [('alpha NaN', float('nan')), ('length inf', float('inf'))]:
    d = copy.deepcopy(ar)
    if 'alpha' in name: d['glow_runs']['items'][0]['color_keys'][1][1][3] = val
    else: d['glow_runs']['items'][0]['length'] = val
    try:
        AL.plan_bend(d, sets['hubs'], tips); print('plant ACCEPTED', name)
    except Exception as e:
        print('plant refused_by_name', name, '-', type(e).__name__, str(e)[:80])
print('probe done')
