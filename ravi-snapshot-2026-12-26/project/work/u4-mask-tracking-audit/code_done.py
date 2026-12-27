import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-MASK-TRACKING-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 mask and tracking audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-MASK-TRACKING-AUDIT'], 'reviews': ['U4-MASK-TRACKING-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-MASK-TRACKING-AUDIT against its task/claim_proof and evidence "
  "work/u4-mask-tracking-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "mask-tracking.csv): known-bad duplicate/blank/NaN/unknown-blend/unknown-source plants "
  "through classify+judge, census source 1376 judged 1376 named_unjudged 0 difference 0, "
  "PASS-NONE 1376, masks_recorded 0 movieclips_recorded 0, count_outside 0, "
  "Unit 3 reference source 1631 PASS-NONE 1631, decisions landed in U4-GEN-INPUTS. "
  "Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence "
  "on close. Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, source 1631 PASS-NONE 1631',
  'known_bad': 'planted duplicate, blank, NaN, unknown-blend and unknown-source rows refused by name',
  'live_shape': 'census source 1376 judged 1376 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-MASK-TRACKING-AUDIT (Dec 26, evidence "
 "work/u4-mask-tracking-audit/README.md + mask-tracking.csv 1376 rows, known-bad plants "
 "45 bad 0, Unit 3 reference source 1631 PASS-NONE 1631): census source 1376 "
 "judged 1376 named_unjudged 0 difference 0, PASS-NONE 1376, masks_recorded 0 "
 "movieclips_recorded 0 tracks_recorded 0, top_level_keys 16 counts_keys 13 "
 "masks_key 0 movieclips_key 0, field_synonyms count_outside 0, extractor mask reads 0 "
 "movieclip reads 0 tracking reads 0, mask_modifiers 0 tracking_constraints 0 "
 "clip_nodes 0 sequencer_strips 0 active_clip_recorded 0. Decide before spec fill: "
 "(1) GEN masks declared by name with frame range, every layer by name with blend, "
 "alpha and spline count, or zero by declaration; GEN check reads bpy.data.masks "
 "from the built scene re-proving zero NONFINITE/UNKNOWN-BLEND/FAIL-RANGE/UNRECORDED; "
 "(2) GEN movieclips declared by name with source, filepath, fps, frame_duration, "
 "frame_offset, frame_start, track count and use_proxy, or zero by declaration, "
 "declared filepath must exist, tracking tracks and markers declared by clip and "
 "name or zero, GEN check reads bpy.data.movieclips from the built scene re-proving "
 "zero UNKNOWN-SOURCE/NONFINITE/FAIL-RANGE/UNRECORDED; (3) a mask modifier, tracking "
 "constraint, clip or mask compositor node, MASK or MOVIECLIP sequencer strip, or "
 "scene active_clip without a declared mask or movieclip (or vice versa) refused "
 "by name.")
def f(dd):
    if not any(j['id'] == 'REV-U4-MASK-TRACKING-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-MASK-TRACKING-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 45 bad 0 NONFINITE UNKNOWN-OWNER UNRECORDED UNKNOWN-BLEND UNKNOWN-SOURCE FAIL-RANGE PASS-NONE PASS-RECORDED',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-MASK-TRACKING-AUDIT -- nice -n 15 python3 work/u4-mask-tracking-audit/audit.py --known-bad',
               'log': 'work/u4-mask-tracking-audit/known-bad.log'},
              {'claim': 'source 1376 judged 1376 named_unjudged 0 difference 0; PASS-NONE 1376; masks_recorded 0 movieclips_recorded 0 tracks_recorded 0; mask_modifiers 0 tracking_constraints 0 clip_nodes 0 sequencer_strips 0 active_clip_recorded 0; count_outside 0; reference_u3 source 1631 judged 1631 difference 0 PASS-NONE 1631; mask_tracking_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every object record judged; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-MASK-TRACKING-AUDIT -- nice -n 15 python3 work/u4-mask-tracking-audit/audit.py --u4',
               'log': 'work/u4-mask-tracking-audit/run.log'}],
              'hostile': [{'shape': 'orphan mask or movieclip datablock with tracking data carried silently into GEN because dump records no masks/movieclips family',
                           'result': 'plants UNKNOWN-BLEND/UNKNOWN-SOURCE/FAIL-RANGE/UNRECORDED by name; live masks_recorded 0 movieclips_recorded 0, every consumer channel 0, census difference 0 count_outside 0'}]},
             census_evidence={'censuses': [
              {'source': 'every object record in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras',
               'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-mask-tracking-audit/audit.py --u4', 'cwd': 'PROJ',
               'log': 'work/u4-mask-tracking-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-mask-tracking-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-mask-tracking-audit/known-bad.log', 'work/u4-mask-tracking-audit/run.log',
                       'work/u4-mask-tracking-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-MASK-TRACKING-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-MASK-TRACKING-AUDIT')
            if 'U4-MASK-TRACKING-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-MASK-TRACKING-AUDIT' in j['task'],
      'U4-MASK-TRACKING-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-MASK-TRACKING-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-MASK-TRACKING-AUDIT'],
      'jobs', len(d['jobs']))
