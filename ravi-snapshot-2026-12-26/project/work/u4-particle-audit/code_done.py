import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-PARTICLE-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 particle system audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-PARTICLE-AUDIT'], 'reviews': ['U4-PARTICLE-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-PARTICLE-AUDIT against its task/claim_proof and evidence "
  "work/u4-particle-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "particles.csv): known-bad duplicate/blank/NaN-count/unknown-type/unknown-owner "
  "plants through classify+judge, census source 1376 judged 1376 named_unjudged 0 "
  "difference 0, UNRECORDED 1376 systems_recorded 0, modifiers BEVEL 253 "
  "WEIGHTED_NORMAL 253 particle_system_modifiers 0, Unit 3 reference source 1631 "
  "UNRECORDED 1631, decisions landed in U4-GEN-INPUTS. Verdict right way or "
  "shortcut, must-fix/archive; record spelling_shape_evidence on close. "
  "Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, UNRECORDED 1631 of 1631',
  'known_bad': 'planted duplicate, blank, NaN-count, unknown-type and unknown-owner systems refused by name',
  'live_shape': 'census source 1376 judged 1376 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-PARTICLE-AUDIT (Dec 26, evidence "
 "work/u4-particle-audit/README.md + particles.csv 1376 rows, known-bad plants "
 "39 bad 0, Unit 3 reference source 1631 UNRECORDED 1631): census source 1376 "
 "judged 1376 named_unjudged 0 difference 0, UNRECORDED 1376 systems_recorded 0, "
 "field_synonyms claimed 0 count_outside 0, extractor reads 0, modifiers BEVEL 253 "
 "WEIGHTED_NORMAL 253 particle_system_modifiers 0. Decide before spec fill: "
 "(1) GEN particle systems declared by owner and name with settings datablock "
 "named, or zero by declaration; GEN check reads particle_systems and settings "
 "from the built scene re-proving zero NONFINITE/UNKNOWN-TYPE/UNKNOWN-PHYSICS/"
 "UNKNOWN-RENDER/FAIL-RANGE/UNKNOWN-OWNER (dump records none); (2) settings "
 "declared with type, count, seed, frame_start, frame_end, lifetime, "
 "physics_type and render_type, or dropped by name, shared settings declared "
 "once and named by each system; (3) modifier channel is a presence proof, a "
 "particle-system modifier with no declared system or a declared system with "
 "no modifier refused by name.")
def f(dd):
    if not any(j['id'] == 'REV-U4-PARTICLE-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-PARTICLE-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 39 bad 0 NONFINITE UNKNOWN-TYPE UNKNOWN-PHYSICS UNKNOWN-RENDER FAIL-RANGE UNRECORDED UNKNOWN-OWNER PASS',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-PARTICLE-AUDIT -- nice -n 15 python3 work/u4-particle-audit/audit.py --known-bad',
               'log': 'work/u4-particle-audit/known-bad.log'},
              {'claim': 'source 1376 judged 1376 named_unjudged 0 difference 0; UNRECORDED 1376; systems_recorded 0; count_outside 0; BEVEL 253 WEIGHTED_NORMAL 253 particle_system_modifiers 0; extractor_particle_systems_reads 0; reference_u3_source source 1631 UNRECORDED 1631; particles_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every object record judged; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-PARTICLE-AUDIT -- nice -n 15 python3 work/u4-particle-audit/audit.py --u4',
               'log': 'work/u4-particle-audit/run.log'}],
              'hostile': [{'shape': 'recorded particle system with duplicate/blank name, nonfinite count, unknown settings/physics/render enum or inverted frame range passing as declared GEN state; unrecorded systems read as clean',
                           'result': 'plants NONFINITE/UNKNOWN-TYPE/UNKNOWN-PHYSICS/UNKNOWN-RENDER/FAIL-RANGE/UNKNOWN-OWNER by name; live absence verdicts UNRECORDED 1376, never PASS, census difference 0 count_outside 0, modifier channel particle_system_modifiers 0'}]},
             census_evidence={'censuses': [
              {'source': 'every object record in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras',
               'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-particle-audit/audit.py --u4', 'cwd': 'PROJ',
               'log': 'work/u4-particle-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-particle-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-particle-audit/known-bad.log', 'work/u4-particle-audit/run.log',
                       'work/u4-particle-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-PARTICLE-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-PARTICLE-AUDIT')
            if 'U4-PARTICLE-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-PARTICLE-AUDIT' in j['task'],
      'U4-PARTICLE-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-PARTICLE-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-PARTICLE-AUDIT'],
      'jobs', len(d['jobs']))
