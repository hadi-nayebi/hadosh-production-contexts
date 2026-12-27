import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-PHYSICS-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 physics state audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-PHYSICS-AUDIT'], 'reviews': ['U4-PHYSICS-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-PHYSICS-AUDIT against its task/claim_proof and evidence "
  "work/u4-physics-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "physics.csv): known-bad duplicate/blank/NaN-mass/unknown-type/unknown-owner "
  "plants through classify+judge, census source 1376 judged 1376 named_unjudged 0 "
  "difference 0, UNRECORDED 1376 bodies_recorded 0, modifiers BEVEL 253 "
  "WEIGHTED_NORMAL 253 physics_modifiers 0, Unit 3 reference source 1631 "
  "UNRECORDED 1631, decisions landed in U4-GEN-INPUTS. Verdict right way or "
  "shortcut, must-fix/archive; record spelling_shape_evidence on close. "
  "Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, UNRECORDED 1631 of 1631',
  'known_bad': 'planted duplicate, blank, NaN-mass, unknown-type and unknown-owner bodies refused by name',
  'live_shape': 'census source 1376 judged 1376 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-PHYSICS-AUDIT (Dec 26, evidence "
 "work/u4-physics-audit/README.md + physics.csv 1376 rows, known-bad plants "
 "32 bad 0, Unit 3 reference source 1631 UNRECORDED 1631): census source 1376 "
 "judged 1376 named_unjudged 0 difference 0, UNRECORDED 1376 bodies_recorded 0, "
 "field_synonyms claimed 0 count_outside 0, extractor reads 0, modifiers BEVEL 253 "
 "WEIGHTED_NORMAL 253 physics_modifiers 0, scene rigid_body_world recorded 0. "
 "Decide before spec fill: "
 "(1) GEN rigid bodies declared by owner with type, mass and enabled, or zero by "
 "declaration; GEN check reads rigid_body from the built scene re-proving zero "
 "NONFINITE/UNKNOWN-TYPE/FAIL-RANGE/UNKNOWN-OWNER (dump records none); "
 "(2) rigid_body_world declared with settings or absent by declaration, scene "
 "gravity declared explicitly, declared body with no declared world or world "
 "with no declared body refused by name; "
 "(3) physics modifiers (cloth/soft/fluid/collision/dynamic-paint) declared by "
 "owner and kind with settings or zero by declaration, modifier channel is a "
 "presence proof; force fields declared by owner with type and strength or "
 "zero by declaration.")
def f(dd):
    if not any(j['id'] == 'REV-U4-PHYSICS-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-PHYSICS-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 32 bad 0 NONFINITE UNKNOWN-TYPE FAIL-RANGE UNRECORDED UNKNOWN-OWNER PASS',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-PHYSICS-AUDIT -- nice -n 15 python3 work/u4-physics-audit/audit.py --known-bad',
               'log': 'work/u4-physics-audit/known-bad.log'},
              {'claim': 'source 1376 judged 1376 named_unjudged 0 difference 0; UNRECORDED 1376; bodies_recorded 0; count_outside 0; BEVEL 253 WEIGHTED_NORMAL 253 physics_modifiers 0; extractor reads 0; reference_u3_source source 1631 UNRECORDED 1631; physics_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every object record judged; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-PHYSICS-AUDIT -- nice -n 15 python3 work/u4-physics-audit/audit.py --u4',
               'log': 'work/u4-physics-audit/run.log'}],
              'hostile': [{'shape': 'recorded rigid body with duplicate/blank owner, nonfinite mass, unknown type or mass below doc floor passing as declared GEN state; unrecorded physics read as clean',
                           'result': 'plants NONFINITE/UNKNOWN-TYPE/FAIL-RANGE/UNKNOWN-OWNER by name; live absence verdicts UNRECORDED 1376, never PASS, census difference 0 count_outside 0, modifier channel physics_modifiers 0'}]},
             census_evidence={'censuses': [
              {'source': 'every object record in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras',
               'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-physics-audit/audit.py --u4', 'cwd': 'PROJ',
               'log': 'work/u4-physics-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-physics-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-physics-audit/known-bad.log', 'work/u4-physics-audit/run.log',
                       'work/u4-physics-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-PHYSICS-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-PHYSICS-AUDIT')
            if 'U4-PHYSICS-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-PHYSICS-AUDIT' in j['task'],
      'U4-PHYSICS-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-PHYSICS-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-PHYSICS-AUDIT'],
      'jobs', len(d['jobs']))
