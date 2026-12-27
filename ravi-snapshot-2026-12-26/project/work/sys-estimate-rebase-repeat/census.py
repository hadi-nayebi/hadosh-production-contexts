import collections, json, os, re, sys
OPS = os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, OPS)
import jobsdb  # gate's own family/predicate: one source of truth

d = json.load(open(os.path.join(OPS, 'jobs.json'))); jobs = d['jobs']
groups = collections.defaultdict(list)
for j in jobs:
    groups[jobsdb.estimate_family(j['id'])].append(j)
print('jobs', len(jobs), 'families with 2+ members',
      sum(1 for v in groups.values() if len(v) > 1))
stale = []
for j in jobs:
    if j['status'] in ('scheduled', 'held', 'running'):
        p = jobsdb.estimate_rebase_problem(j, jobs)
        if p:
            stale.append(p)
print('open stale siblings (gate predicate):', len(stale))
for s in stale:
    print(s)
for j in jobs:
    if re.match(r'U3-REBIND-C0\d-BEAD', j['id']):
        a, _f = jobsdb._job_actual_min(j)
        print(j['id'], 'est', j['est_min'], 'actual', round(a, 1),
              'ratio', round(a / j['est_min'], 2))
