#!/usr/bin/env python3
"""Mark KIT-TEXT-FACING code-done + register REV-KIT-TEXT-FACING (jobsdb.update)."""
import datetime
import os
import sys

OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, OPS)
import jobsdb  # noqa: E402

now = datetime.datetime.now(
    datetime.timezone(datetime.timedelta(hours=-5))).isoformat(timespec='seconds')


def fn(d):
    hits = [j for j in d['jobs'] if j.get('id') == 'KIT-TEXT-FACING']
    assert len(hits) == 1 and hits[0]['status'] == 'running', hits
    j = hits[0]
    j['status'] = 'code-done'
    j['evidence'] = ('work/kit-text-facing/README.md; kit/test_text_facing.py PASS; '
                     'dryrun overlay unit6 spec 1-702 PASS L6e_facing ok; '
                     'Blender proof owed at next U6 GEN session (verify_facing); '
                     'rotation-vs-reference delta declared intended in overlay, not claimed matched')
    j['code_done'] = {
        'derived': [
            {'claim': '11 labels 31 engraved census total 42',
             'source': 'unit6-build/spec-pending/u6-facing.json census kinds',
             'basis': 'declared census, scope GEN 1-1319',
             'cwd': 'PROJ',
             'command': 'python3 work/kit-text-facing/evidence.py',
             'log': 'work/kit-text-facing/evidence.log'},
            {'claim': 'dryrun overlay 1-702 PASS L6e_facing ok',
             'source': 'kit/dryrun_build.py on work/kit-text-facing/spec-overlay',
             'basis': 'Unit 6 earliest chunk range with facing declaration overlaid',
             'cwd': 'PROJ',
             'command': 'python3 kit/dryrun_build.py work/kit-text-facing/spec-overlay --range 1-702',
             'log': 'work/kit-text-facing/dryrun-u6-overlay.log'},
            {'claim': 'deviation 4.237-21.429 deg first drawn max 25.007 deg intended',
             'source': 'REV-U6-SPEC-FONT-ROT archive via parent handoff',
             'basis': 'reference screen-parallel vs Damped Track TRACK_Z',
             'cwd': 'PROJ',
             'command': 'python3 work/kit-text-facing/evidence.py',
             'log': 'work/kit-text-facing/evidence.log'},
        ],
        'hostile': [
            {'shape': 'missing object',
             'result': "refused by name: facing object 'No such label' missing from layout.objects"},
            {'shape': 'non-FONT object',
             'result': "refused by name: facing object 'Distant | hearth' is 'MESH', not FONT text"},
            {'shape': 'duplicate object',
             'result': "refused by name: facing declaration: duplicate object 'Follow cutter'"},
            {'shape': 'wrong method',
             'result': 'refused by name: facing declaration: wrong method (only canonical Damped Track TRACK_Z sentence built)'},
            {'shape': 'engraved census object declared',
             'result': "refused by name: facing object 'Drum 1 engraved 00 size' is census kind 'engraved', not label"},
            {'shape': 'census label omitted from list',
             'result': "refused by name: facing census label 'Voyage' is not in the facing list"},
            {'shape': 'anim rotation also keyed',
             'result': "refused by name: facing object 'Follow cutter' also has anim rotation channel (double-drive)"},
            {'shape': 'empty facing list no census',
             'result': 'refused by name: facing list is empty and census holds no label evidence'},
            {'shape': 'undeclared object carries facing constraint',
             'result': "refused by name: undeclared object 'Drum 1 engraved 00 size' carries the facing constraint"},
        ],
    }
    j['prose_count_evidence'] = {'files': [{
        'path': 'work/kit-text-facing/README.md', 'cwd': 'PROJ',
        'logs': ['work/kit-text-facing/evidence.log',
                 'work/kit-text-facing/test_text_facing.log',
                 'work/kit-text-facing/dryrun-u6-overlay.log',
                 'work/kit-text-facing/dryrun-u6-baseline.log'],
        'exempt': [
            {'token': '6', 'reason': 'unit number in prose'},
            {'token': '4', 'reason': 'unit number in prose'},
            {'token': 'unit6-build/spec', 'reason': 'path'},
        ]}]}
    j['census_evidence'] = {'censuses': [{
        'source': 'every FONT in unit6-build/spec-pending/u6-facing.json census, classified label vs engraved by U6-SPEC-FONT-ROT',
        'source_count': 42, 'judged_count': 42, 'named_unjudged_count': 0,
        'unjudged': [], 'log': 'work/kit-text-facing/evidence.log', 'cwd': 'PROJ',
        'command': 'python3 work/kit-text-facing/evidence.py'}]}
    if not any(x.get('id') == 'REV-KIT-TEXT-FACING' for x in d['jobs']):
        d['jobs'].append({
            'id': 'REV-KIT-TEXT-FACING', 'kind': 'video', 'type': 'review',
            'unit': ['U6'], 'request': 'H205', 'est_min': 10,
            'status': 'scheduled', 'depends_on': ['KIT-TEXT-FACING'],
            'reviews': ['KIT-TEXT-FACING'],
            'title': 'Review KIT-TEXT-FACING kit text facing route',
            'task': ('Judge work/kit-text-facing/README.md + kit diff (asset_place facing_plan/'
                     'apply_facing/facing_problems, build_unit L6e_facing/verify_facing, '
                     'dryrun layer+fake, preflight _probe_L6e, test_text_facing CI film): '
                     'declared label FONT gets Damped Track TRACK_Z rotation-only on override, '
                     'engraved never constrained, Units 1-5 no-op, refusals by name. '
                     'Rotation-vs-reference delta (screen-parallel ref vs TRACK_Z) is declared '
                     'intended in overlay intended-differences, not a match; merge owner must '
                     'consume rotation entries in compare and clean pending TODO text. '
                     'Blender proof owed at next U6 GEN session via verify_facing. '
                     'MUST-FIX vs ARCHIVE; on right way close build+review.'),
            'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
                       '~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md',
                       '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
            'film_consumer': 'Unit 6 GEN build L6e_facing + verify_facing',
            'film_use': 'Unit 6 label FONT faces shot camera while camera orbits',
            'claim_proof': {
                'scope': 'single',
                'boundary': 'kit facing declaration consumption + dryrun/preflight/verify wiring; out of scope: spec merge, compare rotation consumption, Blender session proof',
                'reference': 'work/kit-text-facing/README.md + logs; unit6-build/spec-pending/u6-facing.json',
                'known_bad': 'label built unfaced, engraved constrained, or rotation claimed to match screen-parallel reference',
                'live_shape': '11 labels Damped Track TRACK_Z, 31 engraved keyed only, dryrun 1-702 overlay PASS'},
            'created': now,
        })
    print('code-done + REV registered', now)


jobsdb.update(fn)
