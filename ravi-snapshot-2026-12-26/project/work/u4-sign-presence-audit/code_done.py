import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-SIGN-PRESENCE-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-SIGN-PRESENCE-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-SIGN-PRESENCE-AUDIT'], reviews=['U4-SIGN-PRESENCE-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-SIGN-PRESENCE-AUDIT against its task/claim_proof and evidence work/u4-sign-presence-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, members.csv): known-bad missing/faded/moved/shrunk/extra/lowercase plants through classify+judge, locked Unit 3 GEN sign PASS and drawn every chunk frame, census members 10 near-miss 5 plane-neighbour 1, verdict ABSENT 10 drawn 0/1962, decision landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump + locked Unit 3 GEN dumps; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 GEN sign members PASS, text drawn every frame', 'known_bad': 'missing/faded/moved/extra sign member passing as present', 'live_shape': 'Unit 4 dump sign members 10, drawn 0/1962'})
consumer = (" Consumer requirement from U4-SIGN-PRESENCE-AUDIT (Dec 26, evidence work/u4-sign-presence-audit/README.md + members.csv 10 rows, known-bad missing/faded/moved/shrunk/extra plants flagged and locked Unit 3 GEN sign PASS through same code path): census keys 1516 members 10 near-miss 5 named plane-neighbour 1 missing 0; verdicts ABSENT 10, every sign member drawn 0/1962 basis 0.0000 collapsed to parent origin 0.000 4.220 0.552, reference dev 0.462-2.270. Decide before spec fill: restore the LANGUAGE MODELS sign at locked Unit 3 GEN place/scale (members.csv ref_pos/ref_basis) drawn every frame, hide_render never scale-zero; GEN compare proves sign drawn every span frame before draft.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-SIGN-PRESENCE-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants ABSENT FADED MOVED FADED EXTRA EXTRA; reference members PASS; u3 sign text drawn 842 518 946 820 573 653 all frames',
               'source': 'unit3-build/dump-gen* gen dumps + synthetic plants', 'basis': 'classify+judge same code path as live; per-axis basis vs reference axes',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-sign-presence-audit/audit.py --known-bad', 'log': 'work/u4-sign-presence-audit/known-bad.log'},
              {'claim': 'census keys 1516 members 10 near-miss 5 plane-neighbours 1 missing 0 unnamed 0 frames 1962; verdicts ABSENT 10 drawn 0/1962 basis 0.0000..0.0000',
               'source': 'unit4-build/dump v3 dump vs unit3-build/dump-gen reference', 'basis': 'every frame pres/basis/place/alpha vs reference; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'python3 work/u4-sign-presence-audit/audit.py --u4', 'log': 'work/u4-sign-presence-audit/run.log'}],
              'hostile': [{'shape': 'extra/lowercase sign member, keyword-free assembly member, or one-axis shrink passing as present',
                           'result': 'extra and lowercase plants EXTRA by name; plane-neighbour census named bench caption; per-axis basis plant FADED'}]},
             census_evidence={'censuses': [{'source': 'every sign/language/model key plus sign-plane neighbours in unit4-build/dump v3 (keys 1516)',
              'source_count': 16, 'judged_count': 10, 'named_unjudged_count': 6,
              'unjudged_reasons': ['dictionary signatures page ink', 'CRT bezel glow rig', 'boat model rigs', 'bench caption on sign plane'],
              'command': 'python3 work/u4-sign-presence-audit/audit.py --u4', 'cwd': 'PROJ',
              'log': 'work/u4-sign-presence-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-sign-presence-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-sign-presence-audit/known-bad.log', 'work/u4-sign-presence-audit/run.log', 'work/u4-sign-presence-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'}, {'token': '22', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'}, {'token': '1', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-SIGN-PRESENCE-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-SIGN-PRESENCE-AUDIT')
            if 'U4-SIGN-PRESENCE-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-SIGN-PRESENCE-AUDIT' in j['task'], 'U4-SIGN-PRESENCE-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-SIGN-PRESENCE-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-SIGN-PRESENCE-AUDIT'])
