#!/usr/bin/env python3
import os, sys
sys.path.insert(0, os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import jobsdb

LOGS = ['work/u6-c1-fixes/summary.log', 'work/u6-c1-fixes/houseboat-alpha.log',
        'work/u6-c1-fixes/compare.log', 'work/u6-c1-fixes/compare-selftest.log',
        'work/u6-c1-fixes/hide-partition.log',
        'work/u6-c1-fixes/dryrun-1-702.log',
        'work/u6-c1-fixes/dryrun-hide-1-702.log',
        'work/u6-c1-fixes/declare-compare.log']
PROSE = {'files': [{'path': 'work/u6-c1-fixes/README.md', 'cwd': 'PROJ',
                    'logs': LOGS,
                    'exempt': [
                        {'token': 'MF3', 'reason': 'intended-difference id'},
                        {'token': '340–699', 'reason': 'axis dash drawn window from arrows.json'},
                        {'token': '1440/1441', 'reason': 'anim channel indices, printed separately in houseboat-alpha.log'},
                        {'token': 'v5g|', 'reason': 'reference dump name with punctuation'},
                        {'token': '1–702', 'reason': 'C1 frame range, printed as 1-702 in dryrun log'},
                        {'token': '1..2100', 'reason': 'drawn-run range notation'},
                    ]}]}
CENSUS_NONE = {'claim': 'none',
               'reason': 'no census count claimed; sweeps bind via derived logs'}

MARKS = {
 'U6-C1-HOUSEBOAT-ALPHA': {
  'derived': [{'claim': 'sweep same-source channels 137, worst 0.140005 ch1441 ch1440, alpha 1.000000 at GEN702, frames 1418',
               'source': 'spec/anim.json channels + v5g dump retime-mapped',
               'basis': 'drawn frames, alpha judged on drawn_runs',
               'cwd': 'PROJ',
               'command': 'python3 work/u6-c1-fixes/fix_houseboat_alpha.py',
               'log': 'work/u6-c1-fixes/houseboat-alpha.log'}],
  'hostile': [{'shape': 'same-source sweep for collapsed-plateau error class',
               'result': 'refused by name: only ch1440/ch1441 above tolerance, 26 MF3 intended, rest 0.000200 (houseboat-alpha.log)'}],
 },
 'U6-COMPARE-DECLARATIONS': {
  'derived': [{'claim': 'compare failures total 89, fleet colour residual 44, drum 31, houseboat alpha old dump 2',
               'source': 'GEN dump-gen 1-702 vs v5g, declared intended-differences',
               'basis': 'compare_u6.py pair channels judged on span/alpha/colour/geometry',
               'cwd': 'PROJ',
               'command': 'python3 unit6-build/compare_u6.py unit6-build/dump-gen --gen gen --ref unit6-build/dump/v5g --out work/u6-c1-fixes/compare-proof.json',
               'log': 'work/u6-c1-fixes/summary.log'}],
  'hostile': [
   {'shape': 'kit-geometry absent/undrawn/alpha-0/shifted plants',
    'result': 'refused by name: kit-geometry-absent/-undrawn/-alpha/-origin rc1 (compare-selftest.log)'},
   {'shape': 'presence-scale absent/alpha-0, duplicate shifted, grid absent',
    'result': 'refused by name: presence-scale-absent/-alpha, duplicate-not-identical-gen, gen-only-absent rc1 (compare-selftest.log)'},
   {'shape': 'malformed kit-geometry declaration',
    'result': 'refused by name: kit-geometry entry malformed rc2 (compare-selftest.log)'}],
 },
 'U6-HIDE-PARTITION': {
  'derived': [{'claim': 'kit-built hide rows 90, hide objects after 333, listing frame 1 plan 277 recorded build 280 axis-dash residual 3',
               'source': 'spec/arrows.json drawn_runs + recorded build listing counts',
               'basis': 'builder spec_eval.hide_plan + check_expect.hide_listing plain Python',
               'cwd': 'PROJ',
               'command': 'python3 work/u6-c1-fixes/fix_hide_partition.py',
               'log': 'work/u6-c1-fixes/hide-partition.log'}],
  'hostile': [{'shape': 'shifted Arc arc-0 hide window',
               'result': 'refused by name: arc-0 hidden@1070 hostile True vs plan False, listing diffs (hide-partition.log)'}],
 },
}

def apply(d):
    for j in d['jobs']:
        if j['id'] in MARKS:
            j['status'] = 'code-done'
            j['code_done'] = MARKS[j['id']]
            j['prose_count_evidence'] = PROSE
            j['census_evidence'] = CENSUS_NONE
    return d

jobsdb.update(apply)
print('marked', sorted(MARKS))
