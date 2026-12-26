"""FA-J32 proof (plain Python, no Blender). For every dashed line in the Unit 5/6 dash windows, on
every dumped frame: screen-constant dashes (new) vs the fixed-count build (current).
PASS = every interior dash and gap within +-25% of target px and no gap > 2x target gap.
Usage: python3 proof.py [fd-u5.json] [fd-u6.json]   (defaults: checks-baseline dumps; rerun on the
apply-session dumps of v8b / v6 to re-prove after the coordinate fixes)."""
import json, sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
from dashmath import *
B = '/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/'
N_SAMPLES = 4096
AX_DASH, AX_GAP = 20.0, 16.0   # dashed axes: their own current look (measure_axes.py: U5 landed 19.9/16.4 px, U6 f329 20.2/16.4 px)
DASH_PX, GAP_PX = 50.0, 41.0          # = the look at f1645, first frame the U5 dashes draw (51.5/42.0 px median)
W = json.load(open(B + 'u5-windows-v7fixed.json'))
fd5 = sys.argv[1] if len(sys.argv) > 1 else B + 'checks-baseline/fd-u5.json'
fd6 = sys.argv[2] if len(sys.argv) > 2 else B + 'checks-baseline/fd-u6.json'

def first(dct):
    for k in sorted(dct, key=int):
        if dct[k]: return dct[k]

def median_L(d, O, key):
    return float(np.median([np.linalg.norm(np.array(a[key]['tip']) - O) for a in d['arrows'].values() if a.get(key)]))

def axis_lines(O, g, L, span=1.5, ndash=20, duty=.55):
    """three dashed axes through O, each split at O into two half-rays (anchor = O, gap centred on O
    exactly like the current pattern centre (i+.5)*step)."""
    out = []
    for nm in ('ax', 'ay', 'az'):
        a = np.array(g[nm]) / np.linalg.norm(g[nm])
        for sg in (1, -1):
            out.append(dict(name='axis %s %+d' % (nm, sg), a=O, b=O + sg * a * span * L,
                            fixed=('axis', ndash // 2, duty), phase=AX_GAP / 2, dash=AX_DASH, gap=AX_GAP))
    return out

def run(dump, lines, f0, f1, label):
    d = json.load(open(dump))
    lens, sensor = d['lens'], d['sensor']
    frames = [k for k in sorted(d['camera'], key=int) if f0 <= int(k) <= f1]
    rep = dict(label=label, dump=dump, frames=[int(frames[0]), int(frames[-1])], n_frames=len(frames),
               lines=len(lines), new=dict(worst_dev=0., worst_gap=0., fails=[]), cur=dict(worst_gap=0., worst_dash=0., min_dash=1e9),
               max_sample_px=0.)
    for k in frames:
        M = d['camera'][k]
        for ln in lines:
            s, S, z, t = screen_arc(ln['a'], ln['b'], M, n=N_SAMPLES, lens=lens, sensor=sensor)
            DP, GP = ln.get('dash', DASH_PX), ln.get('gap', GAP_PX)
            vis = z > NEAR
            if vis.sum() > 1:
                dd = np.diff(s); rep['max_sample_px'] = max(rep['max_sample_px'], float(dd.max()) / DP)
            # new
            j = judge(runs(mask_screen(s, DP, GP, ln.get('phase', 0.)), s, S, z), DP, GP)
            rep['new']['worst_dev'] = max(rep['new']['worst_dev'], j['worst_dev'])
            rep['new']['worst_gap'] = max(rep['new']['worst_gap'], j['worst_gap'])
            rep['limit_gap'] = 2 * GP
            if j['bad'] or not j['gap_ok']:
                rep['new']['fails'].append((int(k), ln['name'], j['bad'][:3], round(j['worst_gap'], 1)))
            # current fixed-count
            kind, n, duty = ln['fixed']
            if kind == 'shaft': m = mask_fixed(t, n, duty)
            else: m = np.mod(t * n - (.5 - duty / 2), 1.0) < duty
            for kd, L, cl, end in runs(m, s, S, z):
                if cl or end: continue
                if kd == 'gap': rep['cur']['worst_gap'] = max(rep['cur']['worst_gap'], L)
                else:
                    rep['cur']['worst_dash'] = max(rep['cur']['worst_dash'], L); rep['cur']['min_dash'] = min(rep['cur']['min_dash'], L)
    rep['PASS'] = not rep['new']['fails'] and rep['max_sample_px'] <= 0.10
    rep['new']['fails'] = rep['new']['fails'][:10]
    for kk in ('worst_dev', 'worst_gap'): rep['new'][kk] = round(rep['new'][kk], 3)
    for kk in rep['cur']: rep['cur'][kk] = round(rep['cur'][kk], 1)
    rep['max_sample_px'] = round(rep['max_sample_px'], 2)
    return rep

reports = []
# 1) U5 straight-shaft dashes f1644-1871: shafts static from f1601 (g3 builds the dashes from f1600 ends)
d5 = json.load(open(fd5))
shafts = [dict(name='dash ' + b, a=np.array(a['1601']['tail']), b=np.array(a['1601']['tip']),
               fixed=('shaft', 14, .55), phase=GAP_PX / 2) for b, a in d5['arrows'].items() if a.get('1601')]
# anchor: measured from the tail; phase so the pattern is locked at FAR (a dash starts at FAR, as now)
for sh in shafts: sh['phase'] = 0.
reports.append(run(fd5, shafts, W['DASH_IN'][0], W['DASH_OUT'][1], 'U5 straight-line dashes'))
# 2) U5 landed dashed axes f3075-3236 through O on the grid axes (span 1.5 L, 20 dashes)
g5 = first(d5['grids']['Origin grid']); O5 = np.array(g5['origin'])
reports.append(run(fd5, axis_lines(O5, g5, median_L(d5, O5, '3233')), 3075, 3236, 'U5 landed dashed axes'))
# 3) U6 dashed axis rods f326-1348 through O on the grid axes
d6 = json.load(open(fd6))
g6 = first(d6['grids']['Origin grid']); O6 = np.array(g6['origin'])
reports.append(run(fd6, axis_lines(O6, g6, median_L(d6, O6, '1')), 326, 1348, 'U6 dashed axis rods'))
for r in reports:
    print('%-26s %s frames %d-%d (%d) lines %d | NEW worst dev %.0f%% worst gap %.1f px (limit %.0f) sample %.2f of dash | CURRENT gap max %.1f px, dash %.1f-%.1f px'
          % (r['label'], 'PASS' if r['PASS'] else 'FAIL', *r['frames'], r['n_frames'], r['lines'], 100 * r['new']['worst_dev'],
             r['new']['worst_gap'], r['limit_gap'], r['max_sample_px'], r['cur']['worst_gap'], r['cur']['min_dash'], r['cur']['worst_dash']))
    for f in r['new']['fails'][:5]: print('   fail', f)
json.dump(dict(dash_px=DASH_PX, gap_px=GAP_PX, reports=reports), open(__file__.rsplit('/', 1)[0] + '/proof-result.json', 'w'), indent=1, default=str)
print('OVERALL', 'PASS' if all(r['PASS'] for r in reports) else 'FAIL')
