import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-SCENE-SCALE-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-SCENE-SCALE-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-SCENE-SCALE-AUDIT'], reviews=['U4-SCENE-SCALE-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-SCENE-SCALE-AUDIT against its task/claim_proof and evidence work/u4-scene-scale-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, scale.csv): known-bad 2x-boat/aniso/NaN/unit-scale plants through classify+judge, locked Unit 3 reference, census keys 1516 judged 1168 named unjudged 348, workshop ratio exactly 1.0000, boat/card/arrow/grid family findings, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump + locked Unit 3 GEN chunk dumps; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 GEN settled sizes, common-name ratio median 1.0000', 'known_bad': 'planted 2x boat family or unit-scale mismatch passing as same scale', 'live_shape': 'Unit 4 dump keys 1516, judged 1168, FAIL-SCALE 30, FAIL-SCALE-ANISO 21'})
consumer = (" Consumer requirement from U4-SCENE-SCALE-AUDIT (Dec 26, evidence work/u4-scene-scale-audit/README.md + scale.csv 1516 rows, known-bad 2x-boat/aniso/NaN/unit-scale plants flagged through classify+judge): census keys 1516 judged 1168 named_unjudged 348 difference 0; families arrow 68 boat 4 card 40 grid 121 near-miss 43 other 563 workshop 677; verdicts PASS 800 FAIL-SCALE 30 FAIL-SCALE-ANISO 21 NAMED-NEW 317 NEVER-DRAWN 160 RIG 188; common_counterpart 948 ratio_median 1.0000; workshop judged 648 pass 648 ratio_min 1.0000 ratio_max 1.0000 exact; boat fail 2 (Fleet Speedboat ratio 1.3716, Houseboat 1.3388 vs locked fleet scale; Cutter/Houseboat.001 NAMED-NEW); card judged 27 pass 15 fail 10 (five Rim/Glaze pairs ratio 0.8211..0.9454, per-boat rig scale); arrow head_len_med 0.1540 head_base_med 0.1320 shaft_d_med 0.0179 head_len_over_shaft_d 8.5866 world proportion holds, shaft basis fails are data length/focus thickness; grid judged 104 new 73 extent span 6.1380 4.1020 1.3090, tray Focus ring ratio 2.0396 flat z 0.0184; other focus ring/pin ratio 1.5321..1.6870, readout punctuation 0.6207..0.6634, Photo 0.7694, Ink HOUSEBOAT/SPEEDBOAT 1.1695/1.1820; unit_scale_settings_found 0 NAMED-ABSENT, same scale proven by ratio_median 1.0000. Decide before spec fill: (1) GEN workshop linked set at locked scale, check re-proves ratio 1.0000; (2) focus boat scale declared per scene or matched to locked fleet scale, Cutter declared with them; (3) card scale from kit label builder per boat with label px proved, no silent rig scale; (4) arrow thickness world-constant, head proportion proved in world, shaft length data judged separately; (5) focus ring/pin emphasis scale declared or matched; (6) grid extent declared per grid, dissolve inside frame; (7) GEN sets/proves unit scale settings explicitly; (8) readout/photo/ink scale diffs decided by label/photo consumers.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-SCENE-SCALE-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants FAIL-SCALE FAIL-SCALE-ANISO NONFINITE NAMED-NEW RIG NEVER-DRAWN FAIL-UNIT-SCALE NAMED-ABSENT; reference u3-gen keys 1582 drawn-measured 1120 self-PASS 986',
               'source': 'unit3-build/dump-gen locked reference + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-scene-scale-audit/audit.py --known-bad', 'log': 'work/u4-scene-scale-audit/known-bad.log'},
              {'claim': 'census keys 1516 judged 1168 named_unjudged 348 difference 0; families arrow 68 boat 4 card 40 grid 121 near-miss 43 other 563 workshop 677; verdicts PASS 800 FAIL-SCALE 30 FAIL-SCALE-ANISO 21 NAMED-NEW 317; common_counterpart 948 ratio_median 1.0000; workshop pass 648 ratio 1.0000; boat fail 2 ratio 1.3716 1.3388; card fail 10; arrow head_len_med 0.1540 shaft_d_med 0.0179 ratio 8.5866; grid extent span 6.1380 4.1020 1.3090; unit_scale_settings_found 0',
               'source': 'unit4-build/dump v3 + geom-v3 vs locked Unit 3 GEN chunk dumps pool', 'basis': 'every key classified; settled basis grown drawn frames; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'python3 work/u4-scene-scale-audit/audit.py --u4', 'log': 'work/u4-scene-scale-audit/run.log'}],
              'hostile': [{'shape': '2x-scaled boat family, one-axis squash, lowercase/synonym family member, or unit-scale mismatch passing as same world scale',
                           'result': 'plants FAIL-SCALE/FAIL-SCALE-ANISO/FAIL-UNIT-SCALE by name; lowercase fleet and Hull near-miss named; census universe every dump key difference 0; NaN/string basis NONFINITE'}]},
             census_evidence={'censuses': [
              {'source': 'every key in unit4-build/dump v3 dump', 'source_count': 1516, 'judged_count': 1168, 'named_unjudged_count': 348,
               'unjudged_reasons': ['NEVER-DRAWN 160', 'RIG 188 EMPTY/CAMERA/LIGHT'],
               'command': 'python3 work/u4-scene-scale-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-scene-scale-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-scene-scale-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-scene-scale-audit/known-bad.log', 'work/u4-scene-scale-audit/run.log', 'work/u4-scene-scale-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'},
                         {'token': '6', 'reason': 'decision number, not a count'},
                         {'token': '7', 'reason': 'decision number, not a count'},
                         {'token': '8', 'reason': 'decision number, not a count'},
                         {'token': '0.98', 'reason': 'settled-window constant in audit.py, stated in README method'},
                         {'token': '3D', 'reason': 'standards term, not a count'},
                         {'token': '2x', 'reason': 'planted scale factor name, verdict printed in known-bad.log'},
                         {'token': 'Houseboat.001', 'reason': 'object name, row in scale.csv'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-SCENE-SCALE-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-SCENE-SCALE-AUDIT')
            if 'U4-SCENE-SCALE-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-SCENE-SCALE-AUDIT' in j['task'], 'U4-SCENE-SCALE-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-SCENE-SCALE-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-SCENE-SCALE-AUDIT'])
