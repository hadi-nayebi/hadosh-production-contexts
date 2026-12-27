import json, collections, re, sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import redo_chain as R
d = json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))
jobs = d['jobs']
print('register jobs', len(jobs))
ids = collections.Counter(j.get('id') for j in jobs if isinstance(j, dict))
print('duplicate ids', {k:v for k,v in ids.items() if v>1})
keys = collections.Counter()
for j in jobs:
    for k in j:
        if re.search(r'supersed|redesign|rescope|closure|closed', k, re.I):
            keys[k] += 1
print('closure-ish keys', dict(keys))
claimed = {'superseded_by','redesign_of','rescope_decision','redesign_decision'}
outside = {k:v for k,v in keys.items() if k not in claimed}
print('count_outside', sum(outside.values()), outside)
sup = [j for j in jobs if j.get('status')=='superseded']
print('superseded status jobs', len(sup))
shapes = collections.Counter(type(j.get('superseded_by')).__name__ for j in sup)
print('superseded_by shapes on superseded', dict(shapes))
by = {j['id']:j for j in jobs if j.get('id')}
dangling = [j['id'] for j in sup if isinstance(j.get('superseded_by'),str) and j['superseded_by'] not in by]
print('dangling superseded_by', len(dangling), dangling[:10])
padded = [j['id'] for j in jobs if isinstance(j.get('superseded_by'),str) and j['superseded_by'] != j['superseded_by'].strip()]
print('padded superseded_by', padded)
print('status spellings', dict(collections.Counter(j.get('status') for j in jobs)))
print('verdict buckets', dict(collections.Counter(R.verdict_bucket(j.get('method_verdict')) for j in jobs)))
# every 2+ shortcut chain: closure reading
for base, items in sorted(R.chains(jobs).items()):
    st = R.chain_state(items, jobs)
    if st['n_shortcut'] >= 2:
        latest = st['latest']; succ = by.get(latest.get('superseded_by') or '')
        print(base, 'shortcuts', st['n_shortcut'], 'capped', st['capped'], 'closure', st['closure'],
              'latest', latest['id'], latest.get('status'), latest.get('method_verdict'),
              'succ', (succ['id'], succ.get('status'), succ.get('method_verdict')) if succ else None,
              'decision_on', [j['id'] for j in items if R.decision_ok(j)])
print('capped now', sorted(R.capped_chains(jobs)))
