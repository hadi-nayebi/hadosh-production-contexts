import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-PALETTE-BRUSH-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 palette and brush audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-PALETTE-BRUSH-AUDIT'], 'reviews': ['U4-PALETTE-BRUSH-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-PALETTE-BRUSH-AUDIT against its task/claim_proof and evidence "
  "work/u4-palette-brush-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "palette-brush.csv): known-bad duplicate/blank/NaN/unknown-blend/unknown-family/"
  "unknown-owner plants through classify+judge, census source 1376 judged 1376 "
  "named_unjudged 0 difference 0, UNRECORDED 1376, palettes_recorded 0 "
  "brushes_recorded 0, synonym count_outside 0, Unit 3 reference source 1631 "
  "UNRECORDED 1631, decisions landed in U4-GEN-INPUTS. Verdict right way or "
  "shortcut, must-fix/archive; record spelling_shape_evidence on close. "
  "Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, source 1631 UNRECORDED 1631',
  'known_bad': 'planted duplicate, blank, NaN, unknown-blend, unknown-family and unknown-owner rows refused by name',
  'live_shape': 'census source 1376 judged 1376 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-PALETTE-BRUSH-AUDIT (Dec 26, evidence "
 "work/u4-palette-brush-audit/README.md + palette-brush.csv 1376 rows, known-bad "
 "plants 48 bad 0, Unit 3 reference source 1631 UNRECORDED 1631): census source "
 "1376 judged 1376 named_unjudged 0 difference 0, UNRECORDED 1376, "
 "palettes_recorded 0 brushes_recorded 0 paint_recorded 0, field_synonyms "
 "count_outside 0, extractor palette/brush/paint reads 0. Decide before spec "
 "fill: (1) GEN palettes declared by name with every color, or zero by "
 "declaration; GEN check reads bpy.data.palettes from the built scene "
 "re-proving zero NONFINITE/FAIL-RANGE/UNKNOWN-FAMILY, undeclared palette "
 "refused by name; (2) GEN brushes declared by name with blend, size, "
 "strength, weight, color and use_paint flags, or zero by declaration; GEN "
 "check reads bpy.data.brushes from the built scene re-proving zero "
 "NONFINITE/UNKNOWN-BLEND/FAIL-RANGE/UNKNOWN-FAMILY, undeclared brush refused "
 "by name; (3) GEN paint state declared explicitly, active brush and palette "
 "per paint mode named or none by declaration, a paint consumer with no "
 "declared brush or palette refused by name.")
def f(dd):
    if not any(j['id'] == 'REV-U4-PALETTE-BRUSH-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-PALETTE-BRUSH-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 48 bad 0 NONFINITE UNKNOWN-BLEND UNKNOWN-FAMILY UNKNOWN-OWNER FAIL-RANGE UNRECORDED PASS',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-PALETTE-BRUSH-AUDIT -- nice -n 15 python3 work/u4-palette-brush-audit/audit.py --known-bad',
               'log': 'work/u4-palette-brush-audit/known-bad.log'},
              {'claim': 'source 1376 judged 1376 named_unjudged 0 difference 0; UNRECORDED 1376; palettes_recorded 0 brushes_recorded 0 paint_recorded 0; brush_name_objects 37 paint_name_objects 1; count_outside 0; reference_u3 source 1631 judged 1631 difference 0 UNRECORDED 1631; palette_brush_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every object record judged; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-PALETTE-BRUSH-AUDIT -- nice -n 15 python3 work/u4-palette-brush-audit/audit.py',
               'log': 'work/u4-palette-brush-audit/run.log'}],
              'hostile': [{'shape': 'palette or brush datablock (orphan or active paint brush/palette) carried silently into GEN because no family is recorded',
                           'result': 'plants NONFINITE/UNKNOWN-BLEND/UNKNOWN-FAMILY/FAIL-RANGE by name; live palettes_recorded 0 brushes_recorded 0, census difference 0 count_outside 0, presence named unmeasured'}]},
             census_evidence={'censuses': [
              {'source': 'every object record in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras with names stripped',
               'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-palette-brush-audit/audit.py', 'cwd': 'PROJ',
               'log': 'work/u4-palette-brush-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-palette-brush-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-palette-brush-audit/known-bad.log', 'work/u4-palette-brush-audit/run.log',
                       'work/u4-palette-brush-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': 'api/4.3', 'reason': 'Blender API version, not a count'},
                         {'token': 'api/4.0', 'reason': 'Blender API version, not a count'},
                         {'token': 'dump-v3', 'reason': 'filename, not a count'},
                         {'token': 'geom-v3', 'reason': 'filename, not a count'},
                         {'token': 'sdna-v3', 'reason': 'filename, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-PALETTE-BRUSH-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-PALETTE-BRUSH-AUDIT')
            if 'U4-PALETTE-BRUSH-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-PALETTE-BRUSH-AUDIT' in j['task'],
      'U4-PALETTE-BRUSH-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-PALETTE-BRUSH-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-PALETTE-BRUSH-AUDIT'],
      'jobs', len(d['jobs']))
