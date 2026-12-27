import json, collections, sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import redo_chain
jobs = json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))['jobs']
keys = collections.Counter(k for j in jobs for k in j if 'decision' in k.lower() or 'rescope' in k.lower() or 'redesign' in k.lower())
canon = {'rescope_decision', 'redesign_decision'}
outside = {k: v for k, v in keys.items() if k not in canon}
print('decision-like keys', dict(keys))
print('count_outside', sum(outside.values()), outside)
for name, j in [('closure_decision string', {'closure_decision': 'closed because the cause is gone now'}),
                ('rescopeDecision camel', {'rescopeDecision': 'rescope because the cause is gone'}),
                ('dict cause-only', {'rescope_decision': {'cause': 'the named removed cause here'}}),
                ('dict decision int', {'rescope_decision': {'decision': 123456789012}}),
                ('dict removed_cause only', {'redesign_decision': {'removed_cause': 'the named removed cause here'}})]:
    print(name, 'decision_ok', redo_chain.decision_ok(j))
for id_ in ('CHUNK-MAP-3', 'RQ-FLAMENCO-TRIAL-3', 'SKILL-CHECKS-IN-SKILLS-2'):
    j = [x for x in jobs if x['id'] == id_][0]
    print(id_, j['status'], 'decision_ok', redo_chain.decision_ok(j))
print('capped', sorted(redo_chain.capped_chains(jobs)))
