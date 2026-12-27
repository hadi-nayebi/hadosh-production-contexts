import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-ARMATURE-LATTICE-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 armature lattice audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-ARMATURE-LATTICE-AUDIT'], 'reviews': ['U4-ARMATURE-LATTICE-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-ARMATURE-LATTICE-AUDIT against its task/claim_proof and evidence "
  "work/u4-armature-lattice-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "armature-lattice.csv): known-bad duplicate-bone/blank/NaN-length/unknown-pose/"
  "unknown-interp/unknown-type/legacy-HAIR/unknown-owner plants through classify+judge, "
  "census source 1376 judged 1376 named_unjudged 0 difference 0, PASS-NONE 1376 "
  "armature_objects 0 lattice_objects 0 meta_objects 0 datablocks_recorded 0, "
  "modifiers BEVEL 253 WEIGHTED_NORMAL 253 armature_modifiers 0 lattice_modifiers 0, "
  "bone_parents 0, Unit 3 reference source 1631 PASS-NONE 1631, decisions landed in "
  "U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record "
  "spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, PASS-NONE 1631 of 1631',
  'known_bad': 'planted duplicate bone, blank, NaN-length, unknown-pose/interp/type and unknown-owner records refused by name',
  'live_shape': 'census source 1376 judged 1376 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-ARMATURE-LATTICE-AUDIT (Dec 26, evidence "
 "work/u4-armature-lattice-audit/README.md + armature-lattice.csv 1376 rows, known-bad "
 "plants 52 bad 0, Unit 3 reference source 1631 PASS-NONE 1631): census source 1376 "
 "judged 1376 named_unjudged 0 difference 0, PASS-NONE 1376 armature_objects 0 "
 "lattice_objects 0 meta_objects 0 datablocks_recorded 0, field_synonyms claimed 0 "
 "count_outside 0, extractor family reads 0, modifiers BEVEL 253 WEIGHTED_NORMAL 253 "
 "armature_modifiers 0 lattice_modifiers 0, bone_parents 0. "
 "Decide before spec fill: "
 "(1) GEN armature, lattice and metaball objects declared by owner and datablock "
 "name, or zero by declaration; GEN check reads armatures, lattices and metaballs "
 "from the built scene re-proving zero NONFINITE/UNKNOWN-POSE/UNKNOWN-INTERP/"
 "UNKNOWN-TYPE/FAIL-RANGE/UNKNOWN-OWNER/UNRECORDED (dump records none, and an orphan "
 "datablock is invisible in it); (2) every bone declared by armature and name with "
 "length, parent, use_deform and pose_position, every cage by points counts and "
 "interpolation per axis, every element by type, radius and stiffness under a "
 "declared threshold and resolution, or dropped by name, shared datablocks declared "
 "once and named by each object; (3) an armature or lattice modifier, or a bone "
 "parent, with no declared armature or lattice object refused by name, and a "
 "declared object with an undeclared modifier or bone parent refused by name.")
def f(dd):
    if not any(j['id'] == 'REV-U4-ARMATURE-LATTICE-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-ARMATURE-LATTICE-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 52 bad 0 NONFINITE UNKNOWN-POSE UNKNOWN-INTERP UNKNOWN-TYPE FAIL-RANGE UNRECORDED PASS-NONE UNKNOWN-OWNER PASS',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-ARMATURE-LATTICE-AUDIT -- nice -n 15 python3 work/u4-armature-lattice-audit/audit.py --known-bad',
               'log': 'work/u4-armature-lattice-audit/known-bad.log'},
              {'claim': 'source 1376 judged 1376 named_unjudged 0 difference 0; PASS-NONE 1376; armature_objects 0; lattice_objects 0; meta_objects 0; datablocks_recorded 0; count_outside 0; BEVEL 253 WEIGHTED_NORMAL 253 armature_modifiers 0 lattice_modifiers 0; bone_parents 0; extractor_armature_reads 0; reference_u3_source source 1631 PASS-NONE 1631; armature_lattice_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every object record judged; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-ARMATURE-LATTICE-AUDIT -- nice -n 15 python3 work/u4-armature-lattice-audit/audit.py --u4',
               'log': 'work/u4-armature-lattice-audit/run.log'}],
              'hostile': [{'shape': 'recorded bone, cage or element with duplicate name, nonfinite length/radius, unknown pose/interp/type or out-of-range value passing as declared GEN state; orphan datablock invisible in dump read as clean',
                           'result': 'plants NONFINITE/UNKNOWN-POSE/UNKNOWN-INTERP/UNKNOWN-TYPE/FAIL-RANGE/UNKNOWN-OWNER by name; live object census armature_objects 0 lattice_objects 0 meta_objects 0 PASS-NONE 1376, census difference 0 count_outside 0, modifier channel armature_modifiers 0 lattice_modifiers 0, bone_parents 0, orphan datablock named as limit with GEN built-scene read-back decision'}]},
             census_evidence={'censuses': [
              {'source': 'every object record in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras',
               'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-armature-lattice-audit/audit.py --u4', 'cwd': 'PROJ',
               'log': 'work/u4-armature-lattice-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-armature-lattice-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-armature-lattice-audit/known-bad.log', 'work/u4-armature-lattice-audit/run.log',
                       'work/u4-armature-lattice-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': 'dump-v3', 'reason': 'file name, not a count'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-ARMATURE-LATTICE-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-ARMATURE-LATTICE-AUDIT')
            if 'U4-ARMATURE-LATTICE-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-ARMATURE-LATTICE-AUDIT' in j['task'],
      'U4-ARMATURE-LATTICE-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-ARMATURE-LATTICE-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-ARMATURE-LATTICE-AUDIT'],
      'jobs', len(d['jobs']))
