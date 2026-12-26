import sys, json, math
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import drift_check as dc

TOLD = 1798232100.0  # ~2026-12-25 16:15 EST epoch-ish
fails = []
def check(name, cond, extra=''):
    print(('PASS' if cond else 'FAIL'), name, extra)
    if not cond: fails.append(name)

def ctx(items, render=None, state=None):
    return {'promises': {'items': items},
            'render': render if render is not None else {'job': 'RENDER-U2', 'finish': TOLD + 3600},
            'state': state or {}}

def est(**kw):
    p = {'id': 'P-X', 'kind': 'estimate', 'status': 'open', 'tracks': 'render',
         'job': 'RENDER-U2', 'told_finish': TOLD, 'what': 'preview'}
    p.update(kw); return p

# reference: drift 60 min, streak 1 -> fires
c = ctx([est()], state={'estimate_off': {f'P-X@{TOLD}': 1}})
out = dc.r_estimate(c)
check('reference fires', len(out) == 1 and 'runs in a row' in str(out), str(out)[:120])
# done / other-job silent, no streak
for name, p in [('done silent', est(status='done')), ('closed silent', est(status='closed')),
                ('other-job silent', est(job='RENDER-U1'))]:
    c = ctx([p]); out = dc.r_estimate(c)
    check(name, out == [] and c['_next']['estimate_off'] == {}, str(out)[:80])
# told shapes: named finding, never raise
bad_told = [True, False, float('inf'), float('-inf'), float('nan'), 'garbage', None, -5, 0,
            10**30, 10**400, -(10**400), 10**5000, -(10**5000), [10**5000], {'a': 10**5000},
            '9'*5000, '99999999999', '~16:15 EST (estimate), told 13:43', '', '\ud800bad']
for v in bad_told:
    try:
        out = dc.r_estimate(ctx([est(told_finish=v)]))
        check(f'told {type(v).__name__} #{bad_told.index(v)} named', len(out) == 1, str(out)[:100])
    except Exception as e:
        check(f'told {type(v).__name__} #{bad_told.index(v)} named', False, f'RAISED {type(e).__name__}: {e}')
# told epoch int/float/ISO judged (streak key, no finding at streak 0->1... drift fires only at >=2)
for v in [int(TOLD), TOLD, '2026-12-25T16:15:00-05:00']:
    c = ctx([est(told_finish=v)]); out = dc.r_estimate(c)
    check(f'told judged {v!r:.30}', out == [] and len(c['_next']['estimate_off']) == 1, str(out)[:80])
# meas shapes: never raise, never false-fire
for field in ('finish', 'finish_effective'):
    for v in [True, float('inf'), float('nan'), 10**400, -(10**5000), 'x', -1, 0, [1], {'a':1}]:
        try:
            out = dc.r_estimate(ctx([est()], render={'job': 'RENDER-U2', field: v},
                                     state={'estimate_off': {f'P-X@{TOLD}': 5}}))
            check(f'meas {field}={type(v).__name__} no false fire', out == [], str(out)[:80])
        except Exception as e:
            check(f'meas {field}={type(v).__name__}', False, f'RAISED {type(e).__name__}: {e}')
# finish_effective None falls back to finish
c = ctx([est()], render={'job': 'RENDER-U2', 'finish_effective': None, 'finish': TOLD + 3600},
        state={'estimate_off': {f'P-X@{TOLD}': 1}})
check('finish_effective None fallback fires', len(dc.r_estimate(c)) == 1)
# streak shapes reset, never raise / never format huge
for v in [10**400, 10**5000, -3, True, 'x', 2.5, None, [1]]:
    try:
        c = ctx([est()], state={'estimate_off': {f'P-X@{TOLD}': v}})
        out = dc.r_estimate(c)
        check(f'streak {type(v).__name__} resets', out == [] and list(c['_next']['estimate_off'].values()) == [1], str(out)[:80])
    except Exception as e:
        check(f'streak {type(v).__name__}', False, f'RAISED {type(e).__name__}: {e}')
# id/what/job huge shapes in named findings
for name, p in [('huge id', est(id=10**5000, told_finish=10**400)),
                ('huge what', est(what=10**5000, id=None, told_finish='x')),
                ('list id huge member', est(id=[10**5000], told_finish='x')),
                ('no id/what', est(id=None, what=None, told_finish='x')),
                ('huge job', est(job=10**5000))]:
    try:
        out = dc.r_estimate(ctx([p]))
        check(name + ' named', len(out) == 1, str(out)[:110])
    except Exception as e:
        check(name, False, f'RAISED {type(e).__name__}: {e}')
# finish_lo/hi huge: range dropped, finding still fires
c = ctx([est()], render={'job': 'RENDER-U2', 'finish': TOLD + 3600,
                          'finish_lo': 10**5000, 'finish_hi': float('inf')},
        state={'estimate_off': {f'P-X@{TOLD}': 1}})
check('huge lo/hi range dropped, fires', len(dc.r_estimate(c)) == 1)
# live promises: E-0155 silent, P-1328 judged
live = json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/promises.json'))
c = {'promises': live, 'render': {'job': 'RENDER-U2', 'finish': TOLD}, 'state': {}}
out = dc.r_estimate(c)
check('live no E-0155 finding', not any('E-0155' in str(o) for o in out), str(out)[:120])
check('live P-1328 judged (streak keys)', len(c['_next']['estimate_off']) >= 1, str(c['_next'])[:160])
print('FAILURES:', fails if fails else 'none')
sys.exit(1 if fails else 0)
