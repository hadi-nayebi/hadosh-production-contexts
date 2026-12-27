import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-SHAPEKEY-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-SHAPEKEY-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-SHAPEKEY-AUDIT'], reviews=['U4-SHAPEKEY-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-SHAPEKEY-AUDIT against its task/claim_proof and evidence work/u4-shapekey-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, shapekeys.csv): known-bad muted/NaN-value/out-of-range/unknown-owner plants through classify+judge, Unit 3 reference owners 7 blocks 38 same names, census source 38 judged 38 named_unjudged 0 difference 0 PASS 38, owners_source 1022 with 7, extractor_agree 7, animated 0 value_between 0, mute/range/relative recorded 0, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 source shape keys owners 7 blocks 38 same names', 'known_bad': 'planted muted, NaN value, out-of-range, unknown owner refused by name', 'live_shape': 'census source 38 judged 38 named_unjudged 0 difference 0'})
consumer = (" Consumer requirement from U4-SHAPEKEY-AUDIT (Dec 26, evidence "
 "work/u4-shapekey-audit/README.md + shapekeys.csv 38 rows, known-bad plants 29 bad 0, "
 "Unit 3 reference owners 7 blocks 38 same names): census source 38 judged 38 PASS 38, "
 "owners_source 1022 owners_with_shape_keys 7, extractor_agree 7 disagree 0, "
 "animated 0 value_zero 31 value_at_max 7 value_between 0, mute/range/relative/"
 "use_relative recorded 0. Decide before spec fill: (1) GEN shape keys declared by owner "
 "and name with value and slider range, check re-proves zero MUTED/FAIL-RANGE/NONFINITE/"
 "UNKNOWN-OWNER reading mute, slider range, relative key and use_relative from the built "
 "scene (dump records none); (2) seven owners/block names carry declared or end state "
 "baked and keys dropped by name, animated 0 means no key moves; (3) turning leaves drawn 0 "
 "carry only where declared, dictionary leaves drawn 1962 pressed together declare the "
 "pressed end state; (4) relative/absolute declared per owner, absolute needs eval time "
 "declared (no dump field records it).")
def f(dd):
    if not any(j['id'] == 'REV-U4-SHAPEKEY-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-SHAPEKEY-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 29 bad 0 MUTED NONFINITE FAIL-RANGE UNKNOWN-OWNER PASS; reference_u3_source owners_with_shape_keys 7 blocks 38 anim_recorded 0',
               'source': 'unit3-build/dump/dump-v9.json + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-shapekey-audit/audit.py --known-bad', 'log': 'work/u4-shapekey-audit/known-bad.log'},
              {'claim': 'source 38 judged 38 named_unjudged 0 difference 0; verdicts PASS 38; count_outside 0; owners_source 1022 owners_with_shape_keys 7 owners_without 1015; extractor_agree 7 extractor_disagree 0 owner_set_symmetric_difference 0; reference_blocks 7 animated 0 value_zero 31 value_at_max 7 value_between 0; mute_recorded 0 range_recorded 0 relative_recorded 0 use_relative_recorded 0; shapekeys_csv_rows 38',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + drawn inventory', 'basis': 'every shape-key block in the dump judged; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-shapekey-audit/audit.py --u4', 'log': 'work/u4-shapekey-audit/run.log'}],
              'hostile': [{'shape': 'muted, nonfinite-value, out-of-range or unknown-owner shape key passing as declared GEN state; unrecorded mute/range/relative read as clean',
                           'result': 'plants MUTED/NONFINITE/FAIL-RANGE/UNKNOWN-OWNER by name; census difference 0, count_outside 0, recorded 0 named for GEN read-back'}]},
             census_evidence={'censuses': [
              {'source': 'every shape-key block in unit4-build/dump/geom-v3.json, owner universe every mesh object record, reconciled with dump-v3 and sdna-v3',
               'source_count': 38, 'judged_count': 38, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-shapekey-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-shapekey-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-shapekey-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-shapekey-audit/known-bad.log', 'work/u4-shapekey-audit/run.log', 'work/u4-shapekey-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-SHAPEKEY-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-SHAPEKEY-AUDIT')
            if 'U4-SHAPEKEY-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-SHAPEKEY-AUDIT' in j['task'], 'U4-SHAPEKEY-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-SHAPEKEY-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-SHAPEKEY-AUDIT'], 'jobs', len(d['jobs']))
