import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-WORKSPACE-SCREEN-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 workspace/screen audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-WORKSPACE-SCREEN-AUDIT'], 'reviews': ['U4-WORKSPACE-SCREEN-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-WORKSPACE-SCREEN-AUDIT against its task/claim_proof and "
  "evidence work/u4-workspace-screen-audit/ (README, audit.py, known-bad.log, "
  "run.log, rerun.log, families.csv): known-bad duplicate/blank/NaN-users/"
  "non-bool-pin/None-scene/unknown-kind plants through classify+judge, census "
  "source 3 judged 3 named_unjudged 0 difference 0, UNRECORDED 3, "
  "workspaces_recorded 0 screens_recorded 0 window_managers_recorded 0, "
  "count_outside 0, Unit 3 reference source 3 UNRECORDED 3, decisions landed "
  "in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record "
  "spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, source 3 UNRECORDED 3',
  'known_bad': 'planted duplicate, blank, NaN-users, non-bool pin and unknown-kind rows refused by name',
  'live_shape': 'census source 3 judged 3 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-WORKSPACE-SCREEN-AUDIT (Dec 26, "
 "evidence work/u4-workspace-screen-audit/README.md + families.csv 3 rows, "
 "known-bad plants 38 bad 0, Unit 3 reference source 3 UNRECORDED 3): census "
 "source 3 judged 3 named_unjudged 0 difference 0, UNRECORDED 3, "
 "workspaces_recorded 0 screens_recorded 0 window_managers_recorded 0, "
 "top_level_keys 16 counts_keys 13 families_in_top_level 0, field_synonyms "
 "count_outside 0, extractor workspace reads 0. These datablocks always exist "
 "in a blend, so presence is unmeasured, not zero; use_pin_scene can switch "
 "the active scene on workspace activation. Decide before spec fill: (1) GEN "
 "workspaces, screens and window managers declared by name, or the "
 "factory-default set declared by name; GEN check reads bpy.data.workspaces, "
 "bpy.data.screens and bpy.data.window_managers from the built scene "
 "re-proving zero NONFINITE/UNKNOWN-KIND, undeclared extra refused by name; "
 "(2) every workspace declared with object_mode, screens, sequencer_scene "
 "and use_pin_scene/use_scene_time_sync/use_filter_by_owner, use_pin_scene "
 "True only with pinned scene declared equal to the GEN scene or dropped by "
 "name; (3) every screen declared with scene and area count or dropped by "
 "name, a screen whose scene is not the GEN scene refused by name unless "
 "declared.")
def f(dd):
    if not any(j['id'] == 'REV-U4-WORKSPACE-SCREEN-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-WORKSPACE-SCREEN-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 38 bad 0 NONFINITE UNKNOWN-KIND UNRECORDED PASS-RECORDED',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-WORKSPACE-SCREEN-AUDIT -- nice -n 15 python3 work/u4-workspace-screen-audit/audit.py --known-bad',
               'log': 'work/u4-workspace-screen-audit/known-bad.log'},
              {'claim': 'source 3 judged 3 named_unjudged 0 difference 0; UNRECORDED 3; top_level_keys 16 counts_keys 13 families_in_top_level 0 families_in_counts 0; workspaces_recorded 0 screens_recorded 0 window_managers_recorded 0; count_outside 0; reference_u3 source 3 judged 3 difference 0 UNRECORDED 3; families_csv_rows 3',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every target family judged recorded or absent; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-WORKSPACE-SCREEN-AUDIT -- nice -n 15 python3 work/u4-workspace-screen-audit/audit.py',
               'log': 'work/u4-workspace-screen-audit/run.log'}],
              'hostile': [{'shape': 'pinned-scene workspace carried silently into GEN switching the active scene on activation, invisible because no workspace family is recorded',
                           'result': 'plants non-bool use_pin_scene and unknown kind refused by name; live workspaces_recorded 0, census difference 0 count_outside 0, consumer declares every workspace with use_pin_scene'}]},
             census_evidence={'censuses': [
              {'source': 'the three target datablock families workspaces/screens/window_managers against unit4-build/dump/dump-v3.json top-level and counts keys, synonym census across dump/geom/sdna/extras',
               'source_count': 3, 'judged_count': 3, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-workspace-screen-audit/audit.py', 'cwd': 'PROJ',
               'log': 'work/u4-workspace-screen-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-workspace-screen-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-workspace-screen-audit/known-bad.log', 'work/u4-workspace-screen-audit/run.log',
                       'work/u4-workspace-screen-audit/rerun.log'],
              'exempt': [{'token': 'dump-v3', 'reason': 'filename, not a count'},
                         {'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number and decision number, not only a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-WORKSPACE-SCREEN-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-WORKSPACE-SCREEN-AUDIT')
            if 'U4-WORKSPACE-SCREEN-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-WORKSPACE-SCREEN-AUDIT' in j['task'],
      'U4-WORKSPACE-SCREEN-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-WORKSPACE-SCREEN-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-WORKSPACE-SCREEN-AUDIT'],
      'jobs', len(d['jobs']))
