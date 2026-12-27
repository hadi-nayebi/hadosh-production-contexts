import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-DATABLOCK-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-DATABLOCK-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-DATABLOCK-AUDIT'], reviews=['U4-DATABLOCK-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-DATABLOCK-AUDIT against its task/claim_proof and evidence work/u4-datablock-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, datablocks.csv): known-bad zero-user/NaN-users/unknown-family/duplicate/linked plants through classify+judge, Unit 3 reference source 2090 PASS 2090 zero_user 0 linked 0, census source 1811 judged 1811 named_unjudged 0 PASS 1811, families reconciled with dump counts, packed 5, shared_names 6, users_ne_refs 44, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 source data-blocks all local PASS 2090 zero_user 0 linked 0', 'known_bad': 'planted zero-user, NaN-users, unknown-family, duplicate or linked data-block passing as declared GEN state', 'live_shape': 'source 1811 judged 1811 PASS 1811 zero_user 0 linked 0 packed 5'})
consumer = (" Consumer requirement from U4-DATABLOCK-AUDIT (Dec 26, evidence work/u4-datablock-audit/README.md + datablocks.csv 1811 rows, known-bad zero-user/NaN-users/unknown-family/duplicate/linked plants flagged through classify+judge, Unit 3 reference source 2090 judged 2090 PASS 2090 zero_user 0 linked 0 packed 5 shared_names 6): census source 1811 judged 1811 named_unjudged 0 difference 0; families ACTION 427 CAMERA 1 COLLECTION 18 CURVE 49 FONT 91 IMAGE 1 LIGHT 1 MATERIAL 224 MESH 988 TEXT 5 VECTORFONT 5 WORLD 1; verdicts PASS 1811; zero_user 0 linked 0 duplicate_conflicts 0; packed 5 (photo image plus DM Mono/Fraunces/Lora/Oswald vector fonts, Bfont builtin unpacked); shared_names 6 FONT+MATERIAL; users_ne_refs 44 all MATERIAL; users_none_recorded 24. Decide before spec fill: (1) GEN data-blocks created by kit with declared users, check re-proves zero ZERO-USER, zero LINKED outside declared library links, zero DUPLICATE-NAME; (2) shared FONT+MATERIAL names qualified by family in spec; (3) packed image/fonts carried as declared external files or linked library assets, never silently packed; (4) material users declared from GEN slot list, never copied source users; (5) TEXT/COLLECTION/WORLD users declared in GEN, dump records none.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-DATABLOCK-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 19 bad 0 ZERO-USER NONFINITE UNKNOWN-FAMILY DUPLICATE-NAME LINKED PASS; reference_u3_source source 2090 judged 2090 named_unjudged 0 difference 0 PASS 2090 zero_user 0 linked 0 packed 5 shared_names 6',
               'source': 'unit3-build/dump/dump-v9.json + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-datablock-audit/audit.py --known-bad', 'log': 'work/u4-datablock-audit/known-bad.log'},
              {'claim': 'u4 source 1811 judged 1811 named_unjudged 0 difference 0; PASS 1811; ACTION 427 MATERIAL 224 MESH 988 FONT 91 CURVE 49; zero_user 0 linked 0 duplicate_conflicts 0; packed 5; shared_names 6; users_ne_refs 44; users_max 311 users_one 1604 users_none_recorded 24; datablocks_csv_rows 1811',
               'source': 'unit4-build/dump/dump-v3.json + work/u4-drawn-inventory-audit/inventory.csv drawn basis', 'basis': 'every dump data-block record judged, reconciled with counts dict; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-datablock-audit/audit.py --u4', 'log': 'work/u4-datablock-audit/run.log'}],
              'hostile': [{'shape': 'zero-user drawn, NaN/bool/string users, unknown/lowercase/plural family, duplicate name, or linked lib passing as declared GEN data-block state',
                           'result': 'plants ZERO-USER/NONFINITE/UNKNOWN-FAMILY/DUPLICATE-NAME/LINKED by name; census difference 0, count_outside 0'}]},
             census_evidence={'censuses': [
              {'source': 'every data-block record in unit4-build/dump/dump-v3.json (object data distinct, materials, actions, images, vector fonts, texts, collections, world, libraries, node groups)',
               'source_count': 1811, 'judged_count': 1811, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-datablock-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-datablock-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-datablock-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-datablock-audit/known-bad.log', 'work/u4-datablock-audit/run.log', 'work/u4-datablock-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'},
                        ]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-DATABLOCK-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-DATABLOCK-AUDIT')
            if 'U4-DATABLOCK-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-DATABLOCK-AUDIT' in j['task'], 'U4-DATABLOCK-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-DATABLOCK-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-DATABLOCK-AUDIT'])
