import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-COMPOSITOR-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-COMPOSITOR-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-COMPOSITOR-AUDIT'], reviews=['U4-COMPOSITOR-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-COMPOSITOR-AUDIT against its task/claim_proof and evidence work/u4-compositor-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, nodes.csv): known-bad muted/unknown-type/missing-layer/NaN-Fac plants through classify+judge and graph judge, Unit 3 reference Crossfade Fac span [126, 146] and GEN spec compositor False one view layer, census source 4 judged 4 named_unjudged 0 difference 0 PASS 4, links 3 PASS, Mix fac 0.0 w_second 0.0 second_input_dead True with fcurves 0, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 source Crossfade Fac animated 0.0 to 1.0, GEN spec compositor False view_layers [ViewLayer]', 'known_bad': 'planted muted, unknown-type, missing-layer or NaN-Fac node passing as declared GEN compositor state', 'live_shape': 'source 4 judged 4 difference 0 PASS 4, links 3 PASS, Mix fac 0.0 second input dead'})
consumer = (" Consumer requirement from U4-COMPOSITOR-AUDIT (Dec 26, evidence work/u4-compositor-audit/README.md + nodes.csv 4 rows, known-bad muted/unknown-type/missing-layer/NaN-Fac plants flagged through classify+judge, Unit 3 reference Crossfade Fac span [126, 146] vmin 0.0 vmax 1.0 GEN spec compositor False view_layers [ViewLayer]): census source 4 judged 4 named_unjudged 0 difference 0 PASS 4; types RLayers 2 MixRGB 1 Composite 1; links 3 PASS, composite_outputs 1, orphans []; inputs total 5 linked 3 unlinked 2 (Mix Fac 0.0, Composite Alpha 1.0); Mix blend MIX use_alpha False fac 0.0 w_first 1.0 w_second 0.0 second_input_dead True, anim fcurves 0, so Under the prints layer contributes nothing on any frame and Dissolve surfaces never reach output, revising the collection layer-split reading. Decide before spec fill: (1) GEN compositor declared node by node or declared off with one view layer as locked Unit 3 GEN, source picture either way; tree as wired keeps a dead second layer declared dead, never a dissolve; (2) an intended Printed/Dissolve dissolve needs an animated Fac declared before spec fill, a picture change; (3) GEN check re-proves zero MUTED/UNKNOWN-TYPE/UNDECLARED-TYPE/FAIL-MISSING-LAYER/FAIL-UNCONNECTED, composite_outputs 1, orphans [], Mix weights from Fac default plus Fac fcurve; (4) layer inputs name declared view layers only, weight 0.0 layer dropped or declared with cost. Named limit: node settings beyond detail fields not in dump, groups 0 images 0.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-COMPOSITOR-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 26 bad 0 MUTED UNKNOWN-TYPE FAIL-MISSING-LAYER NONFINITE PASS; reference_u3 detail_nodes 0 fac_fcurves 1 span [126, 146] vmin 0.0 vmax 1.0; reference_u3_gen_spec compositor False layer 0',
               'source': 'unit3-build/dump/dump-v9.json + unit3-build/spec/render.json + synthetic plants', 'basis': 'classify+judge and graph judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-compositor-audit/audit.py --known-bad', 'log': 'work/u4-compositor-audit/known-bad.log'},
              {'claim': 'source 4 judged 4 named_unjudged 0 difference 0; verdicts PASS 4; muted 0 unknown_type 0 missing_layer 0 nonfinite 0 unconnected 0 synonym_count_outside 0; links source 3 judged 3 PASS 3; inputs total 5 linked 3 unlinked 2; outputs total 63 linked 3 unlinked 60; composite_outputs 1; fcurves 0 images 0 groups 0; nodes_csv_rows 4',
               'source': 'unit4-build/dump/dump-v3.json scene.compositor_nodes.detail', 'basis': 'every compositor node and link in the dump judged; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-compositor-audit/audit.py', 'log': 'work/u4-compositor-audit/run.log'}],
              'hostile': [{'shape': 'muted, unknown/lowercase/plural type, missing layer, NaN/bool Fac, unconnected image input, duplicate name, orphan node or bad link passing as declared GEN compositor state',
                           'result': 'plants MUTED/UNKNOWN-TYPE/UNDECLARED-TYPE/FAIL-MISSING-LAYER/NONFINITE/FAIL-UNCONNECTED/DUPLICATE-NAME/FAIL-ORPHAN/FAIL-LINK-* by name; census difference 0, synonym_count_outside 0'}]},
             census_evidence={'censuses': [
              {'source': 'every compositor node in unit4-build/dump/dump-v3.json scene.compositor_nodes.detail.nodes, links judged beside',
               'source_count': 4, 'judged_count': 4, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-compositor-audit/audit.py', 'cwd': 'PROJ', 'log': 'work/u4-compositor-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-compositor-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-compositor-audit/known-bad.log', 'work/u4-compositor-audit/run.log', 'work/u4-compositor-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-COMPOSITOR-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-COMPOSITOR-AUDIT')
            if 'U4-COMPOSITOR-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-COMPOSITOR-AUDIT' in j['task'], 'U4-COMPOSITOR-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-COMPOSITOR-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-COMPOSITOR-AUDIT'], 'jobs', len(d['jobs']))
