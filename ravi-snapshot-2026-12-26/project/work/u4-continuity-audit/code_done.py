import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-CONTINUITY-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-CONTINUITY-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-CONTINUITY-AUDIT'], reviews=['U4-CONTINUITY-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-CONTINUITY-AUDIT against its task/claim_proof and evidence work/u4-continuity-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, join.csv): known-bad boat-jump/sign-vanish/card-scale/NaN plants through classify+judge, locked Unit 2->3 reference exact, census source 1008 judged 912 named_unjudged 96, camera/workshop exact, sign vanish 12, arrow reset jump 51, card scale jump 21, grid swap, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 3 GEN end dump and Unit 4 dump; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 2->3 join: common 863 all CONTINUOUS, camera delta 0.0000', 'known_bad': 'planted boat position jump or sign vanishing passing as continuous', 'live_shape': 'join source 1008, judged 912, jump_total 87, vanish 41, appear 55'})
consumer = (" Consumer requirement from U4-CONTINUITY-AUDIT (Dec 26, evidence work/u4-continuity-audit/README.md + join.csv 1008 rows, known-bad boat-jump/sign-vanish/card-scale/NaN plants flagged through classify+judge, locked Unit 2->3 reference common 863 CONTINUOUS 863 jump_total 0 camera delta 0.0000): join before_frame 4084 after_frame 1 census source 1008 judged 912 named_unjudged 96 difference 0 drawn_before 953 drawn_after 967 common 912 only_before 41 only_after 55; verdicts CONTINUOUS 825 JUMP-POSITION 39 JUMP-POSITION+SCALE 27 JUMP-SCALE 21 VANISH 41 APPEAR 55 jump_total 87 pos_max 0.6778 col_max 0.0000; camera_pos_delta 0.0000 camera_mat_delta 0.0000 workshop keys 665 continuous 665 light_continuous 1; sign keys 12 vanish 12; arrow keys 83 common 51 continuous 0 jump 51 vanish 18 appear 14; card keys 79 continuous 58 jump 21 ratio 0.8211..0.9454; grid keys 32 vanish 2 appear 30; rig jump 5 other jump 10. Decide before spec fill: (1) GEN starts from Unit 3 end camera/workshop/light exactly, join check re-proves deltas 0.0000; (2) sign restored at Unit 3 place drawn from frame 1, no pop; (3) arrow state at frame 1 matches Unit 3 end and animates to tray state, or reset declared to Hadi as unit-boundary cut, never silent inside exact shot; (4) card scale matches Unit 3 end then settles, or declared with decision 3; (5) tray divisions at frame 1 declared continuing tray grid or build in after join, speed members wait for story; (6) map/porcelain pins move with arrows, never jump alone; (7) GEN names stable across join, renamed arrowheads one family.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-CONTINUITY-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants JUMP-POSITION VANISH JUMP-SCALE JUMP-POSITION+SCALE APPEAR NONFINITE; reference census source 945 judged 863 named_unjudged 82 CONTINUOUS 863 jump_total 0 camera delta 0.0000',
               'source': 'unit2-build/dump gen end + unit3-build/dump-gen start locked reference + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-continuity-audit/audit.py --known-bad', 'log': 'work/u4-continuity-audit/known-bad.log'},
              {'claim': 'join census source 1008 judged 912 named_unjudged 96 difference 0; CONTINUOUS 825 jump_total 87 VANISH 41 APPEAR 55 pos_max 0.6778 col_max 0.0000; camera delta 0.0000 workshop continuous 665; sign vanish 12; arrow jump 51; card jump 21; grid vanish 2 appear 30',
               'source': 'unit3-build/dump-gen-c06 gen frame 4084 vs unit4-build/dump v3 frame 1', 'basis': 'union of drawn-at-join keys, common judged, only sides named; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'python3 work/u4-continuity-audit/audit.py --u4', 'log': 'work/u4-continuity-audit/run.log'}],
              'hostile': [{'shape': 'boat jumping position, sign vanishing, card shrinking, or renamed/lowercase family member passing as continuous at the join',
                           'result': 'plants JUMP-POSITION/VANISH/JUMP-SCALE by name; lowercase sign near-miss named; extra Arrowhead.099 judged; census union difference 0; NaN/string NONFINITE'}]},
             census_evidence={'censuses': [
              {'source': 'union of drawn-at-join keys, Unit 3 GEN end frame 4084 and Unit 4 frame 1, CAMERA judged separately by role', 'source_count': 1008, 'judged_count': 912, 'named_unjudged_count': 96,
               'unjudged_reasons': ['VANISH only-before 41 named in join.csv', 'APPEAR only-after 55 named in join.csv'],
               'command': 'python3 work/u4-continuity-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-continuity-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-continuity-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-continuity-audit/known-bad.log', 'work/u4-continuity-audit/run.log', 'work/u4-continuity-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '2', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision/frame number, printed in run.log'},
                         {'token': '5', 'reason': 'decision number, not a count'},
                         {'token': '6', 'reason': 'decision number, not a count'},
                         {'token': '7', 'reason': 'decision number, not a count'},
                         {'token': 'pres>0', 'reason': 'drawn definition in audit.py, stated in README method'},
                         {'token': 'max>1e-3', 'reason': 'drawn-basis threshold constant in audit.py, stated in README method'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-CONTINUITY-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-CONTINUITY-AUDIT')
            if 'U4-CONTINUITY-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-CONTINUITY-AUDIT' in j['task'], 'U4-CONTINUITY-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-CONTINUITY-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-CONTINUITY-AUDIT'])
