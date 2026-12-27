import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-DRIVER-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-DRIVER-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-DRIVER-AUDIT'], reviews=['U4-DRIVER-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-DRIVER-AUDIT against its task/claim_proof and evidence work/u4-driver-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, slots.csv, actions.csv): known-bad muted-driver/NaN-influence/missing-target/unknown-type/NLA plants through classify+judge, extractor writes drivers/nla only when non-empty so absent key is measured zero, Unit 3 reference slots 4026 drivers 0 nla_tracks 0 actions 325 orphan 0, census slots source 3210 judged 3210 named_unjudged 0 and actions source 427 judged 427, drivers 0 nla_tracks 0 nla_strips 0, PASS-ASSIGNED 427 orphan 0 duplicate 0, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 source drivers 0 nla_tracks 0 orphan 0, same extractor', 'known_bad': 'planted muted driver, NaN influence, missing variable target, unknown driver type or orphan action passing as keyframed-only animation', 'live_shape': 'slots 3210 judged 3210 drivers 0 nla_tracks 0 actions 427 PASS-ASSIGNED 427'})
consumer = (" Consumer requirement from U4-DRIVER-AUDIT (Dec 26, evidence work/u4-driver-audit/README.md + slots.csv 3210 rows + actions.csv 427 rows, known-bad muted-driver/NaN-influence/missing-target/unknown-type/NLA-missing-action plants flagged through classify+judge, extractor anim() writes drivers/nla only when non-empty so absent key is measured zero, Unit 3 reference slots 4026 judged 4026 drivers 0 nla_tracks 0 actions 325 orphan 0): census slots source 3210 judged 3210 named_unjudged 0 difference 0; actions source 427 judged 427 named_unjudged 0 difference 0; drivers 0 nla_tracks 0 nla_strips 0; slot verdicts EMPTY-ACTION 1 PASS-ACTION 426 PASS-NONE 2783; PASS-ASSIGNED 427 orphan 0 duplicate 0; empty action Compositing NodetreeAction; synonym near-miss 3 named. Decide before spec fill: (1) GEN animation keyframed only, GEN check re-proves drivers 0 and nla_tracks 0 outside a per-path declaration naming path, expression, variables and targets, any other DRIVER-PRESENT or NLA-PRESENT refuses; (2) no source driver or NLA to carry, declared kit drivers built by the kit and declared, never copied; (3) GEN zero MUTED-DRIVER/MUTED-NLA dead motion and zero FAIL-MISSING-TARGET/FAIL-MISSING-ACTION; (4) GEN actions assigned exactly once, orphan 0 duplicate 0 FAIL-USERS 0 re-proved, empty compositor action declared or dropped; (5) GEN check reads driver mute and NLA mute/blend/influence from the built scene, since the dump extractor does not record them.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-DRIVER-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants PASS-NONE PASS-ACTION EMPTY-ACTION FAIL-UNLISTED-ACTION FAIL-FCURVE-COUNT DRIVER-PRESENT MUTED-DRIVER NONFINITE FAIL-MISSING-TARGET FAIL-UNKNOWN-TYPE NLA-PRESENT FAIL-MISSING-ACTION FAIL-SPAN MUTED-NLA PASS-ASSIGNED ORPHAN DUPLICATE FAIL-USERS; reference_u3_source slots 4026 judged 4026 named_unjudged 0 drivers 0 nla_tracks 0 actions 325 orphan 0 EMPTY-ACTION 1 PASS-ACTION 324 PASS-NONE 3701',
               'source': 'unit3-build/dump/dump-v9.json + synthetic plants; extractor unit1-inventory/inv_method/dump_build.py anim()',
               'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-driver-audit/audit.py --known-bad', 'log': 'work/u4-driver-audit/known-bad.log'},
              {'claim': 'slots source 3210 judged 3210 named_unjudged 0 difference 0; EMPTY-ACTION 1 PASS-ACTION 426 PASS-NONE 2783; drivers 0 nla_tracks 0 nla_strips 0; actions source 427 judged 427 named_unjudged 0 difference 0; PASS-ASSIGNED 427 orphan 0 duplicate 0; synonym_near_miss 3; slots_csv_rows 3210 actions_csv_rows 427',
               'source': 'unit4-build/dump/dump-v3.json',
               'basis': 'every anim-bearing slot and every listed action judged, none skipped; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-driver-audit/audit.py --u4', 'log': 'work/u4-driver-audit/run.log'}],
              'hostile': [{'shape': 'muted driver, NaN influence, bool index, missing variable target, unknown/lowercase driver type, NLA missing/unlisted action, reversed strip span, NaN strip influence, orphan or duplicate action passing as keyframed-only animation',
                           'result': 'plants MUTED-DRIVER/NONFINITE/FAIL-MISSING-TARGET/FAIL-UNKNOWN-TYPE/FAIL-MISSING-ACTION/FAIL-SPAN/ORPHAN/DUPLICATE by name; synonym near-miss named; census difference 0'}]},
             census_evidence={'censuses': [
              {'source': 'every anim-bearing slot in unit4-build/dump/dump-v3.json (scene, compositor, world, object, data, shape-keys, material, material-nodes)',
               'source_count': 3210, 'judged_count': 3210, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-driver-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-driver-audit/run.log'},
              {'source': 'every listed action in unit4-build/dump/dump-v3.json',
               'source_count': 427, 'judged_count': 427, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-driver-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-driver-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-driver-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-driver-audit/known-bad.log', 'work/u4-driver-audit/run.log', 'work/u4-driver-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'},
                         {'token': 'dump-v9', 'reason': 'file name, not a count'},
                        ]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-DRIVER-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-DRIVER-AUDIT')
            if 'U4-DRIVER-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-DRIVER-AUDIT' in j['task'], 'U4-DRIVER-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-DRIVER-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-DRIVER-AUDIT'])
print('jobs total', len(d['jobs']))
