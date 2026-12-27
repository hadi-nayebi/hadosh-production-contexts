import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-ARMATURE-LATTICE-AUDIT-2', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 armature lattice audit redo',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-ARMATURE-LATTICE-AUDIT-2'], 'reviews': ['U4-ARMATURE-LATTICE-AUDIT-2'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-ARMATURE-LATTICE-AUDIT-2 redo of the REV-U4-ARMATURE-LATTICE-AUDIT "
  "must-fix against evidence work/u4-armature-lattice-audit-2/ (README, known-bad.log, "
  "run.log, rerun.log, run.before.log, armature-lattice.before.csv) and the fixed "
  "work/u4-armature-lattice-audit/audit.py + README: ELEMENT_TYPES exactly the five "
  "api/4.3 Metaelem Type Items names BALL CAPSULE PLANE ELLIPSOID CUBE, legacy TUBE "
  "plant UNKNOWN-TYPE through classify+judge, known-bad plants 53 bad 0, live run "
  "unchanged source 1376 judged 1376 named_unjudged 0 difference 0 PASS-NONE 1376 "
  "armature_objects 0 lattice_objects 0 meta_objects 0, CSV byte-identical, Unit 3 "
  "reference source 1631 PASS-NONE 1631, decisions in U4-GEN-INPUTS stand. Verdict "
  "right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. "
  "Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only redo evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, PASS-NONE 1631 of 1631',
  'known_bad': 'legacy TUBE element type refused UNKNOWN-TYPE by name through classify+judge',
  'live_shape': 'census source 1376 judged 1376 named_unjudged 0 difference 0'}}
def f(dd):
    if not any(j['id'] == 'REV-U4-ARMATURE-LATTICE-AUDIT-2' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-ARMATURE-LATTICE-AUDIT-2':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 53 bad 0 UNKNOWN-TYPE legacy TUBE',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-ARMATURE-LATTICE-AUDIT-2 -- nice -n 15 python3 work/u4-armature-lattice-audit/audit.py --known-bad',
               'log': 'work/u4-armature-lattice-audit-2/known-bad.log'},
              {'claim': 'source 1376 judged 1376 named_unjudged 0 difference 0; PASS-NONE 1376; armature_objects 0; lattice_objects 0; meta_objects 0; datablocks_recorded 0; count_outside 0; BEVEL 253 WEIGHTED_NORMAL 253 armature_modifiers 0 lattice_modifiers 0; bone_parents 0; extractor_armature_reads 0; reference_u3_source source 1631 PASS-NONE 1631; armature_lattice_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every object record judged; rerun diff-empty, run output and CSV byte-identical to before',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-ARMATURE-LATTICE-AUDIT-2 -- nice -n 15 python3 work/u4-armature-lattice-audit/audit.py --u4',
               'log': 'work/u4-armature-lattice-audit-2/run.log'}],
              'hostile': [{'shape': 'spec declaring a legacy TUBE metaball element passing the pre-Blender judge and raising mid-session in Blender',
                           'result': 'ELEMENT_TYPES is the five api/4.3 Metaelem names; TUBE plant UNKNOWN-TYPE by name; live census unchanged PASS-NONE 1376 difference 0, elements 0'}]},
             census_evidence={'censuses': [
              {'source': 'every object record in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras',
               'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-armature-lattice-audit/audit.py --u4', 'cwd': 'PROJ',
               'log': 'work/u4-armature-lattice-audit-2/run.log'}]},
             prose_count_evidence={'files': [
              {'path': 'work/u4-armature-lattice-audit-2/README.md', 'cwd': 'PROJ',
               'logs': ['work/u4-armature-lattice-audit-2/known-bad.log',
                        'work/u4-armature-lattice-audit-2/run.log',
                        'work/u4-armature-lattice-audit-2/rerun.log'],
               'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                          {'token': '4', 'reason': 'unit number, not a count'},
                          {'token': '3', 'reason': 'unit number, not a count'},
                          {'token': 'api/4.3', 'reason': 'Blender api version, not a count'}]},
              {'path': 'work/u4-armature-lattice-audit/README.md', 'cwd': 'PROJ',
               'logs': ['work/u4-armature-lattice-audit-2/known-bad.log',
                        'work/u4-armature-lattice-audit-2/run.log',
                        'work/u4-armature-lattice-audit-2/rerun.log'],
               'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                          {'token': 'dump-v3', 'reason': 'file name, not a count'},
                          {'token': '4', 'reason': 'unit number, not a count'},
                          {'token': '3', 'reason': 'unit number, not a count'},
                          {'token': 'api/4.3', 'reason': 'Blender api version, not a count'},
                          {'token': '1', 'reason': 'decision number, not a count'},
                          {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-ARMATURE-LATTICE-AUDIT-2' not in j['depends_on']:
                j['depends_on'].append('U4-ARMATURE-LATTICE-AUDIT-2')
            note = (" Correction from U4-ARMATURE-LATTICE-AUDIT-2 (Dec 26, evidence "
                    "work/u4-armature-lattice-audit-2/README.md, known-bad plants 53 bad 0): "
                    "metaball element types are exactly BALL/CAPSULE/PLANE/ELLIPSOID/CUBE "
                    "(api/4.3 Metaelem Type Items); legacy TUBE refuses UNKNOWN-TYPE by name.")
            if 'U4-ARMATURE-LATTICE-AUDIT-2' not in j['task']:
                j['task'] += note
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-ARMATURE-LATTICE-AUDIT-2' in j['task'],
      'U4-ARMATURE-LATTICE-AUDIT-2' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-ARMATURE-LATTICE-AUDIT-2'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-ARMATURE-LATTICE-AUDIT-2'],
      'jobs', len(d['jobs']))
