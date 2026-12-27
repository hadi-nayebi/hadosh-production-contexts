import json, re, sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb
F = jobsdb.estimate_family
ok = []
def eq(a, b, want=True):
    got = F(a) == F(b)
    ok.append(got == want); print('PASS' if got == want else 'FAIL', a, '==' if want else '!=', b, F(a), F(b))
eq('DAILY-U3-C1', 'DAILY-U3-C2-2')                 # chunk-at-end bare vs chunk+round
eq('U3-C1-C2-X', 'U3-C3-C4-X-2')                   # two chunk tokens + round
eq('REV-U3-REBIND-C01-BEAD-2', 'REV-U3-REBIND-C05-BEAD')  # review family internally together
eq('REV-U3-REBIND-C01-BEAD-2', 'U3-REBIND-C05-BEAD', False)
eq('U3-REBIND-C01-BEAD-99', 'U3-REBIND-C05-BEAD')  # round boundary 99
eq('U3-REBIND-C01-BEAD-100', 'U3-REBIND-C05-BEAD', False)  # named limit 100
eq('X-C1-2-3', 'X-C2', False)                      # stacked round: check live below
# predicate plants: sibling done actual 37.4 est 15
sib = dict(id='U3-REBIND-C01-BEAD', status='done', est_min=15,
           started_at='2026-12-26T06:00:00-05:00', finished_at='2026-12-26T06:37:24-05:00')
def cand(**kw):
    d = dict(id='U3-REBIND-C03-BEAD-2', status='scheduled', est_min=30); d.update(kw); return d
for name, c, want in [
    ('stale chunk+round named', cand(), True),
    ('est==actual passes', cand(est_min=37.4), False),
    ('est just under named', cand(est_min=37.3), True),
    ('reason exempts', cand(est_rebase_reason='chunk 3 measurably smaller'), False),
    ('held stale named', cand(status='held'), True)]:
    got = jobsdb.estimate_rebase_problem(c, [sib, c]) is not None
    ok.append(got == want); print('PASS' if got == want else 'FAIL', name, got)
# launch transition via real write edge on a temp register copy
import copy, os, tempfile
CP = dict(scope='single', boundary='in scope: probe; out of scope: rest',
          reference='r', known_bad='k', live_shape='l')
def full(**kw):
    d = dict(type='build', status='held', worker='probe', kind='video',
             started_at='2026-12-26T06:00:00-05:00', long_reason='one honest session, queues included',
             claim_proof=copy.deepcopy(CP), hold='probe hold reason',
             code_done=dict(derived=[], derived_none='p', hostile=[], hostile_na='p'))
    d.update(kw); return d
prev = [full(**sib), full(**cand(status='held'))]
fd, path = tempfile.mkstemp(suffix='.json')
os.write(fd, json.dumps({'requests': [], 'jobs': prev}).encode()); os.close(fd)
try:
    jobsdb.update(lambda d: d['jobs'][1].update(status='running'), path=path)
    print('FAIL held->running stale chunk+round accepted'); ok.append(False)
except Exception as e:
    good = 'estimate-rebase' in str(e); ok.append(good)
    print('PASS' if good else 'FAIL', 'held->running refused:', str(e)[:110])
finally:
    os.unlink(path)
# live shapes: stacked rounds / 3-digit rounds / chunk+round ids present?
d = json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))
ids = [j['id'] for j in d['jobs']]
print('live stacked-round ids', [i for i in ids if re.search(r'-\d+-\d+$', i)])
print('live 3-digit-round ids', [i for i in ids if re.search(r'-\d{3,}$', i)][:10])
print('live chunk+round ids', [i for i in ids if re.search(r'-C\d{1,2}(-[A-Z]+)*-\d{1,2}$', i)])
print('ALL PASS' if all(ok) else 'FAILURES', len(ok))
