import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-CURVE-INTEGRITY-AUDIT'][0]
rev = {'id': 'REV-U4-CURVE-INTEGRITY-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': src.get('unit'), 'request': src.get('request'), 'status': 'scheduled',
 'est_min': 6, 'created': now, 'depends_on': ['U4-CURVE-INTEGRITY-AUDIT'],
 'reviews': ['U4-CURVE-INTEGRITY-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-CURVE-INTEGRITY-AUDIT against its task/claim_proof and evidence "
  "work/u4-curve-integrity-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "curves.csv): known-bad zero-spline/NaN-bevel/unknown-kind plants through classify+judge, "
  "Unit 3 reference source 140 PASS 140 shared 0, census source 140 judged 140 "
  "named_unjudged 0 difference 0 PASS 140, shared 11 one_drawn 11, never_drawn 35, "
  "decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; "
  "record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source curves 140 PASS 140 shared 0 zero degenerate',
  'known_bad': 'planted zero-spline, empty body, NaN bevel, unknown kind, users mismatch refused by name',
  'live_shape': 'census source 140 judged 140 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-CURVE-INTEGRITY-AUDIT (Dec 26, evidence "
 "work/u4-curve-integrity-audit/README.md + curves.csv 140 rows, known-bad plants 37 bad 0, "
 "Unit 3 reference 140 PASS 140 shared 0): census source 140 judged 140 PASS 140 "
 "(CURVE 49 FONT 91), count_outside 0 keys_outside 0, refs_sum 151 drawn_refs 105, "
 "zero_point 0 degenerate 0 fail_users 0. Decide before spec fill: (1) GEN curves kit-built "
 "or declared block by block, check re-proves zero ZERO-POINT/DEGENERATE/NONFINITE/"
 "UNKNOWN-TYPE/FAIL-USERS and reads per-spline point counts and resolution from the built "
 "scene (dump records neither); (2) bevel declared per family at measured values (CURVE "
 "distinct 17, FONT distinct 10), bevel_factor pairs exact, (1.0, 1.0) family of 7 "
 "declared by name, never normalised; (3) shared FONT data 11, each a drawn ink plus "
 "never-drawn clear-plate twin (one_drawn 11): reproduce sharing declared or build separate "
 "data; (4) no bevel-object/taper/animated-data/linked curve undeclared (live 0 each); "
 "(5) never_drawn 35 carry only where declared, rest drop by name; FONT body/size/align/"
 "font declared, empty body refused.")
def f(dd):
    if not any(j['id'] == 'REV-U4-CURVE-INTEGRITY-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-CURVE-INTEGRITY-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 37 bad 0 ZERO-POINT DEGENERATE NONFINITE UNKNOWN-TYPE FAIL-USERS PASS; reference_u3_source source 140 judged 140 named_unjudged 0 difference 0 PASS 140 shared 0',
               'source': 'unit3-build/dump/dump-v9.json + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-curve-integrity-audit/audit.py --known-bad', 'log': 'work/u4-curve-integrity-audit/known-bad.log'},
              {'claim': 'source 140 judged 140 named_unjudged 0 difference 0; verdicts PASS 140; kinds CURVE 49 FONT 91 count_outside 0 keys_outside 0; counts_curves 140 rows 140 match 1 refs_sum 151 drawn_refs 105 never_refs 46; shared 11 one_drawn 11 drawn_any 105 never_drawn 35; zero_point 0 degenerate 0 nonfinite 0 unknown_type 0 fail_users 0; curves_csv_rows 140',
               'source': 'unit4-build/dump/dump-v3.json + drawn inventory', 'basis': 'every distinct CURVE/FONT data-block in the dump judged; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-curve-integrity-audit/audit.py --u4', 'log': 'work/u4-curve-integrity-audit/run.log'}],
              'hostile': [{'shape': 'zero-spline, empty-body, nonfinite bevel or unknown-kind curve passing as declared GEN state; shared font data carried undeclared',
                           'result': 'plants ZERO-POINT/DEGENERATE/NONFINITE/UNKNOWN-TYPE/FAIL-USERS by name; census difference 0, count_outside 0, shared 11 named one_drawn 11'}]},
             census_evidence={'censuses': [
              {'source': 'every distinct CURVE/FONT data-block in unit4-build/dump/dump-v3.json, referencing objects counted beside',
               'source_count': 140, 'judged_count': 140, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-curve-integrity-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-curve-integrity-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-curve-integrity-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-curve-integrity-audit/known-bad.log', 'work/u4-curve-integrity-audit/run.log', 'work/u4-curve-integrity-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-CURVE-INTEGRITY-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-CURVE-INTEGRITY-AUDIT')
            if 'U4-CURVE-INTEGRITY-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-CURVE-INTEGRITY-AUDIT' in j['task'], 'U4-CURVE-INTEGRITY-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-CURVE-INTEGRITY-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-CURVE-INTEGRITY-AUDIT'], 'jobs', len(d['jobs']))
