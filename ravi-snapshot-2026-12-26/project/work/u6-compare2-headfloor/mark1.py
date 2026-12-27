#!/usr/bin/env python3
import os, sys
sys.path.insert(0, os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import jobsdb

LOGS = ['work/u6-compare2-headfloor/measure.log',
        'work/u6-compare2-headfloor/declare.log',
        'work/u6-compare2-headfloor/compare.log',
        'work/u6-compare2-headfloor/compare-selftest.log',
        'work/u6-compare2-headfloor/plant.log']
PROSE = {'files': [{'path': 'work/u6-compare2-headfloor/README.md',
                    'cwd': 'PROJ', 'logs': LOGS,
                    'exempt': [
                        {'token': '11', 'reason': 'measured minutes, wall clock'},
                        {'token': '20', 'reason': 'job estimate minutes'},
                        {'token': '1-702', 'reason': 'C1 frame range'},
                        {'token': 'x1.1', 'reason': 'bound margin factor in declare.py'},
                        {'token': '4x', 'reason': 'tolerance factor in declare.py'},
                        {'token': '2x', 'reason': 'tolerance factor in declare.py'},
                        {'token': 'max(0.001', 'reason': 'tolerance floor in declare.py'},
                        {'token': 'max(0.005', 'reason': 'tolerance floor in declare.py'},
                        {'token': 'Pin-x3', 'reason': 'plant name'},
                        {'token': 'unit6-build/dump-gen', 'reason': 'dump path'},
                        {'token': 'unit6-build/dump/v5g', 'reason': 'dump path'},
                        {'token': '0.05', 'reason': 'tolerance cap in declare.py'},
                    ]}]}
CODE_DONE = {
 'derived': [
  {'claim': 'norm declarations measured 56 predicted 28 bounded residuals 87 total entries 390',
   'source': 'GEN dump-gen 1-702 + v5g ref + kit plan lengths',
   'basis': 'declared pairs in intended-differences.json',
   'cwd': 'PROJ',
   'command': 'python3 work/u6-compare2-headfloor/declare.py',
   'log': 'work/u6-compare2-headfloor/declare.log'},
  {'claim': 'compare FAIL frames 1 702 bounded_residual_declared 87 houseboat worst 0.14000260829925537',
   'source': 'unit6-build/dump-gen/gen vs unit6-build/dump/v5g retime-mapped',
   'basis': 'every frame 1-702, declared intended differences',
   'cwd': 'PROJ',
   'command': 'python3 unit6-build/compare_u6.py unit6-build/dump-gen --gen gen --ref unit6-build/dump/v5g --out work/u6-compare2-headfloor/compare-proof.json',
   'log': 'work/u6-compare2-headfloor/compare.log'},
  {'claim': 'plant failures 5 magnitude 3 houseboat 2',
   'source': 'real GEN dump copy with halved canoe axis + Pin canoe x3',
   'basis': 'compare on planted copy, frames 1-702',
   'cwd': 'PROJ',
   'command': 'python3 work/u6-compare2-headfloor/plant.py',
   'log': 'work/u6-compare2-headfloor/plant.log'}],
 'hostile': [
  {'shape': 'halved Head/Shaft canoe axis + Pin canoe x3 on real dump copy',
   'result': 'refused by name: kit-geometry-magnitude Head | canoe, kit-geometry-magnitude Shaft | canoe, presence-scale-magnitude Pin | canoe (plant.log)'},
  {'shape': 'unknown channel spelling kit-geometery',
   'result': 'refused by name: channel not in vocabulary rc2 (compare-selftest.log)'},
  {'shape': 'bounded residual above max / outside span / presence over frames / over alpha',
   'result': 'refused by name: colour / presence-mismatch FAIL rc1 (compare-selftest.log)'},
  {'shape': 'malformed bounded-residual max_err string',
   'result': 'refused by name: bounded-residual entry malformed rc2 (compare-selftest.log)'}],
}

def apply(d):
    if not any(j['id'] == 'REV-U6-COMPARE-DECLARATIONS-2' for j in d['jobs']):
        d['jobs'].append({
            'id': 'REV-U6-COMPARE-DECLARATIONS-2', 'type': 'review',
            'unit': ['U6'], 'kind': 'video', 'lane': 'video',
            'status': 'scheduled', 'est_min': 10,
            'created_at': '2026-12-26T22:40:00-05:00',
            'depends_on': ['U6-COMPARE-DECLARATIONS-2'],
            'reviews': ['U6-COMPARE-DECLARATIONS-2'],
            'request': 'H205',
            'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
                       '~/workspace/custom-skills/section_zero_standards/SKILL.md',
                       '~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md'],
            'title': 'Review U6 compare magnitude + bounded residuals',
            'task': 'Fresh review: norm_ratio magnitude judging per pair '
                    '(measured/predicted, settled sub-spans), 87 bounded '
                    'residuals per object/channel/span/max, houseboat 2 '
                    'still FAIL, unknown channel refused, halved-shaft/'
                    'Pin-x3 plants FAIL by name. Evidence '
                    'work/u6-compare2-headfloor/README.md section 1. '
                    'Must-fix/archive triage.',
            'claim_proof': {
                'scope': 'single',
                'boundary': 'unit6-build/compare_u6.py + spec/intended-differences.json; out of scope Blender renders, other units',
                'reference': 'work/rev-u6-c1-fixes/README.md magnitude plant',
                'known_bad': 'halved shaft or Pin x3 passes; blanket tolerance; residual bound hides larger error',
                'live_shape': 'compare GEN 1-702 FAIL exactly houseboat 2; plant total 5'}})
    for j in d['jobs']:
        if j['id'] == 'U6-COMPARE-DECLARATIONS-2':
            j['status'] = 'code-done'
            j['code_done'] = CODE_DONE
            j['prose_count_evidence'] = PROSE
            j['census_evidence'] = {
                'claim': 'none',
                'reason': 'no census claimed; pair/residual counts bind via derived logs'}
    return d

jobsdb.update(apply)
print('marked U6-COMPARE-DECLARATIONS-2 code-done')
