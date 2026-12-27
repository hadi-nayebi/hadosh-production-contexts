import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-MODIFIER-STACK-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-MODIFIER-STACK-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-MODIFIER-STACK-AUDIT'], reviews=['U4-MODIFIER-STACK-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-MODIFIER-STACK-AUDIT against its task/claim_proof and evidence work/u4-modifier-stack-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, modifiers.csv): known-bad render-off/viewport-off/temp-disabled/virtual/NaN-factor/unknown-type/reversed-stack plants through classify+judge, Unit 3 reference modifier_objects 253 param_diff_objects 0 and GEN spec modifier_objects 232, census source 506 judged 506 named_unjudged 0, PASS 464 PASS-NEVER-DRAWN 42, modes 7 on 506, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump/SDNA and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 source modifiers identical object by object, GEN spec drawn subset 232', 'known_bad': 'planted render-off drawn modifier, NaN bevel factor or unknown type passing as declared stack', 'live_shape': 'source 506 judged 506 PASS 464 PASS-NEVER-DRAWN 42 modes 7'})
consumer = (" Consumer requirement from U4-MODIFIER-STACK-AUDIT (Dec 26, evidence work/u4-modifier-stack-audit/README.md + modifiers.csv 506 rows, known-bad render-off/viewport-off/temp-disabled/virtual/NaN-factor/unknown-type/reversed-stack plants flagged through classify+judge, Unit 3 reference modifier_objects 253 param_diff_objects 0 and GEN spec modifier_objects 232 modifiers 464): census source 506 judged 506 named_unjudged 0 difference 0; objects 1376 with_modifiers 253; verdicts PASS 464 PASS-NEVER-DRAWN 42; types BEVEL 253 WEIGHTED_NORMAL 253, every stack BEVEL+WEIGHTED_NORMAL; modes 7 on 506, show_render 506 show_viewport 506 render_off 0 viewport_off 0; agree 506 animated 0 node_group_refs 0 target_refs 0; bevel value 0.001000-0.100000 distinct 43 res 3 profile 0.5, weighted normal wn_mode 0 weight 50 thresh 0.01 defgrp_nonempty 0; never_drawn_objects 21 drawn_objects 232. Decide before spec fill: (1) GEN modifiers with linked workshop set, declared stack BEVEL Roundover then WEIGHTED_NORMAL Surface normals, new type/order declared by name; (2) GEN check re-proves show_render+show_viewport on, zero render-off/divergence/temp-disabled/virtual; (3) bevel width per object as measured, res/profile uniform, weighted-normal parameters uniform, re-proved against reference; (4) carry drawn 232 objects/464 modifiers, drop never-drawn 21/42 by name as Unit 3 GEN subset; (5) no animated/reference modifier carried undeclared.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-MODIFIER-STACK-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants FAIL-RENDER-OFF FAIL-VIEWPORT-DIVERGE DISABLED-NEVER-DRAWN FAIL-TEMP-DISABLED FAIL-VIRTUAL FAIL-FACTOR FAIL-UNKNOWN-TYPE UNDECLARED-TYPE FAIL-STACK-ORDER FAIL-DUPLICATE NONFINITE FAIL-SOURCE-DISAGREE; reference_u3_source modifier_objects 253 modifiers 506 same_object_set 1 param_diff_objects 0; reference_u3_gen_spec modifier_objects 232 modifiers 464 declared_stack 232',
               'source': 'unit4 + unit3 reference .blend SDNA via sdna_u3 Reader, unit3-build/spec/layout.json, synthetic plants',
               'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-modifier-stack-audit/audit.py --known-bad',
               'log': 'work/u4-modifier-stack-audit/known-bad.log'},
              {'claim': 'u4 objects 1376 with_modifiers 253 without 1123; census source 506 judged 506 named_unjudged 0 difference 0; PASS 464 PASS-NEVER-DRAWN 42; BEVEL 253 WEIGHTED_NORMAL 253; modes 7 506 show_render 506 show_viewport 506 render_off 0; agree 506 animated 0; bevel value_distinct 43 res 3; never_drawn_objects 21 drawn_objects 232; modifiers_csv_rows 506',
               'source': 'unit4-build/dump dump-v3 + sdna-v3 + geom-v3 + pres/mw, reference .blend SDNA mode/parameters',
               'basis': 'every modifier on every dump object judged, none skipped; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-modifier-stack-audit/audit.py --u4',
               'log': 'work/u4-modifier-stack-audit/run.log'}],
              'hostile': [{'shape': 'render-off drawn modifier, viewport divergence, NaN/string/bool bevel factor, unknown/lowercase/synonym type, reversed or duplicate stack, or dump/SDNA disagreement passing as declared stack',
                           'result': 'plants FAIL-RENDER-OFF/FAIL-VIEWPORT-DIVERGE/FAIL-FACTOR/FAIL-UNKNOWN-TYPE/FAIL-STACK-ORDER/FAIL-SOURCE-DISAGREE by name; census difference 0'}]},
             census_evidence={'censuses': [
              {'source': 'every modifier on every object in unit4-build/dump/dump-v3.json',
               'source_count': 506, 'judged_count': 506, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-modifier-stack-audit/audit.py --u4',
               'cwd': 'PROJ', 'log': 'work/u4-modifier-stack-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-modifier-stack-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-modifier-stack-audit/known-bad.log', 'work/u4-modifier-stack-audit/run.log', 'work/u4-modifier-stack-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'},
                         {'token': 'dump-v3', 'reason': 'dump filename, not a count'},
                         {'token': 'sdna-v3', 'reason': 'dump filename, not a count'},
                         {'token': 'geom-v3', 'reason': 'dump filename, not a count'},
                         {'token': 'unit3-build/sdna_u3', 'reason': 'script path, not a count'},
]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-MODIFIER-STACK-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-MODIFIER-STACK-AUDIT')
            if 'U4-MODIFIER-STACK-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-MODIFIER-STACK-AUDIT' in j['task'], 'U4-MODIFIER-STACK-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-MODIFIER-STACK-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-MODIFIER-STACK-AUDIT'])
