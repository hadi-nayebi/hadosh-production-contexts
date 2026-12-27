import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-COLOR-ATTRIBUTE-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 color attribute audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-COLOR-ATTRIBUTE-AUDIT'], 'reviews': ['U4-COLOR-ATTRIBUTE-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-COLOR-ATTRIBUTE-AUDIT against its task/claim_proof and evidence "
  "work/u4-color-attribute-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "color-attributes.csv): known-bad duplicate/blank/NaN-stat/domain/type/dead/"
  "unknown-owner plants through classify+judge, census source 1376 judged 1376 "
  "named_unjudged 0 difference 0, UNRECORDED 1022 PASS-NONE 354 color_attrs_recorded 0, "
  "materials 224 consumer_materials 0, Unit 3 reference source 1631 UNRECORDED 1218, "
  "decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; "
  "record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, UNRECORDED 1218 of 1631',
  'known_bad': 'planted duplicate, blank, NaN-stat, wrong-domain/type, dead and unknown-owner colour attributes refused by name',
  'live_shape': 'census source 1376 judged 1376 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-COLOR-ATTRIBUTE-AUDIT (Dec 26, evidence "
 "work/u4-color-attribute-audit/README.md + color-attributes.csv 1376 rows, known-bad plants "
 "41 bad 0, Unit 3 reference source 1631 UNRECORDED 1218): census source 1376 judged "
 "1376 named_unjudged 0 difference 0, UNRECORDED 1022 PASS-NONE 354 color_attrs_recorded 0, "
 "field_synonyms claimed 0 count_outside 0, extractor reads 0, mesh attr names only "
 "position/sharp_face/material_index/UVMap, materials 224 consumer_materials 0, object "
 "colour white on every object. Decide before spec fill: (1) GEN color attributes declared "
 "by owner and name with domain, data_type, active and render state and value range, or "
 "dropped by name; GEN check reads color_attributes, active_color and render_color from "
 "the built scene re-proving zero NONFINITE/UNKNOWN-DOMAIN/FAIL-DOMAIN/UNKNOWN-TYPE/"
 "FAIL-TYPE/FAIL-RANGE/DEAD (dump records none); (2) every ShaderNodeAttribute or "
 "ShaderNodeVertexColor consumer declared with the attribute name it samples, a consumer "
 "naming an undeclared attribute refused by name, declared-zero consumer state re-proved "
 "on the built scene; (3) dead colour attributes with no material consumer dropped by "
 "name, object colour declared separately from colour attributes, white unless a family "
 "declares a tint.")
def f(dd):
    if not any(j['id'] == 'REV-U4-COLOR-ATTRIBUTE-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-COLOR-ATTRIBUTE-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 41 bad 0 NONFINITE UNKNOWN-DOMAIN FAIL-DOMAIN UNKNOWN-TYPE FAIL-TYPE FAIL-RANGE FAIL-NO-COLOR DEAD UNRECORDED PASS-NONE UNKNOWN-OWNER PASS',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-COLOR-ATTRIBUTE-AUDIT -- nice -n 15 python3 work/u4-color-attribute-audit/audit.py --known-bad',
               'log': 'work/u4-color-attribute-audit/known-bad.log'},
              {'claim': 'source 1376 judged 1376 named_unjudged 0 difference 0; UNRECORDED 1022 PASS-NONE 354; color_attrs_recorded 0; count_outside 0; materials 224 consumer_materials 0; extractor reads 0; reference_u3_source source 1631 UNRECORDED 1218 PASS-NONE 413; color_attributes_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every object record judged; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-COLOR-ATTRIBUTE-AUDIT -- nice -n 15 python3 work/u4-color-attribute-audit/audit.py --u4',
               'log': 'work/u4-color-attribute-audit/run.log'}],
              'hostile': [{'shape': 'recorded colour attribute with duplicate/blank name, nonfinite stats, wrong domain/type, or no consumer passing as declared GEN state; unrecorded colour attributes read as clean',
                           'result': 'plants NONFINITE/UNKNOWN-DOMAIN/FAIL-DOMAIN/UNKNOWN-TYPE/FAIL-TYPE/FAIL-RANGE/DEAD/UNKNOWN-OWNER by name; live absence verdicts UNRECORDED 1022, never PASS, census difference 0 count_outside 0'}]},
             census_evidence={'censuses': [
              {'source': 'every object record in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras',
               'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-color-attribute-audit/audit.py --u4', 'cwd': 'PROJ',
               'log': 'work/u4-color-attribute-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-color-attribute-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-color-attribute-audit/known-bad.log', 'work/u4-color-attribute-audit/run.log',
                       'work/u4-color-attribute-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-COLOR-ATTRIBUTE-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-COLOR-ATTRIBUTE-AUDIT')
            if 'U4-COLOR-ATTRIBUTE-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-COLOR-ATTRIBUTE-AUDIT' in j['task'],
      'U4-COLOR-ATTRIBUTE-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-COLOR-ATTRIBUTE-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-COLOR-ATTRIBUTE-AUDIT'],
      'jobs', len(d['jobs']))
