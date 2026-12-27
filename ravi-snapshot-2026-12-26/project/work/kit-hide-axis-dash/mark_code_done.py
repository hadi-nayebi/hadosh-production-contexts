#!/usr/bin/env python3
import os, sys
sys.path.insert(0, os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import jobsdb

LOGS = ['work/kit-hide-axis-dash/prove.log',
        'work/kit-hide-axis-dash/dryrun-u6-1-702.log',
        'work/kit-hide-axis-dash/test-kit_selftest_checks.py.log',
        'work/kit-hide-axis-dash/test-kit_selftest_builder_verify.py.log',
        'work/kit-hide-axis-dash/test-kit_test_arrow_layer.py.log',
        'work/kit-hide-axis-dash/test-kit_selftest_presence.py_--old-dir_kit_selftest_fixtures_pre-presence.log']

def apply(d):
    if not any(j['id'] == 'REV-KIT-HIDE-AXIS-DASH' for j in d['jobs']):
        d['jobs'].append({
            'id': 'REV-KIT-HIDE-AXIS-DASH', 'type': 'review', 'unit': ['U6'],
            'kind': 'video', 'lane': 'video', 'status': 'scheduled',
            'est_min': 10, 'created_at': '2026-12-26T22:35:00-05:00',
            'depends_on': ['KIT-HIDE-AXIS-DASH'],
            'reviews': ['KIT-HIDE-AXIS-DASH'],
            'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
                       '~/workspace/custom-skills/section_zero_standards/SKILL.md',
                       '~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md'],
            'title': 'Review kit hide_plan axis dashes (KIT-HIDE-AXIS-DASH)',
            'task': 'Fresh review: build_unit.hide_plan states axis dashes like leaders (hidden = complement of drawn_runs, plan late), L4b skips late carriers, verify_hide judges them after L6c with no skip, builder_resolution late handling; U6 listing vs recorded build, dry-run 1-702, units without axis dashes unchanged, hostile shapes. Evidence work/kit-hide-axis-dash/README.md. Must-fix/archive triage.',
            'claim_proof': {
                'scope': 'single',
                'boundary': 'kit/build_unit.py hide_plan/L4b_hide/verify_hide + kit/check_expect.py builder_resolution late; out of scope spec files, Blender renders',
                'reference': 'work/u6-c1-fixes/README.md hide-partition residual; recorded build listing counts',
                'known_bad': 'dash hidden while drawn, L4b resolving not-yet-built carrier, verify skip, other unit changed, malformed late exempting a carrier',
                'live_shape': 'independent rerun of prove.py + dry-run; verdict must-fix/archive',
            },
        })
    for j in d['jobs']:
        if j['id'] != 'KIT-HIDE-AXIS-DASH':
            continue
        j['status'] = 'code-done'
        j['code_done'] = {
            'derived': [
                {'claim': 'U6 keyed 336 listing 280 202 185 262 226 residual 0 L4b keyed 333',
                 'source': 'unit6-build/spec arrows.json axis_dashes drawn_runs + recorded build listing in work/u6-c1-fixes/hide-partition.log',
                 'basis': 'build_unit.hide_plan + check_expect.hide_listing at sample frames, plain Python',
                 'cwd': 'PROJ',
                 'command': 'python3 work/kit-hide-axis-dash/prove.py',
                 'log': 'work/kit-hide-axis-dash/prove.log'},
                {'claim': 'dryrun chunk 1-702 PASS',
                 'source': 'unit6-build/spec',
                 'basis': 'kit dryrun executing real layer functions, L4b_hide and L6c_grid ok',
                 'cwd': 'PROJ',
                 'command': 'python3 kit/dryrun_build.py unit6-build/spec --range 1-702',
                 'log': 'work/kit-hide-axis-dash/dryrun-u6-1-702.log'},
                {'claim': 'selftest checks PASS 32/32',
                 'source': 'kit/selftest_checks.py live specs',
                 'basis': 'film-tier build-checks',
                 'cwd': 'PROJ',
                 'command': 'python3 kit/selftest_checks.py',
                 'log': 'work/kit-hide-axis-dash/test-kit_selftest_checks.py.log'},
                {'claim': 'builder verify PASS 74/74',
                 'source': 'kit/selftest_builder_verify.py',
                 'basis': 'film-tier builder-verify',
                 'cwd': 'PROJ',
                 'command': 'python3 kit/selftest_builder_verify.py',
                 'log': 'work/kit-hide-axis-dash/test-kit_selftest_builder_verify.py.log'},
                {'claim': 'arrow layer PASS 276/276',
                 'source': 'kit/test_arrow_layer.py',
                 'basis': 'film-tier arrow-layer',
                 'cwd': 'PROJ',
                 'command': 'python3 kit/test_arrow_layer.py',
                 'log': 'work/kit-hide-axis-dash/test-kit_test_arrow_layer.py.log'},
                {'claim': 'presence PASS 18/18',
                 'source': 'kit/selftest_presence.py',
                 'basis': 'film-tier presence',
                 'cwd': 'PROJ',
                 'command': 'python3 kit/selftest_presence.py --old-dir kit/selftest_fixtures/pre-presence',
                 'log': 'work/kit-hide-axis-dash/test-kit_selftest_presence.py_--old-dir_kit_selftest_fixtures_pre-presence.log'},
            ],
            'hostile': [
                {'shape': 'axis dash curve shifted in verify_hide',
                 'result': 'refused by name: keyed Axis dash axis-0 listing diff (prove.log)'},
                {'shape': 'axis dash carrier with no hide_render curve',
                 'result': 'refused by name: no hide_render curve Axis dash axis-1 (prove.log)'},
                {'shape': 'shifted drawn_runs window in temp spec copy',
                 'result': 'refused by name: listing breaks at boundary frame, hostile hidden True vs plan False (prove.log)'},
                {'shape': 'malformed drawn_runs string',
                 'result': 'refused by name: LayerError drawn_runs must be a non-empty list (prove.log)'},
                {'shape': 'malformed late list string non-keyed duplicate falsy',
                 'result': 'refused by name: hide plan late is not a list of distinct keyed carrier names (prove.log)'},
                {'shape': 'unknown carrier without late exemption',
                 'result': 'refused by name: hide_carriers resolves to 0 editable objects (prove.log)'},
            ],
        }
        j['prose_count_evidence'] = {'files': [{
            'path': 'work/kit-hide-axis-dash/README.md', 'cwd': 'PROJ', 'logs': LOGS,
            'exempt': [
                {'token': 'unit6-build/spec', 'reason': 'spec dir path in dry-run command; dryrun log prints the scoped spec path'},
                {'token': '340-699', 'reason': 'drawn window, printed as list in prove.log'},
                {'token': '349-699', 'reason': 'drawn window, printed as list in prove.log'},
                {'token': '359-699', 'reason': 'drawn window, printed as list in prove.log'},
            ]}]}
        j['census_evidence'] = {'claim': 'none',
                                'reason': 'no census count claimed; counts bind via derived logs'}
    return d

jobsdb.update(apply)
print('marked KIT-HIDE-AXIS-DASH code-done')
