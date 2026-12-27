import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-UV-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 UV audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-UV-AUDIT'], 'reviews': ['U4-UV-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-UV-AUDIT against its task/claim_proof and evidence "
  "work/u4-uv-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "uv-layers.csv): known-bad duplicate/blank/NaN-coord/dead/no-UV/unknown-owner plants "
  "through classify+judge, census source 1376 judged 1376 named_unjudged 0 difference 0, "
  "UNRECORDED 1021 RECORDED-ATTR 1 PASS-NONE 354, one UVMap attribute owner Photo | Full frame "
  "with the only tex_image consumer, Unit 3 reference source 1631 UNRECORDED 1217, "
  "decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; "
  "record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, UNRECORDED 1217 of 1631',
  'known_bad': 'planted duplicate, blank, NaN-coordinate, dead, consumer-without-layer and unknown-owner layers refused by name',
  'live_shape': 'census source 1376 judged 1376 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-UV-AUDIT (Dec 26, evidence "
 "work/u4-uv-audit/README.md + uv-layers.csv 1376 rows, known-bad plants "
 "32 bad 0, Unit 3 reference source 1631 UNRECORDED 1217): census source 1376 judged "
 "1376 named_unjudged 0 difference 0, UNRECORDED 1021 RECORDED-ATTR 1 PASS-NONE 354, "
 "field_synonyms claimed 0 count_outside 0, extractor reads 0, uv_attr_owners 1 "
 "(Photo | Full frame UVMap, consumer B040 | Photograph), tex_image_materials 1. "
 "Decide before spec fill: (1) GEN UV layers declared by owner and layer name with "
 "active/active_render flags and coordinate range, or dropped by name; GEN check reads "
 "uv_layers from the built scene re-proving zero NONFINITE/FAIL-NO-UV/DEAD/UNKNOWN-OWNER "
 "(dump records none beyond one attribute name); (2) photo surface named: Photo | Full frame "
 "declares its UVMap layer explicitly, active_render true, coordinates covering the full "
 "frame, since its material samples the packed photograph; a second or renamed layer "
 "declared by name or refused; (3) every other GEN mesh declares zero UV layers or each "
 "layer by owner and name, a layer no material samples dropped by name, an image-texture "
 "material on a mesh with no declared layer refused by name.")
def f(dd):
    if not any(j['id'] == 'REV-U4-UV-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-UV-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 32 bad 0 NONFINITE FAIL-NO-UV DEAD RECORDED-ATTR UNRECORDED PASS-NONE UNKNOWN-OWNER PASS',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-UV-AUDIT -- nice -n 15 python3 work/u4-uv-audit/audit.py --known-bad',
               'log': 'work/u4-uv-audit/known-bad.log'},
              {'claim': 'source 1376 judged 1376 named_unjudged 0 difference 0; UNRECORDED 1021 RECORDED-ATTR 1 PASS-NONE 354; uv_attr_owners 1; count_outside 0; tex_image_materials 1 objects_with_consumer 1; extractor_uv_layers_reads 0; geom_meshes 1022; reference_u3_source source 1631 UNRECORDED 1217 RECORDED-ATTR 1 PASS-NONE 413; uv_layers_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every object record judged; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-UV-AUDIT -- nice -n 15 python3 work/u4-uv-audit/audit.py --u4',
               'log': 'work/u4-uv-audit/run.log'}],
              'hostile': [{'shape': 'recorded UV layer with duplicate/blank name, two active flags, nonfinite coordinates, no consumer, or an image-texture consumer with no layer passing as declared GEN state; unrecorded layers read as clean',
                           'result': 'plants NONFINITE/DEAD/FAIL-NO-UV/UNKNOWN-OWNER by name; live absence verdicts UNRECORDED 1021, never PASS, census difference 0 count_outside 0'}]},
             census_evidence={'censuses': [
              {'source': 'every object record in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras',
               'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-uv-audit/audit.py --u4', 'cwd': 'PROJ',
               'log': 'work/u4-uv-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-uv-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-uv-audit/known-bad.log', 'work/u4-uv-audit/run.log',
                       'work/u4-uv-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-UV-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-UV-AUDIT')
            if 'U4-UV-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('depends has U4-UV-AUDIT', 'U4-UV-AUDIT' in j['depends_on'],
      'task has consumer', 'U4-UV-AUDIT' in j['task'])
print([(x['id'], x['status']) for x in d['jobs']
       if x['id'] in ('U4-UV-AUDIT', 'REV-U4-UV-AUDIT')])
