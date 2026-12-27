import json, os, shutil, sys, tempfile
sys.path.insert(0, 'kit'); import arrow_layer as AL
src = 'unit5-build/spec'; td = tempfile.mkdtemp(prefix='rev-u5a3d2-'); sp = os.path.join(td, 'spec'); shutil.copytree(src, sp)
for extra in ('spec-hub-fill.json',):
    if os.path.exists('unit5-build/' + extra): shutil.copy('unit5-build/' + extra, td)
A = json.load(open(sp + '/arrows.json')); it = A['tip_arrows']['items'][0]
print(it['id'], 'drawn_runs', it['drawn_runs'])
runs = it['drawn_runs']
gap = next(((a[1] + 1, b[0] - 1) for a, b in zip(runs, runs[1:]) if b[0] - a[1] > 2), None)
print('hidden gap', gap)
def case(name, mut):
    B = json.loads(json.dumps(A)); mut(B['tip_arrows']['items'][0]); json.dump(B, open(sp + '/arrows.json', 'w'))
    try: AL.plan_layer(sp); print('ACCEPTED', name)
    except Exception as e: print('REFUSED', name, '->', str(e)[:160])
if gap:
    X = gap[0]
    case('hub switch inside hidden gap, no slide', lambda i: (i.pop('tail_slides'), i.__setitem__('hub_spans', [[1, X, 'Hub | local'], [X + 1, 3380, 'Hub | distant']])))
# known-bad: switch at 930 while drawn
case('hub switch at 930 while drawn, no slide', lambda i: (i.pop('tail_slides'), i.__setitem__('hub_spans', [[1, 929, 'Hub | local'], [930, 3380, 'Hub | distant']])))
shutil.rmtree(td)
