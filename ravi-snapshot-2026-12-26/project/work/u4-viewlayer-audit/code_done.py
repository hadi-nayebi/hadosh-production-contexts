import copy, json, os
import sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-VIEWLAYER-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-VIEWLAYER-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6; rev['unit'] = ['U4']; rev['kind'] = 'video'
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-VIEWLAYER-AUDIT'], reviews=['U4-VIEWLAYER-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-VIEWLAYER-AUDIT against its task/claim_proof and evidence work/u4-viewlayer-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, layers.csv): known-bad duplicate-name/bool-as-int/unknown-pass plants through classify+judge, Unit 3 reference layers 3 DISABLED 1 and GEN spec one view layer, census source 1419 judged 1419 named_unjudged 0 difference 0, pass_keys_recorded 0 of claimed 30, excluded split pair, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 source view layers 3 DISABLED 1 PASS 2, GEN spec compositor False view_layers [ViewLayer]', 'known_bad': 'planted duplicate layer name, bool-as-int use, or unknown pass-flag spelling passing as declared GEN layer state', 'live_shape': 'source 1419 judged 1419 difference 0, pass_keys_recorded 0, excluded_rows 2'})
consumer = (" Consumer requirement from U4-VIEWLAYER-AUDIT (Dec 26, evidence work/u4-viewlayer-audit/README.md + layers.csv 43 rows, known-bad plants 37 bad 0 through classify+judge, Unit 3 reference layers 3 DISABLED 1 PASS 2 GEN spec compositor False view_layers [ViewLayer]): census source 1419 judged 1419 named_unjudged 0 difference 0; layer 2 PASS 2 use_true 2, vlc 38 EXCLUDED 2 PASS 36, post 3 PASS 3, objflag 1376 PASS 1375 SHADOW-CATCHER 1 (Window wash); pass_keys_recorded 0 of claimed_passes 30, synonym count_outside 3 named non-pass keys; excluded pair Dissolve from ViewLayer and Printed from Under the prints, second layer compositor weight 0.0 rendered and discarded. Decide before spec fill: (1) GEN view layers declared explicitly, one layer declared as locked Unit 3 GEN or two-layer split declared with weight, dead layer dropped or declared with cost; (2) pass flags declared per layer, GEN check re-proves zero UNKNOWN-PASS/DUPLICATE-NAME/NONFINITE reading use_pass_* from built scene (dump records none); (3) layer-collection exclude/hide_render/holdout/indirect_only declared per collection per layer; (4) render_post switches declared as bools consistent with layer count; (5) object holdout/shadow_catcher/cycles_vis declared, diffuse/scatter not inherited. Named limit: pass flags, lc holdout/indirect_only/hide_viewport, freestyle/AOV/layer samples absent from dump, plants only.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-VIEWLAYER-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 37 bad 0 DUPLICATE-NAME NONFINITE FAIL-NAME DISABLED EXCLUDED UNKNOWN-COLLECTION HIDDEN UNKNOWN-FLAG FAIL-BOTH UNKNOWN-VIS UNKNOWN-PASS UNKNOWN-KIND PASS; reference_u3 layer 3 DISABLED 1 PASS 2 vlc_trees 0 render_post_recorded 0 pass_keys_recorded 0; reference_u3_gen_spec compositor False view_layers count 1',
               'source': 'unit3-build/dump/dump-v9.json + unit3-build/spec/render.json + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'python3 work/u4-viewlayer-audit/audit.py --known-bad', 'log': 'work/u4-viewlayer-audit/known-bad.log'},
              {'claim': 'source 1419 judged 1419 named_unjudged 0 difference 0; layer 2 PASS 2; vlc 38 EXCLUDED 2 PASS 36; post 3 PASS 3; objflag 1376 PASS 1375 SHADOW-CATCHER 1; view_layers 2 use_true 2 use_false 0 vlc_trees 2 render_post_recorded 1; synonym_keys 7 count_outside 3; pass_keys_recorded 0 claimed_passes 30; compositor_layer_refs 2 undeclared none; excluded_rows 2; layers_csv_rows 43; cycles_vis camera False 1 True 1375 shadow False 452 True 924',
               'source': 'unit4-build/dump/dump-v3.json scene.view_layers/view_layer_collections/render_post + objects holdout/shadow_catcher/cycles_vis', 'basis': 'every layer, layer-collection row, post switch and object flag row in the dump judged; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'python3 work/u4-viewlayer-audit/audit.py', 'log': 'work/u4-viewlayer-audit/run.log'}],
              'hostile': [{'shape': 'duplicate layer name, bool-as-int use/exclude/holdout, unknown pass-flag spelling, ghost collection path, holdout+shadow-catcher, unknown cycles_vis key passing as declared GEN layer state',
                           'result': 'plants DUPLICATE-NAME/NONFINITE/UNKNOWN-PASS/UNKNOWN-COLLECTION/FAIL-BOTH/UNKNOWN-VIS by name; census difference 0, count_outside 3 named'}]},
             census_evidence={'censuses': [
              {'source': 'every view layer, layer-collection row, render_post switch and object flag row in unit4-build/dump/dump-v3.json',
               'source_count': 1419, 'judged_count': 1419, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-viewlayer-audit/audit.py', 'cwd': 'PROJ', 'log': 'work/u4-viewlayer-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-viewlayer-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-viewlayer-audit/known-bad.log', 'work/u4-viewlayer-audit/run.log', 'work/u4-viewlayer-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number or decision number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'},
                         {'token': '0.0', 'reason': 'compositor Mix weight from U4-COMPOSITOR-AUDIT, not this census'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-VIEWLAYER-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-VIEWLAYER-AUDIT')
            if 'U4-VIEWLAYER-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-VIEWLAYER-AUDIT' in j['task'], 'U4-VIEWLAYER-AUDIT' in j['depends_on'])
print('review', [(x['status'], x.get('kind'), x.get('unit'), x.get('est_min')) for x in d['jobs'] if x['id'] == 'REV-U4-VIEWLAYER-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-VIEWLAYER-AUDIT'], 'jobs', len(d['jobs']))
