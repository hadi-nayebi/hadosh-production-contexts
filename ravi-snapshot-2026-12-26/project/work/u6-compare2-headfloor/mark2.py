#!/usr/bin/env python3
import os, sys
sys.path.insert(0, os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import jobsdb

LOGS = ['work/u6-compare2-headfloor/measure.log',
        'work/u6-compare2-headfloor/declare.log',
        'work/u6-compare2-headfloor/compare.log',
        'work/u6-compare2-headfloor/compare-selftest.log',
        'work/u6-compare2-headfloor/plant.log',
        'work/u6-compare2-headfloor/test-screen-floors.log',
        'work/u6-compare2-headfloor/fix-mean.log',
        'work/u6-compare2-headfloor/dryrun-1-702.log',
        'work/u6-compare2-headfloor/census.log',
        'work/u6-compare2-headfloor/compare-after-mean.log']
PROSE = {'files': [{'path': 'work/u6-compare2-headfloor/README.md',
                    'cwd': 'PROJ', 'logs': LOGS,
                    'exempt': [
                        {'token': '11', 'reason': 'measured minutes / base floor px'},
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
                        {'token': '6', 'reason': 'measured minutes / cone length px in test log'},
                        {'token': '15', 'reason': 'job estimate minutes'},
                        {'token': '14', 'reason': 'flat head length floor px'},
                        {'token': '0.2', 'reason': 'direction base fraction constant'},
                        {'token': '13', 'reason': 'flat head plant length px'},
                        {'token': '0.05', 'reason': 'tolerance cap in declare.py'},
                        {'token': '3D', 'reason': 'cone kind name'},
                        {'token': 'max(2', 'reason': 'direction floor constant'},
                        {'token': 'unit6-build/spec', 'reason': 'spec path'},
                        {'token': 'work/u6-compare2-headfloor/screen-floors', 'reason': 'census output path'},
                    ]}]}
CODE_DONE = {
 'derived': [
  {'claim': 'mean shaft_d 0.000300 edge shaft_d 0.000700 predicted base px 12.801 predicted edge px 1.720',
   'source': 'spec/arrows.json mean item + census GEN 1-702 values 10.891 / 0.941',
   'basis': 'head base and edge width scale linearly with shaft_d',
   'cwd': 'PROJ',
   'command': 'python3 work/u6-compare2-headfloor/fix_mean.py',
   'log': 'work/u6-compare2-headfloor/fix-mean.log'},
  {'claim': 'census FAIL Head mean base 10.891 Mean shaft edge 0.941 frames 702',
   'source': 'existing GEN dump-gen 1-702, old Mean geometry',
   'basis': 'every frame census, cone judge base+direction',
   'cwd': 'PROJ',
   'command': 'python3 unit3-build/census_screen_floors.py gate work/u6-compare2-headfloor/screen-floors --dump unit6-build/dump-gen gen --blend unit6-build/gen/u6-gen-c1.blend --blend kit/assets/grid.blend --blend unit6-build/assets/u6_props.blend --range 1-702',
   'log': 'work/u6-compare2-headfloor/census.log'}],
 'hostile': [
  {'shape': 'cone base 10.9 below floor',
   'result': 'refused by name: cone head below base floor (test-screen-floors.log)'},
  {'shape': 'cone end-on tip offset 0 and cone length 1 base 30',
   'result': 'refused by name: direction check FAIL (test-screen-floors.log)'},
  {'shape': 'flat head 13 x 11',
   'result': 'refused by name: head below floor, flat judge unchanged (test-screen-floors.log)'}],
}

def apply(d):
    if not any(j['id'] == 'REV-U6-HEAD-FLOOR' for j in d['jobs']):
        d['jobs'].append({
            'id': 'REV-U6-HEAD-FLOOR', 'type': 'review',
            'unit': ['U6'], 'kind': 'video', 'lane': 'video',
            'status': 'scheduled', 'est_min': 10,
            'created_at': '2026-12-26T22:44:00-05:00',
            'depends_on': ['U6-HEAD-FLOOR'],
            'reviews': ['U6-HEAD-FLOOR'],
            'request': 'H205',
            'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
                       '~/workspace/custom-skills/section_zero_standards/SKILL.md',
                       '~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md'],
            'title': 'Review U6 cone head floor judge + Mean fixes',
            'task': 'Fresh review: cone base+direction judge in '
                    'check_screen_floors (flat unchanged, end-on fails), '
                    'Mean shaft_d/edge shaft_d spec fixes with predicted '
                    'px, census on old dump FAIL exactly old Mean values, '
                    'dry-run 1-702. Evidence '
                    'work/u6-compare2-headfloor/README.md section 2. '
                    'Must-fix/archive triage.',
            'claim_proof': {
                'scope': 'single',
                'boundary': 'unit3-build/check_screen_floors.py + test, unit6-build/spec/arrows.json mean item; out of scope Blender redraw',
                'reference': 'work/rev-u6-c1-fixes/README.md section 4 head-length measurement',
                'known_bad': 'floor loosened/excluded without reference basis; cone base below floor passes',
                'live_shape': 'census old dump FAIL 2 Mean values; predicted base 12.801 edge 1.720 after redraw'}})
    for j in d['jobs']:
        if j['id'] == 'U6-HEAD-FLOOR':
            j['status'] = 'code-done'
            j['code_done'] = CODE_DONE
            j['prose_count_evidence'] = PROSE
            j['census_evidence'] = {
                'claim': 'none',
                'reason': 'census verdict binds via derived census.log entry'}
    return d

jobsdb.update(apply)
print('marked U6-HEAD-FLOOR code-done')
