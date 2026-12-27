import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-MESH-INTEGRITY-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-MESH-INTEGRITY-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-MESH-INTEGRITY-AUDIT'], reviews=['U4-MESH-INTEGRITY-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-MESH-INTEGRITY-AUDIT against its task/claim_proof and evidence work/u4-mesh-integrity-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, meshes.csv): known-bad zero-vertex/NaN-bbox/unknown-kind plants through classify+judge, Unit 3 reference source 1218 PASS 1218 shared 0, census source 988 judged 988 named_unjudged 0 difference 0 PASS 988, shared 34 one_drawn 34, flat 119, shape_keys 7, extractor_agree 1022, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 source meshes 1218 PASS 1218 shared 0 zero degenerate', 'known_bad': 'planted zero-vertex, degenerate, NaN bbox, unknown kind, users mismatch refused by name', 'live_shape': 'census source 988 judged 988 named_unjudged 0 difference 0'})
consumer = (" Consumer requirement from U4-MESH-INTEGRITY-AUDIT (Dec 26, evidence "
 "work/u4-mesh-integrity-audit/README.md + meshes.csv 988 rows, known-bad plants 26 bad 0, "
 "Unit 3 reference 1218 PASS 1218 shared 0): census source 988 judged 988 PASS 988, "
 "zero_vertex 0 degenerate 0 fail_users 0, extractor_agree 1022 disagree 0, "
 "verts_total 60438 faces_total 39524. Decide before spec fill: (1) GEN meshes kit-built or "
 "declared, check re-proves zero ZERO-VERTEX/DEGENERATE/NONFINITE/FAIL-USERS reading built-mesh "
 "vertices (dump has no per-vertex positions or edge count); (2) shared mesh data 34, every one "
 "a drawn object plus never-drawn clear-plate twin (one_drawn 34): reproduce sharing declared or "
 "build separate data; (3) flat_one_zero_axis 119 cards stay flat declared, further collapse "
 "degenerate; (4) shape_keys 7 declared by name, evaluated_differs_base 8 only from declared "
 "modifiers/shape keys; (5) never_drawn 30 carry only where declared, rest drop by name.")
def f(dd):
    if not any(j['id'] == 'REV-U4-MESH-INTEGRITY-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-MESH-INTEGRITY-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 26 bad 0 ZERO-VERTEX DEGENERATE NONFINITE UNKNOWN-TYPE FAIL-USERS PASS; reference_u3_source source 1218 judged 1218 named_unjudged 0 difference 0 PASS 1218 shared 0',
               'source': 'unit3-build/dump/dump-v9.json + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-mesh-integrity-audit/audit.py --known-bad', 'log': 'work/u4-mesh-integrity-audit/known-bad.log'},
              {'claim': 'source 988 judged 988 named_unjudged 0 difference 0; verdicts PASS 988; count_outside 0; counts_meshes 988 rows 988 match 1 mesh_objects 1022 refs_sum 1022; verts_total 60438 faces_total 39524; zero_vertex 0 degenerate 0 fail_users 0; shared 34 one_drawn 34; flat_one_zero_axis 119 shape_keys 7; drawn_any 958 never_drawn 30; extractor_agree 1022 extractor_disagree 0; evaluated_differs_base 8; meshes_csv_rows 988',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + drawn inventory', 'basis': 'every distinct mesh data-block in the dump judged; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-mesh-integrity-audit/audit.py --u4', 'log': 'work/u4-mesh-integrity-audit/run.log'}],
              'hostile': [{'shape': 'zero-vertex, degenerate, nonfinite bbox, unknown kind or users mismatch passing as declared GEN mesh state; shared data carried undeclared',
                           'result': 'plants ZERO-VERTEX/DEGENERATE/NONFINITE/UNKNOWN-TYPE/FAIL-USERS by name; census difference 0, count_outside 0, shared 34 named one_drawn 34'}]},
             census_evidence={'censuses': [
              {'source': 'every distinct MESH data-block in unit4-build/dump/dump-v3.json, referencing objects counted beside',
               'source_count': 988, 'judged_count': 988, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-mesh-integrity-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-mesh-integrity-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-mesh-integrity-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-mesh-integrity-audit/known-bad.log', 'work/u4-mesh-integrity-audit/run.log', 'work/u4-mesh-integrity-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-MESH-INTEGRITY-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-MESH-INTEGRITY-AUDIT')
            if 'U4-MESH-INTEGRITY-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-MESH-INTEGRITY-AUDIT' in j['task'], 'U4-MESH-INTEGRITY-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-MESH-INTEGRITY-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-MESH-INTEGRITY-AUDIT'], 'jobs', len(d['jobs']))
