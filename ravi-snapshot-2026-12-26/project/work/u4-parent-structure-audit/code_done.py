import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-PARENT-STRUCTURE-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-PARENT-STRUCTURE-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-PARENT-STRUCTURE-AUDIT'], reviews=['U4-PARENT-STRUCTURE-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-PARENT-STRUCTURE-AUDIT against its task/claim_proof and evidence work/u4-parent-structure-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, chains.csv): known-bad bead-inverse/camera-card/cycle/missing/bone/NaN plants through classify+judge, Unit 3 reference camera_parent 2 B033,Flash in source and GEN spec, census source 1376 judged 1376 named_unjudged 0, parentinv_identity 1376, camera subtree 15, DELTA-LOC 9 DELTA-SCALE 5, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 GEN spec camera_parent 2 B033,Flash, inverses identity', 'known_bad': 'planted 1e-5 parent-inverse norm or camera-parented card passing as world placement', 'live_shape': 'source 1376 judged 1376 PASS 1361 CAMERA-PARENT 3 CAMERA-ANCESTOR 12'})
consumer = (" Consumer requirement from U4-PARENT-STRUCTURE-AUDIT (Dec 26, evidence work/u4-parent-structure-audit/README.md + chains.csv 1376 rows, known-bad bead-inverse/camera-card/cycle/missing/bone/NaN plants flagged through classify+judge, Unit 3 reference source 1631 PASS 1615 CAMERA-PARENT 2 B033,Flash and GEN spec camera_parent 2): census source 1376 judged 1376 named_unjudged 0 difference 0; verdicts PASS 1361 CAMERA-PARENT 3 CAMERA-ANCESTOR 12; families camera-subtree 15 near-miss 1 other 1360; parent_type OBJECT 1376 has_parent 1341 roots 35 depth_max 6; parentinv_identity 1376 of 1376 sdna_geom_dump_agree 1376; flags DELTA-LOC 9 DELTA-SCALE 5, constraints 0. Decide before spec fill: (1) GEN parent check re-proves inverse identity, OBJECT parenting, zero cycle/missing, camera subtree exactly declared set; (2) camera subtree 15 (B040, B040 | Photograph, Flash roots; viewfinder/photo/shutter descendants plus Tag | 02, Ink | 02, 02 | enamel) declared deliberate camera-relative photo rig per Unit 3 B033/Flash precedent or rebuilt world, Tag | 02 family decided by name; (3) delta-loc arrowheads 9 and delta-scale axis tags 5 folded into loc/scale or declared per family; (4) roots 35 depth_max 6 declared shape, new root family declared; (5) placement parent-only, any GEN constraint declared per object.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-PARENT-STRUCTURE-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants FAIL-INV-NORM FAIL-INV-SHEAR CAMERA-PARENT CAMERA-ANCESTOR FAIL-CYCLE FAIL-MISSING-PARENT FAIL-PARENT-TYPE NONFINITE; reference_u3_source source 1631 judged 1631 PASS 1615 CAMERA-PARENT 2 camera_parent B033,Flash; reference_u3_gen_spec camera_parent 2',
               'source': 'unit3-build/dump dump-v9 + geom-v6 and unit3-build/spec/layout.json + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-parent-structure-audit/audit.py --known-bad', 'log': 'work/u4-parent-structure-audit/known-bad.log'},
              {'claim': 'u4 source 1376 judged 1376 named_unjudged 0 difference 0; PASS 1361 CAMERA-PARENT 3 CAMERA-ANCESTOR 12; camera-subtree 15 near-miss 1 other 1360; parentinv_identity 1376 of 1376; DELTA-LOC 9 DELTA-SCALE 5; roots 35 depth_max 6; chains_csv_rows 1376',
               'source': 'unit4-build/dump dump-v3 + geom-v3 + sdna-v3', 'basis': 'every dump object chain judged, none skipped; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-parent-structure-audit/audit.py --u4', 'log': 'work/u4-parent-structure-audit/run.log'}],
              'hostile': [{'shape': 'bead-shape 1e-5 inverse, camera-parented card, cycle, missing parent, bone parenting, NaN/string/bool inverse, or synonym Cam rig passing as world placement',
                           'result': 'plants FAIL-INV-NORM/CAMERA-PARENT/FAIL-CYCLE/FAIL-MISSING-PARENT/FAIL-PARENT-TYPE/NONFINITE by name; synonym near-miss named; census difference 0'}]},
             census_evidence={'censuses': [
              {'source': 'every object in unit4-build/dump/dump-v3.json, chain walked to root', 'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-parent-structure-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-parent-structure-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-parent-structure-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-parent-structure-audit/known-bad.log', 'work/u4-parent-structure-audit/run.log', 'work/u4-parent-structure-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'},
                         {'token': '02', 'reason': 'object name Tag | 02, printed in run.log'},
                         {'token': 'geom-v6', 'reason': 'dump filename, not a count'},
                         {'token': '.013/.015', 'reason': 'object name suffixes Arrowhead.013/.015, printed whole in run.log'},
]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-PARENT-STRUCTURE-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-PARENT-STRUCTURE-AUDIT')
            if 'U4-PARENT-STRUCTURE-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-PARENT-STRUCTURE-AUDIT' in j['task'], 'U4-PARENT-STRUCTURE-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-PARENT-STRUCTURE-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-PARENT-STRUCTURE-AUDIT'])
