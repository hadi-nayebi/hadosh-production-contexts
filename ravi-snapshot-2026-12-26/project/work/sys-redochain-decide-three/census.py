import json, sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import redo_chain
d = json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))
jobs = d['jobs']
chains = redo_chain.chains(jobs)
capped = redo_chain.capped_chains(jobs)
targets = ['CHUNK-MAP', 'RQ-FLAMENCO-TRIAL', 'SKILL-CHECKS-IN-SKILLS']
members = [j for b in targets for j in chains.get(b, [])]
print('source jobs', len(jobs))
print('judged chain members', len(members))
print('named unjudged', len(jobs) - len(members))
print('capped chains', len(capped), sorted(capped))
for b in targets:
    st = redo_chain.chain_state(chains[b], jobs)
    latest = st['latest']
    print(b, 'shortcuts', st['n_shortcut'], st['shortcuts'],
          'latest', latest['id'], latest.get('status'),
          'latest_decision', st['latest_note'], 'capped', st['capped'],
          'closure', st['closure'])
print('cited reviews REV-CHUNK-MAP REV-CHUNK-MAP-2 REV-RQ-FLAMENCO-TRIAL REV-RQ-FLAMENCO-TRIAL-2 REV-SKILL-CHECKS-IN-SKILLS REV-SKILL-CHECKS-IN-SKILLS-2')
print('successor SKILL-COMMANDS-RUNNER-2')
