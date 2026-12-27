#!/usr/bin/env python3
"""Register REV-U6-SPEC-MERGE and mark U6-SPEC-MERGE code-done via jobsdb."""
import datetime, os, sys
from zoneinfo import ZoneInfo
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, OPS)
import jobsdb

now = datetime.datetime.now(ZoneInfo('America/New_York')).replace(microsecond=0).isoformat()

rev = {
    'id': 'REV-U6-SPEC-MERGE', 'type': 'review', 'kind': 'video',
    'unit': ['U6'], 'request': 'H205', 'est_min': 15,
    'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
               '~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md',
               '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
    'status': 'scheduled',
    'title': 'Review Unit 6 spec merge staged full spec into live spec/',
    'task': ('Review U6-SPEC-MERGE (work/u6-spec-merge/README.md) against '
             'work/u6-spec-fill-c2/README.md + work/rev-u6-spec-fill-c2/README.md '
             'merge corrections: staged json/TODO copied excluding proof/hub, '
             'facing at spec/u6-facing.json, kit_route TODO dropped, intended '
             'union never replacing live entries (axis-dash present, rotation '
             'entries = merged facing list, not old overlay), camera rig '
             'verbatim, FONT-ROT channels preserved, U6-ARROWS arrows.json/'
             'arrow channels not clobbered, dryruns four ranges with only '
             'props-library failure owner U6-PROPS-LIB-2.'),
    'depends_on': ['U6-SPEC-MERGE'], 'reviews': ['U6-SPEC-MERGE'],
    'created': now,
    'film_consumer': 'Unit 6 GEN chunks / as-is build for Hadi',
    'claim_proof': {'scope': 'single',
                    'boundary': 'Unit 6 spec merge only; arrows.json owned by U6-ARROWS',
                    'reference': 'work/u6-spec-fill-c2/README.md; work/rev-u6-spec-fill-c2/README.md',
                    'known_bad': 'intended replaced losing axis/camera entries; rig overwritten; facing vacuous in pending; arrow channels clobbered',
                    'live_shape': 'GEN 2323f full scope merged live spec'},
}

def fn(d):
    if not any(j.get('id') == 'REV-U6-SPEC-MERGE' for j in d['jobs']):
        d['jobs'].append(rev)
    for j in d['jobs']:
        if j.get('id') == 'U6-SPEC-MERGE':
            j['status'] = 'code-done'
            j['code_done'] = {
                'derived': [
                    {'claim': 'intended_entries=94 rotation_entries=9 live_before=82 axis_entries=63',
                     'source': 'unit6-build/spec/intended-differences.json entries vs pre-merge backup + axis fill + facing list',
                     'basis': 'merged live spec, all intended entries',
                     'cwd': 'PROJ',
                     'command': 'python3 work/u6-spec-merge/check_merge.py',
                     'log': 'work/u6-spec-merge/check.log'},
                    {'claim': 'layout_objects=243 arrow_channels=137 arrow_static=87 anim_channels=1543',
                     'source': 'unit6-build/spec/layout.json objects + anim.json channels',
                     'basis': 'merged live spec full scope',
                     'cwd': 'PROJ',
                     'command': 'python3 work/u6-spec-merge/check_merge.py',
                     'log': 'work/u6-spec-merge/check.log'},
                    {'claim': 'font_rot_live_channels=156 keys_lt_1319_preserved=156 differing=0',
                     'source': 'pre-merge live anim rotation channels vs merged anim',
                     'basis': 'keys before GEN 1319, scope-end handle exception named in check',
                     'cwd': 'PROJ',
                     'command': 'python3 work/u6-spec-merge/check_merge.py',
                     'log': 'work/u6-spec-merge/check.log'},
                    {'claim': 'TODO-FILL rows 35 -> 34',
                     'source': 'staged TODO-FILL.tsv minus kit_route row',
                     'basis': 'staged full spec TODO rows',
                     'cwd': 'PROJ',
                     'command': 'python3 work/u6-spec-merge/merge_spec.py',
                     'log': 'work/u6-spec-merge/merge.log'},
                    {'claim': 'census assets objects=136',
                     'source': 'dryrun census of unit6-build/assets/u6_props.blend',
                     'basis': 'props blend vs merged layout declaration, owner U6-PROPS-LIB-2',
                     'cwd': 'PROJ',
                     'command': 'python3 kit/dryrun_build.py unit6-build/spec --range 1-702',
                     'log': 'work/u6-spec-merge/dryrun-1-702.log'},
                ],
                'hostile': [
                    {'shape': 'staged intended-differences replacing live entries',
                     'result': 'refused by name: check_merge asserts all pre-merge live entries preserved, union only'},
                    {'shape': 'old overlay rotation entries for engraved-keyed labels',
                     'result': 'refused by name: check_merge engraved-keyed labels not rotation-declared; rotation entries equal merged facing list'},
                    {'shape': 'U6-ARROWS arrow channels clobbered by anim copy',
                     'result': 'refused by name: merge_spec preserves Shaft/Head channels already in live anim across the copy; check_merge counts arrow channels in merged anim'},
                    {'shape': 'proof.json or spec-hub-fill.json inside spec/',
                     'result': 'refused by name: merge_spec asserts both absent from spec/, hub beside spec dir'},
                    {'shape': 'facing declaration only in spec-pending (L6e vacuous)',
                     'result': 'refused by name: facing copied to spec/u6-facing.json, dryrun L6e_facing runs and fails only on missing props object'},
                ],
            }
            j['prose_count_evidence'] = {'files': [{
                'path': 'work/u6-spec-merge/README.md', 'cwd': 'PROJ',
                'logs': ['work/u6-spec-merge/merge.log',
                         'work/u6-spec-merge/check.log',
                         'work/u6-spec-merge/dryrun-1-702.log',
                         'work/u6-spec-merge/dryrun-703-1319.log',
                         'work/u6-spec-merge/dryrun-1320-1835.log',
                         'work/u6-spec-merge/dryrun-1836-2323.log'],
                'exempt': [
                    {'token': '1-2323', 'reason': 'full GEN scope span'},
                    {'token': '1-1319', 'reason': 'camera rig coverage span'},
                    {'token': 'unit6-build/spec', 'reason': 'path'},
                    {'token': '6', 'reason': 'unit number in title'},
                    {'token': 'u6-hide-render', 'reason': 'spec layer filename'},
                    {'token': 'pre-1319', 'reason': 'frames before C2 end'},
                    {'token': '1319', 'reason': 'C2 end frame, rig coverage end'},
                ]}]}
            j['census_evidence'] = {'censuses': [{
                'source': 'merged intended-differences entries: pre-merge live + staged-only + axis-dash fill + facing rotation',
                'source_count': 94, 'judged_count': 94,
                'named_unjudged_count': 0, 'unjudged_reasons': [],
                'command': 'python3 work/u6-spec-merge/check_merge.py',
                'log': 'work/u6-spec-merge/check.log', 'cwd': 'PROJ'}]}

jobsdb.update(fn)
print('code-done + REV-U6-SPEC-MERGE registered', now)
