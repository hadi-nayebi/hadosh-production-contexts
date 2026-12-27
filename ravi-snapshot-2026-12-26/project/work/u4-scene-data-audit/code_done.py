import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {
 'id': 'REV-U4-SCENE-DATA-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'status': 'scheduled', 'est_min': 6,
 'created': now, 'depends_on': ['U4-SCENE-DATA-AUDIT'],
 'reviews': ['U4-SCENE-DATA-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-SCENE-DATA-AUDIT against its task/claim_proof and evidence "
  "work/u4-scene-data-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "scene-fields.csv): known-bad NaN/bool/string fps, frame end<start, unknown unit "
  "spelling plants through classify+judge, Unit 3 reference source 34 judged 22 "
  "named_unjudged 12 difference 0, census source 36 judged 24 named_unjudged 12 "
  "difference 0, absent 12 named, markers 13, view layers both use true, "
  "frame_current 1957 in geom/sdna, decisions landed in U4-GEN-INPUTS. Verdict "
  "right way or shortcut, must-fix/archive; record spelling_shape_evidence on "
  "close. Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source scene fields source 34 judged 22 named_unjudged 12 difference 0',
  'known_bad': 'planted NaN/bool fps, frame end<start, unknown unit spelling refused by name',
  'live_shape': 'census source 36 judged 24 named_unjudged 12 difference 0'}}
consumer = (" Consumer requirement from U4-SCENE-DATA-AUDIT (Dec 26, evidence "
 "work/u4-scene-data-audit/README.md + scene-fields.csv 36 rows, known-bad plants "
 "58 bad 0, Unit 3 reference source 34 judged 22 named_unjudged 12 difference 0): "
 "census source 36 judged 24 named_unjudged 12 difference 0, recorded_fields 24 "
 "absent_fields 12 (frame_step, frame_current, fps_base, unit_system, "
 "scale_length, gravity, use_simplify, scene_count, active_view_layer, "
 "use_preview_range, frame_preview_start, frame_preview_end), frames [1, 1962] "
 "fps 30, markers 13 B036-B048 marker_cameras 0, view_layers ViewLayer and Under "
 "the prints layers_use_true 2, handlers load_post only, frame_current 1957 in "
 "geom/sdna. Decide before spec fill: (1) GEN declares every scene field "
 "explicitly (frames 1-1962, fps 30, frame_step/fps_base contract, METRIC unit "
 "scale contract, gravity declared, simplify off, preview range off, single "
 "scene, active view layer named) and the check reads them back from the built "
 "scene, missing key ABSENT-UNRECORDED never clean, NONFINITE/FAIL-CONTRACT/"
 "FAIL-FRAME-RANGE/UNKNOWN-UNIT-SYSTEM refuse; (2) markers 13 carry declared or "
 "regenerate from beats, monotonic in range, marker camera declared per marker; "
 "(3) view layers declared by name with use and active layer, dropping/switching "
 "off declared with the compositor decision; (4) zero frame/render handlers "
 "declared, custom props unit/preceding frames/lead_frames/retime declared or "
 "dropped by name, cycles prop string never carries; (5) saved frame_current "
 "declared, build never depends on it.")
def f(dd):
    if not any(j['id'] == 'REV-U4-SCENE-DATA-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-SCENE-DATA-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 58 bad 0 NONFINITE FAIL-CONTRACT ABSENT-UNRECORDED FAIL-FRAME-RANGE UNKNOWN-UNIT-SYSTEM PASS; reference_u3_source source 34 judged 22 named_unjudged 12 difference 0 PASS 20',
               'source': 'unit3-build/dump/dump-v9.json + synthetic plants',
               'basis': 'classify+judge same code path as live', 'cwd': 'PROJ',
               'command': 'python3 work/u4-scene-data-audit/audit.py --known-bad',
               'log': 'work/u4-scene-data-audit/known-bad.log'},
              {'claim': 'u4 source 36 judged 24 named_unjudged 12 difference 0; verdicts ABSENT-UNRECORDED 12 PASS 20 PASS-OWNED-ELSEWHERE 4; recorded_fields 24 absent_fields 12; frames [1, 1962] frame_count 1962 fps 30; markers 13 marker_cameras 0; layers_use_true 2; frame_current 1957; synonym_keys 17 count_outside 13; scene_fields_csv_rows 36',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json',
               'basis': 'every claimed scene field row judged or named absent; rerun diff-empty',
               'cwd': 'PROJ',
               'command': 'python3 work/u4-scene-data-audit/audit.py --u4',
               'log': 'work/u4-scene-data-audit/run.log'}],
              'hostile': [{'shape': 'non-contract frame_step/fps_base/unit/gravity/simplify invisible in dump read as clean; missing scene key defaulting clean in GEN check',
                           'result': 'absent 12 named ABSENT-UNRECORDED; plants NONFINITE/FAIL-CONTRACT/UNKNOWN-UNIT-SYSTEM by name; consumer requires built-scene read-back'}]},
             census_evidence={'censuses': [
              {'source': 'every claimed scene field: top-level scene keys plus frames/blender in unit4-build/dump/dump-v3.json, plus task-named absent Blender scene fields',
               'source_count': 36, 'judged_count': 24, 'named_unjudged_count': 12,
               'unjudged_reasons': ['extractor never records frame_step, frame_current, fps_base, unit_system, scale_length, gravity, use_simplify, scene_count, active_view_layer, use_preview_range, frame_preview_start, frame_preview_end; GEN read-back owns them'],
               'command': 'python3 work/u4-scene-data-audit/audit.py --u4',
               'cwd': 'PROJ', 'log': 'work/u4-scene-data-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-scene-data-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-scene-data-audit/known-bad.log', 'work/u4-scene-data-audit/run.log', 'work/u4-scene-data-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-SCENE-DATA-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-SCENE-DATA-AUDIT')
            if 'U4-SCENE-DATA-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = jobsdb.read()
g = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-SCENE-DATA-AUDIT' in g['task'], 'U4-SCENE-DATA-AUDIT' in g['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-SCENE-DATA-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-SCENE-DATA-AUDIT'], 'jobs', len(d['jobs']))
