"""Live census for SYS-FIX-TURN-LEGACY-VERDICT: reviewed_by shapes,
legacy-marker reviewers, and fix_turn over the known-bad window.
Run from OPS: python3 ../../../../projects/section-zero-blender/work/sys-fix-turn-legacy-verdict/census.py
"""
import collections, json, os, sys
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, OPS)
import throughput as T
from drift_check import parse_t

live = json.load(open(os.path.join(OPS, 'jobs.json')))
by = {j['id']: j for j in live['jobs']}
shapes = collections.Counter()
for j in live['jobs']:
    rb = j.get('reviewed_by')
    if rb is not None:
        shapes[type(rb).__name__ + ':' + str(by.get(rb, {}).get('type')
               if isinstance(rb, str) else '-')] += 1
print('reviewed_by shapes:', dict(shapes))
legacy = [j['id'] for j in live['jobs'] if T._is_legacy_reviewer(j)]
print('legacy-marker jobs:', legacy)
c = T.compute(live, parse_t('2026-12-26T05:39:00-05:00'),
              parse_t('2026-12-26T07:39:00-05:00'))
print(f"window 05:39-07:39 Dec 26: fix_turn_med_min={c['fix_turn_med_min']} "
      f"fix_n={c['fix_n']} fix_turn_excluded={c['fix_turn_excluded']}")
print(T.line(T.judge(c, [])))
