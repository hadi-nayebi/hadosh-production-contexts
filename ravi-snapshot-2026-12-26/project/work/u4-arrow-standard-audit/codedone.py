import os, sys
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime(
    '%Y-%m-%dT%H:%M:%S-05:00')
consumer = (" Consumer requirement from U4-ARROW-STANDARD-AUDIT (Dec 26, evidence "
 "work/u4-arrow-standard-audit/README.md + pairs.csv 19 pairs PASS 15 FAIL-SMALL-HEAD 4, "
 "census.csv 84 rows difference 0, known-bad old small head 0.077/0.018 and flat head/shaft "
 "flagged through same code path): every pair ROUND/ROUND, no flat arrow in computer space; "
 "boat arrows PASS local head 0.154 base 0.124 shaft 0.018 ratio 8.56. Decide before spec fill: "
 "(1) register size/speed heads ratio 6.40 below kit line 7.65 while history 8.27: rebuild trio "
 "at kit proportion 8.5x base 0.80x or declare; (2) B045 size/speed head 0.174 vs highlight rod "
 "0.024 ratio 7.25: enlarge head, thin highlight, or declare highlight not the shaft; "
 "(3) focus world ratio cutter med 3.30 houseboat med 3.91 (shaft thickened, head shrunk): "
 "focus emphasis keeps head proportion in world or declare; (4) speed axis ratio 12.00 oversize: "
 "normalise or leave readable; (5) Direction head flat never drawn: do not carry into GEN.")

def f(dd):
    for j in dd['jobs']:
        if j['id'] == 'U4-ARROW-STANDARD-AUDIT':
            j.update(status='code-done', finished_at=now,
                census_evidence={'censuses': [{
                    'source': 'every dump key matching broad arrow pattern in unit4-build/dump v3 (1516 keys)',
                    'source_count': 84, 'judged_count': 78,
                    'named_unjudged_count': 6,
                    'unjudged_reasons': [
                        'Direction head flat never drawn',
                        'Major axis grid bars, grid audit scope',
                        'Panel rails set furniture',
                        'Speed heading label, label audit scope'],
                    'command': 'python3 work/u4-arrow-standard-audit/audit.py',
                    'cwd': 'PROJ',
                    'log': 'work/u4-arrow-standard-audit/run.log'}]},
                code_done={'derived': [
                    {'claim': 'KNOWN-BAD PASS planted old small head 0.077/0.018 FAIL-SMALL-HEAD flat FAIL-FLAT-IN-3D kit reference PASS',
                     'source': 'kit/arrows.py proportion',
                     'basis': 'same classify+judge code path as live pairs',
                     'cwd': 'PROJ',
                     'command': 'nice -n 15 python3 work/u4-arrow-standard-audit/audit.py --known-bad',
                     'log': 'work/u4-arrow-standard-audit/known-bad.log'},
                    {'claim': 'census keys 1516 broad 84 rows 84 difference 0 pairs 19 PASS 15 FAIL-SMALL-HEAD 4',
                     'source': 'unit4-build/dump v3 + geom-v3',
                     'basis': 'anchored classify, local dims, world basis norms grown frames, rerun diff-empty',
                     'cwd': 'PROJ',
                     'command': 'python3 work/u4-arrow-standard-audit/audit.py',
                     'log': 'work/u4-arrow-standard-audit/run.log'}],
                    'hostile': [
                        'Arrowhead#2, arrow_head, Vector | speedboats, Shaft | speed_boat, ARROWHEAD, Head | canoe#2 refused by name (known-bad.log)',
                        'NaN head/dims refused by name']},
                prose_count_evidence={'files': [{
                    'path': 'work/u4-arrow-standard-audit/README.md',
                    'cwd': 'PROJ',
                    'logs': ['work/u4-arrow-standard-audit/known-bad.log',
                             'work/u4-arrow-standard-audit/run.log',
                             'work/u4-arrow-standard-audit/rerun.log'],
                    'exempt': [
                        {'token': '8.5x', 'reason': 'standards constant kit proportion'},
                        {'token': '0.80x', 'reason': 'standards constant kit proportion'},
                        {'token': '0.077', 'reason': 'kit-documented old head length, planted known-bad'},
                        {'token': '2D', 'reason': 'scene class name'},
                        {'token': '3D', 'reason': 'scene class name'},
                        {'token': '4', 'reason': 'unit number, not a count'}]}]},
                reviews=['REV-U4-ARROW-STANDARD-AUDIT'])
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-ARROW-STANDARD-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-ARROW-STANDARD-AUDIT')
            if 'U4-ARROW-STANDARD-AUDIT' not in j['task']:
                j['task'] += consumer
    if not any(j['id'] == 'REV-U4-ARROW-STANDARD-AUDIT' for j in dd['jobs']):
        dd['jobs'].append({
            'id': 'REV-U4-ARROW-STANDARD-AUDIT', 'type': 'review',
            'kind': 'video', 'unit': ['U4'], 'request': 'H199',
            'est_min': 6, 'status': 'scheduled', 'created': now,
            'depends_on': ['U4-ARROW-STANDARD-AUDIT'],
            'reviews': ['U4-ARROW-STANDARD-AUDIT'],
            'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
                       '~/workspace/custom-skills/worker_research/SKILL.md',
                       '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
            'task': "Review U4-ARROW-STANDARD-AUDIT against its task/claim_proof and evidence work/u4-arrow-standard-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, pairs.csv, census.csv): known-bad old small head + flat head/shaft + NaN through classify+judge, kit reference PASS, census 84 difference 0, pairs 19 PASS 15 FAIL 4, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
            'claim_proof': {
                'scope': 'single',
                'boundary': 'read-only audit evidence vs Unit 4 dump; out of scope: spec, Blender, pins, delivery',
                'reference': 'kit proportion head 0.154 base 0.124 shaft 0.018 ratio 8.56 PASS',
                'known_bad': 'old small head 0.077/0.018 or flat head in computer space passing',
                'live_shape': 'Unit 4 dump pairs 19, census 84 rows'}})

jobsdb.update(f)
print('ok', now)
