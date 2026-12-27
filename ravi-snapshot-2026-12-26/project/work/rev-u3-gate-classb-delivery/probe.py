"""REV-U3-GATE-CLASSB-DELIVERY probe: honest live c04 judge + plants (in-memory rec mutations)."""
import copy, json, os, sys
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'draft'))
import film_gate as fg

folder = fg.chunk_folder('u3', 'c04')
bind, why = fg.manifest_binding(folder)
assert bind, why
checks, _ = fg.read_checks(folder)
c = checks['unit-gate']
rec = json.load(open(os.path.join(folder, fg.CLASSIFICATION)))
results = []

def judge(name, r, expect_ok, needle=None):
    bad, note = fg.classified_unit_gate('u3', 'c04', c, bind, rec=r)
    ok = (not bad) if expect_ok else bool(bad)
    if needle and not expect_ok:
        ok = ok and any(needle in b for b in bad)
    results.append((name, ok, bad or [note]))
    print(('PASS' if ok else 'FAIL'), name, '->', (bad or [note])[0][:160])

# honest live record, real gate re-run
judge('honest live c04 19B+5C admits', copy.deepcopy(rec), True)
# missing pair (needs re-run coverage)
r = copy.deepcopy(rec); r['pairs'] = r['pairs'][1:]
judge('missing pair refuses', r, False, 'unclassified pair')
# invented pair
r = copy.deepcopy(rec); r['pairs'].append({'card': 'Rim | invented', 'point': 'Map pin | kayak',
                                           'class': 'B', 'reason': 'plant'})
judge('invented pair refuses', r, False, 'not a pair the gate reports')
# class A / D / lowercase b
for cls in ('A', 'D', 'b'):
    r = copy.deepcopy(rec); r['pairs'][0]['class'] = cls
    judge('class %s refuses' % cls, r, False)
# wrong chunk / stale binding / judgment not pending / gate sha stale
r = copy.deepcopy(rec); r['chunk'] = 'c03'
judge('wrong chunk refuses', r, False, 'another chunk')
r = copy.deepcopy(rec); r['manifest_sha256'] = '0' * 64
judge('stale manifest binding refuses', r, False, 'older draft')
r = copy.deepcopy(rec); r['judgment'] = 'accepted'
judge('judgment not pending-hadi refuses', r, False, 'pending-hadi')
r = copy.deepcopy(rec); r['gate_script_sha256'] = '0' * 64
judge('gate edited after classification refuses', r, False, 'edited after classification')
# overlap pair relabelled C; flagged pair relabelled B
r = copy.deepcopy(rec)
b = next(p for p in r['pairs'] if p['class'] == 'B'); b['class'] = 'C'
judge('overlap as C refuses', r, False, 'not B')
r = copy.deepcopy(rec)
cc = next(p for p in r['pairs'] if p['class'] == 'C'); cc['class'] = 'B'
judge('flagged as B refuses', r, False, 'not C')
# hostile shapes: pairs dict, pair class list (unhashable-ish), reason empty, dup pair
r = copy.deepcopy(rec); r['pairs'] = {'a': 1}
judge('pairs dict refuses', r, False)
r = copy.deepcopy(rec); r['pairs'][0]['class'] = ['B']
judge('class list refuses', r, False)
r = copy.deepcopy(rec); r['pairs'][0]['reason'] = '  '
judge('empty reason refuses', r, False, 'no reason')
r = copy.deepcopy(rec); r['pairs'].append(dict(r['pairs'][0]))
judge('duplicate pair refuses', r, False, 'twice')
# settled-tight failing pair labelled C (synthetic gate): vocabulary gap probe
real_rerun = fg._rerun_gate
fg._rerun_gate = lambda s, d, m: ({'verdict': 'FAIL',
    'rows': [{'code': 'G11', 'ok': False}],
    'g11': {'failing': [{'card': 'Rim | x', 'point': 'Map pin | y',
                         'settled': {'gap_px': 3.0, 'frame': 2500}, 'moving': None}],
            'flagged': []}}, None)
r = copy.deepcopy(rec)
r['pairs'] = [{'card': 'Rim | x', 'point': 'Map pin | y', 'class': 'C', 'reason': 'plant'}]
bad, note = fg.classified_unit_gate('u3', 'c04', c, bind, rec=r)
print('INFO settled-tight(3px) failing as C ->', 'ADMITTED' if not bad else bad)
fg._rerun_gate = real_rerun

fails = [n for n, ok, _ in results if not ok]
print('PROBE %d/%d PASS' % (len(results) - len(fails), len(results)), fails or '')
sys.exit(1 if fails else 0)
