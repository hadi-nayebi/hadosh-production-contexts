import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-CAMERA-MOTION-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-CAMERA-MOTION-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-CAMERA-MOTION-AUDIT'], reviews=['U4-CAMERA-MOTION-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-CAMERA-MOTION-AUDIT against its task/claim_proof and evidence work/u4-camera-motion-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, segments.csv): known-bad jump/roll-wobble/reversal/NaN plants through classify+judge, locked Unit 3 static reference, census keys 1516 judged 1 named unjudged 1515, segments 4 all PASS, two moves + long hold, roll level, lens constant, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump + locked Unit 3 GEN chunk dumps; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 camera static every GEN chunk, PASS-HOLD', 'known_bad': 'planted one-frame camera jump or roll wobble passing as smooth', 'live_shape': 'Unit 4 dump keys 1516, camera segments 4, moves f2-96 and f1843-1962'})
consumer = (" Consumer requirement from U4-CAMERA-MOTION-AUDIT (Dec 26, evidence work/u4-camera-motion-audit/README.md + segments.csv 4 rows, known-bad jump/roll-wobble/reversal/NaN plants flagged through classify+judge, locked Unit 3 camera static PASS-HOLD every chunk): census keys 1516 judged 1 named_unjudged 1515 difference 0 (near-miss 8 Viewfinder corner named, other 1507); segments 4 judged 4; steps 1961 moving 213 still 1748 still_vel_max 0.000057 exact_zero 1745; opening swing f2-96 dist 4.9695 vel_max 0.0964 ang_step_max 1.090 pitch -63.82 to -8.00 settle_gap_f 47 before B037, runs under B036 only; hold f96-1843 steps 1747 pose 0.1000 -6.7989 2.2580 pitch -8.00 yaw -0.00, still through B037-B046; end rush f1843-1962 dist 9.1150 vel_max 0.1152 at f1916 end_vel 0.0565 still moving at unit end, yaw -0.00 to 12.00 pitch constant -8.00, rush_lead_f 4 before B048; accel_max 0.0032 jerk_max 0.00032 reversal_max 4.07, verdicts PASS-MOVE/PASS-HOLD only; roll -0.000..0.000 level whole unit, basis 1.0000, nonfinite 0; lens 35.0000 sensor 36.0000 shift 0.0000 clip 0.1000/1000.0000 constant, no silent zoom. Decide before spec fill: (1) GEN camera check re-proves segments with same bounds, zero FAIL-JUMP/FAIL-ANG-JUMP/FAIL-ROLL-WOBBLE/FAIL-REVERSAL/NONFINITE, any new move declares segment and beat; (2) opening swing + end rush the only moves, long-hold pose is home framing kept exact or re-declared; (3) rush start declared on B048 or deliberately in the pause (source 4 f early), Unit 5 join declares carried motion or eases to rest; (4) roll level and lens at contract with shift zero, any roll/zoom a declared per-scene choice.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-CAMERA-MOTION-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants PASS-MOVE PASS-HOLD FAIL-JUMP FAIL-ROLL-WOBBLE FAIL-REVERSAL NONFINITE; reference u3-gen chunks 6 segments 6 steps 4346 all PASS-HOLD vel_max 0.0000',
               'source': 'unit3-build/dump-gen* locked reference + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-camera-motion-audit/audit.py --known-bad', 'log': 'work/u4-camera-motion-audit/known-bad.log'},
              {'claim': 'census keys 1516 judged 1 named_unjudged 1515 difference 0; segments 4 judged 4; steps 1961 moving 213 still 1748; opening f2-96 dist 4.9695 vel_max 0.0964 settle_gap_f 47; hold f96-1843 steps 1747; rush f1843-1962 dist 9.1150 vel_max 0.1152 end_vel 0.0565 rush_lead_f 4; accel_max 0.0032 jerk_max 0.00032 reversal_max 4.07; roll 0.000 lens 35.0000 constant',
               'source': 'unit4-build/dump v3 camera matrices + camera channels + voice-placement beat table', 'basis': 'every key classified; maximal still/moving segments; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'python3 work/u4-camera-motion-audit/audit.py --u4', 'log': 'work/u4-camera-motion-audit/run.log'}],
              'hostile': [{'shape': 'one-frame camera jump, roll wobble, direction reversal, NaN matrix, extra/synonym camera member passing as smooth motion',
                           'result': 'plants FAIL-JUMP/FAIL-ROLL-WOBBLE/FAIL-REVERSAL/NONFINITE by name; extra CAMERA judged, dolly/camera/viewfinder near-miss named; census universe every dump key difference 0'}]},
             census_evidence={'censuses': [
              {'source': 'every key in unit4-build/dump v3 dump', 'source_count': 1516, 'judged_count': 1, 'named_unjudged_count': 1515,
               'unjudged_reasons': ['near-miss 8 Viewfinder corner named', 'other 1507 non-camera keys'],
               'command': 'python3 work/u4-camera-motion-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-camera-motion-audit/run.log'},
              {'source': 'every maximal still/moving camera segment in unit4-build/dump v3', 'source_count': 4, 'judged_count': 4, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-camera-motion-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-camera-motion-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-camera-motion-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-camera-motion-audit/known-bad.log', 'work/u4-camera-motion-audit/run.log', 'work/u4-camera-motion-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '5', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-CAMERA-MOTION-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-CAMERA-MOTION-AUDIT')
            if 'U4-CAMERA-MOTION-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-CAMERA-MOTION-AUDIT' in j['task'], 'U4-CAMERA-MOTION-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-CAMERA-MOTION-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-CAMERA-MOTION-AUDIT'])
