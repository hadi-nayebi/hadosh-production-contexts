#!/usr/bin/env python3
"""U6-AXIS-DASH proof (plain Python, no Blender): fill vs reference dump + dashmath mirror."""
import copy, json, os, sys
import numpy as np
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(PROJ); sys.path.insert(0, 'kit'); sys.path.insert(0, 'origin-grid/stability/dashes')
import arrow_layer as AL, dashmath as dm

fill = json.load(open('unit6-build/spec-pending/u6-axis-dash-fill.json'))
items = fill['axis_dashes']['items']
plans = AL.plan_axis_dashes({'axis_dashes': fill['axis_dashes']})
print('plans', len(plans), [p['id'] for p in plans])
assert len(plans) == 3 and len(fill['replaces']) == 60

d = json.load(open('unit6-build/dump/v5g.json')); keys = d['keys']
mw = np.memmap('unit6-build/dump/v5g.mw.f32', dtype='<f4').reshape(2346, 617, 12)
col = np.memmap('unit6-build/dump/v5g.col.f32', dtype='<f4').reshape(2346, 617, 4)
pres = np.memmap('unit6-build/dump/v5g.pres.u8', dtype='u1').reshape(2346, 617)
idx = [keys.index(n) for n in fill['replaces']]
# census: all 60 drawn (alpha>0.001) somewhere in GEN C1 (v5g 1-674 maps into GEN 1-702)
drawn = ((pres[:674, idx] > 0) & (col[:674, idx, 3] > 0.001)).any(axis=0)
print('replaces drawn in C1', int(drawn.sum()), '/', len(idx)); assert drawn.all()

def cam_mat(f):
    C = np.eye(4); C[:3, :] = mw[f - 1, keys.index(d['camera_key'])].reshape(3, 4); return C

def judge_line(p, C, label):
    s, S, z, t = dm.screen_arc(np.array(p['start']), np.array(p['end']), C, n=4096)
    mask = dm.mask_screen(s, p['dash_px'], p['gap_px'], p['phase_px'])
    rs = dm.runs(mask, s, S, z)
    j = dm.judge(rs, p['dash_px'], p['gap_px'])
    ndash = sum(1 for r in rs if r[0] == 'dash')
    print(label, p['id'], 'dashes', ndash, 'arc_px', round(float(s[-1]), 1),
          'worst_dev', round(j['worst_dev'], 3), 'worst_gap', round(j['worst_gap'], 2),
          'gap_limit', round(2 * p['gap_px'], 2), 'width_px', p['width_px'])
    assert j['gap_ok'] and not j['bad'], (label, p['id'], j)
    assert p['width_px'] >= 1.5
    return ndash

for f in (350, 500, 650):   # v5g reference frames, camera static over axis life
    for p in plans: judge_line(p, cam_mat(f), 'ref f%d' % f)
# nearer camera: halfway to axis-0 centre, same rotation -> more dashes, same px sizes
C = cam_mat(500); centre = np.array(fill['reference']['axis-0']['centre'])
C2 = C.copy(); C2[:3, 3] = C[:3, 3] + (centre - C[:3, 3]) * 0.5
for p in plans:
    n0 = judge_line(p, C, 'ref-near-base')
    n1 = judge_line(p, C2, 'nearer-0.5x')
    print(p['id'], 'on-frame dash count', n0, '->', n1,
          '(arc doubles; on-frame count clips at frame edge)')
    assert n1 >= n0

# alpha keys vs dump (GEN->v5g inverse for sampled frames, hold insert skipped)
def gen(f): return f + (9 if f > 53 else 0) + (9 if f > 296 else 0) + (10 if f > 502 else 0)
for j, p in enumerate(plans):
    a = col[:, keys.index('Axis %d 0' % j), 3].astype(float)
    worst = 0.0
    for f in range(320, 672):
        g = gen(f)
        v = np.interp(g, [k[0] for k in p['alpha_keys']], [k[1] for k in p['alpha_keys']])
        worst = max(worst, abs(v - a[f - 1]))
    print(p['id'], 'alpha worst err', round(worst, 4)); assert worst <= 0.02

# hostile: every malformed shape refuses by name
def refuses(mut, label):
    bad = copy.deepcopy(fill['axis_dashes']); mut(bad)
    try:
        AL.plan_axis_dashes({'axis_dashes': bad})
    except AL.LayerError as e:
        print('refused', label, ':', str(e)[:90]); return
    raise AssertionError('accepted hostile ' + label)
refuses(lambda b: b['items'][0].update(dash_px=0), 'dash_px 0')
refuses(lambda b: b['items'][0].update(gap_px=float('nan')), 'gap NaN')
refuses(lambda b: b['items'][0].update(width_px=True), 'width bool')
refuses(lambda b: b['items'][0].update(extra=1), 'unknown key')
refuses(lambda b: b['items'][0].pop('material'), 'material missing')
refuses(lambda b: b['items'][1].update(id='axis-0'), 'duplicate id')
refuses(lambda b: b['items'][0].update(end=b['items'][0]['start']), 'zero length')
refuses(lambda b: b['items'][0].update(alpha_keys=[[10, 2.0]]), 'alpha >1')
refuses(lambda b: b.update(items=[]), 'empty items')
refuses(lambda b: b['items'][0].update(drawn_runs=[[699, 340]]), 'run reversed')
print('PROOF PASS')
