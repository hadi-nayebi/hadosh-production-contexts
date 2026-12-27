import os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import jobsdb
now = os.environ['NOW']
def f(d):
    b = {j['id']: j for j in d['jobs']}
    j = b['SYS-LOCK-DEP-READY-CENSUS']
    j['status'] = 'code-done'; j['finished_at'] = now
    j['code_done'] = {'derived': [
      {'claim': 'scheduled 30 direct-dependents 21 transitive 6', 'source': 'live register snapshot 13:45 Dec 26', 'basis': 'every scheduled job, direct LOCK-U3 in depends_on', 'cwd': 'PROJ', 'command': 'python3 work/sys-lock-dep-ready-census/census_check.py', 'log': 'work/sys-lock-dep-ready-census/run.log'},
      {'claim': 'count real-input keep: 1, count freeze-only keep-gates: 15, count freeze-only keep-hadi-timing: 1, count freeze-only remove: 4', 'source': 'classification table vs task texts', 'basis': 'all 21 direct dependents judged', 'cwd': 'PROJ', 'command': 'python3 work/sys-lock-dep-ready-census/census_check.py', 'log': 'work/sys-lock-dep-ready-census/run.log'},
      {'claim': 'CENSUS PASS source 21 judged 21 named_unjudged 0 difference 0', 'source': 'census_check live-register verification', 'basis': 'removed jobs dep-free with reason, kept jobs still depend', 'cwd': 'PROJ', 'command': 'python3 work/sys-lock-dep-ready-census/census_check.py', 'log': 'work/sys-lock-dep-ready-census/run.log'},
      {'claim': 'KNOWN-BAD PASS', 'source': 'plants: missing dependent, real-input removal, ghost dependent', 'basis': 'each plant fails named on copies', 'cwd': 'PROJ', 'command': 'python3 work/sys-lock-dep-ready-census/census_check.py --known-bad', 'log': 'work/sys-lock-dep-ready-census/known-bad.log'}]}
    j['prose_count_evidence'] = {'files': [{'path': 'work/sys-lock-dep-ready-census/README.md', 'cwd': 'PROJ',
      'logs': ['work/sys-lock-dep-ready-census/run.log', 'work/sys-lock-dep-ready-census/known-bad.log', 'work/sys-lock-dep-ready-census/rerun.log'],
      'exempt': [{'token': '26', 'reason': 'date'}]}]}
    j['census_evidence'] = {'censuses': [{'source': 'every scheduled job depending directly on LOCK-U3 in the live register snapshot',
      'source_count': 21, 'judged_count': 21, 'named_unjudged_count': 0,
      'command': 'python3 work/sys-lock-dep-ready-census/census_check.py', 'cwd': 'PROJ',
      'log': 'work/sys-lock-dep-ready-census/run.log'}]}
    if 'REV-SYS-LOCK-DEP-READY-CENSUS' not in b:
        d['jobs'].append({'id': 'REV-SYS-LOCK-DEP-READY-CENSUS', 'kind': 'system', 'type': 'review', 'unit': ['all'], 'request': 'H132',
         'title': 'Review SYS-LOCK-DEP-READY-CENSUS', 'status': 'scheduled', 'est_min': 6, 'created': now, 'depends_on': [],
         'reviews': ['SYS-LOCK-DEP-READY-CENSUS'],
         'skills': ['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_ops/SKILL.md'],
         'task': 'Review work/sys-lock-dep-ready-census/ and hidden_files/ops/lock-dep-census-20261226.md: re-derive the dependent census, judge each class against task text, verify removed jobs dep-free with reason and kept jobs still depend, unseen plant. Verdict right way/shortcut, MUST-FIX/ARCHIVE.',
         'claim_proof': {'scope': 'single', 'boundary': 'census classification and four dependency removals only; out of scope: LOCK-U3 decision, launching ready jobs, film',
          'reference': 'census covers all snapshot dependents, classes match task texts, live register agrees',
          'known_bad': 'a real-input or gating job with dependency removed, or a dependent missing from the census, fails named',
          'live_shape': 'live jobs.json scheduled set and LOCK-U3 depends_on census Dec 26'}})
jobsdb.update(f)
d = jobsdb.read(); b = {j['id']: j for j in d['jobs']}
print(now, b['SYS-LOCK-DEP-READY-CENSUS']['status'], b['REV-SYS-LOCK-DEP-READY-CENSUS']['status'])
