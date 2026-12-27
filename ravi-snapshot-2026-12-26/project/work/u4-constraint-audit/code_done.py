import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-CONSTRAINT-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-CONSTRAINT-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-CONSTRAINT-AUDIT'], reviews=['U4-CONSTRAINT-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-CONSTRAINT-AUDIT against its task/claim_proof and evidence work/u4-constraint-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, constraints.csv): known-bad missing-target/NaN-influence/muted-but-drawn/camera/unknown-type plants through classify+judge, Unit 3 reference source constraints 7 on 4 rig empties and GEN layout nonempty_constraints 0, census source 1376 judged 1376 named_unjudged 0, constraints 0 owners_with 0 PASS-NONE 1376, constraint_paths 0 of fcurve_paths 1122, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 GEN layout nonempty_constraints 0, declared kit rigs only', 'known_bad': 'planted missing-target, NaN-influence, muted-but-drawn or camera constraint passing as parent-only placement', 'live_shape': 'source 1376 judged 1376 constraints 0 PASS-NONE 1376'})
consumer = (" Consumer requirement from U4-CONSTRAINT-AUDIT (Dec 26, evidence work/u4-constraint-audit/README.md + constraints.csv 1376 rows, known-bad missing-target/NaN-influence/muted-but-drawn/camera/unknown-type plants flagged through classify+judge, Unit 3 reference source constraints 7 owners_with 4 PRESENT 6 ZERO-INFLUENCE 1 and GEN layout nonempty_constraints 0 with declared leaders STRETCH_TO / camera DAMPED_TRACK): census source 1376 judged 1376 named_unjudged 0 difference 0; constraints 0 owners_with 0 owner verdicts PASS-NONE 1376; classes camera 1 drawn 1250 never-drawn 125; armature_objects 0; fcurve_paths 1122 constraint_paths 0; synonym near-miss Bench stretcher named. Decide before spec fill: (1) GEN placement parent-only, GEN check re-proves constraints 0 outside declared kit rigs (leader STRETCH_TO if leaders built, camera DAMPED_TRACK, text-face) each declared per object with target and influence, any other PRESENT refuses; (2) no source constraint to carry, leaders/tethers kit-built or baked; (3) GEN zero MUTED/MUTED-DRAWN/ZERO-INFLUENCE dead placement; (4) camera constraint only declared DAMPED_TRACK rail; (5) GEN zero animated constraint fcurve paths unless declared per object.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-CONSTRAINT-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants FAIL-MISSING-TARGET NONFINITE MUTED-DRAWN MUTED CAMERA-CONSTRAINT FAIL-UNKNOWN-TYPE FAIL-INFLUENCE-RANGE ZERO-INFLUENCE PRESENT PASS-NONE; reference_u3_source source 1631 judged 1631 constraints 7 owners_with 4 PRESENT 6 ZERO-INFLUENCE 1; reference_u3_gen_layout nonempty_constraints 0',
               'source': 'unit3-build/dump dump-v9 and unit3-build/spec/layout.json + leaders.json + camera.json + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-constraint-audit/audit.py --known-bad', 'log': 'work/u4-constraint-audit/known-bad.log'},
              {'claim': 'u4 source 1376 judged 1376 named_unjudged 0 difference 0; constraints 0 owners_with 0; PASS-NONE 1376; camera 1 drawn 1250 never-drawn 125; armature_objects 0; fcurve_paths 1122 constraint_paths 0; constraints_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + work/u4-drawn-inventory-audit/inventory.csv drawn basis', 'basis': 'every dump object judged for constraints, none skipped; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-constraint-audit/audit.py --u4', 'log': 'work/u4-constraint-audit/run.log'}],
              'hostile': [{'shape': 'missing-target, NaN/bool influence, string mute, muted-but-drawn, camera constraint, unknown/lowercase type, or constraints-not-list passing as parent-only placement',
                           'result': 'plants FAIL-MISSING-TARGET/NONFINITE/MUTED-DRAWN/CAMERA-CONSTRAINT/FAIL-UNKNOWN-TYPE by name; synonym near-miss named; census difference 0'}]},
             census_evidence={'censuses': [
              {'source': 'every object in unit4-build/dump/dump-v3.json judged for constraints', 'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-constraint-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-constraint-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-constraint-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-constraint-audit/known-bad.log', 'work/u4-constraint-audit/run.log', 'work/u4-constraint-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'},
                        ]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-CONSTRAINT-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-CONSTRAINT-AUDIT')
            if 'U4-CONSTRAINT-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-CONSTRAINT-AUDIT' in j['task'], 'U4-CONSTRAINT-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-CONSTRAINT-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-CONSTRAINT-AUDIT'])
