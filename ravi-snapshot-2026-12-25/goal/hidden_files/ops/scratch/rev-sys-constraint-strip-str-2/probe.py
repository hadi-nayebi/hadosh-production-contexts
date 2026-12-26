import sys, json, os, tempfile, copy
sys.path.insert(0, os.path.abspath('.'))
import constraint_panel as cp
reg = json.load(open('jobs.json')); live_pr = json.load(open('promises.json'))
res = []
def run(name, items, expect_what=None, expect_problem=None, raw=None, nw=None):
    fd, p = tempfile.mkstemp(suffix='.json'); os.close(fd)
    json.dump(raw if raw is not None else {'items': items}, open(p, 'w'))
    r = copy.deepcopy(reg); r.setdefault('deliverables', {})
    if nw is None: r['deliverables'].pop('next_watchable', None)
    else: r['deliverables']['next_watchable'] = nw
    try:
        h = cp.headline(r, promises_path=p); cp.lines(dict(cp.metrics(r) if False else {}, headline=h)) if False else None
        w = (h['next'] or {}).get('what'); pb = h['problem']
        ok = (w == expect_what) and ((pb is None) if expect_problem is None else (pb is not None and expect_problem in pb))
    except Exception as e:
        ok = False; w = pb = f'RAISE {type(e).__name__}: {e}'[:120]
    res.append(ok); print('PASS' if ok else 'FAIL', name, '|', w, '|', (pb or '')[:100])
T = '2026-12-25T16:15:00-05:00'; T2 = '2026-12-25T18:00:00-05:00'
base = lambda **k: dict(dict(id='X', what='W', status='open', watchable=True, watch_at=T, kind='estimate'), **k)
# live
run('live minus next_watchable', live_pr.get('items'), expect_what=[i for i in live_pr['items'] if i.get('id')=='P-1328-U2-PREVIEW'][0]['what'])
for kind in ['estimate', 'promise', 'Estimate', None, 7, 'other']:
    run(f'kind={kind!r} open watchable', [base(kind=kind)], 'W')
for st, exp, pb in [('done', None, None), ('closed', None, None), (' Open ', 'W', None), ('OPEN', 'W', None), ('late', None, 'not open'), (None, None, 'not open'), (5, None, 'not open'), ('Done', None, None)]:
    run(f'status={st!r}', [base(status=st)], exp, pb)
for wv, exp, pb in [(False, None, None), (None, None, None), ('yes', None, 'not true'), (1, None, 'not true'), (0, None, None)]:
    run(f'watchable={wv!r}', [base(watchable=wv)], exp, pb)
# time precedence
run('watch_at wins over due', [base(watch_at=T2, due=T)], 'W')
it = base(); it.pop('watch_at'); it['due'] = T; run('due fallback', [it], 'W')
it = base(); it.pop('watch_at'); it['told_finish'] = T; run('told_finish fallback', [it], 'W')
it = base(watch_at='garbage', due=T); run('bad watch_at falls to due, named', [it], 'W', 'not a usable time')
for bad in [float('inf'), 10**400, True, [1], {}, -5, 0, 'x'*6000]:
    it = base(watch_at=bad) if not isinstance(bad, float) else base(watch_at=bad)
    try: json.dumps(it)
    except Exception: pass
    run(f'watch_at={str(bad)[:12]} only', [it], None, 'usable')
it = base(); it.pop('watch_at'); run('no time at all', [it], None, 'no usable what/time')
run('what empty', [base(what='')], None, 'no usable what/time')
run('what int', [base(what=3)], None, 'no usable what/time')
# earliest across kinds
run('earliest across kinds', [base(id='A', what='LATE', watch_at=T2, kind='promise'), base(id='B', what='EARLY', watch_at=T, kind='estimate')], 'EARLY')
# containers
run('items None', None, None, 'items', raw={'items': None})
run('promises {}', None, None, 'items', raw={})
run('promises list', None, None, 'items', raw=[1])
run('entry str', ['x'], None, 'not an object')
# huge id
lab=cp._safe_label(10**5000); ok='bits' in lab; res.append(ok); print('PASS' if ok else 'FAIL','safe_label 10**5000 |',lab)
run('huge id 10**400', [base(id=10**400, status='late')], None, 'bits')
# next_watchable present wins, no promise read problems
run('string next_watchable wins', [base(what='P')], 'NW', None, nw='NW')
print(f'{sum(res)}/{len(res)} PASS')
