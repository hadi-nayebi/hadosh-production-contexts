import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-COLLECTION-VISIBILITY-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-COLLECTION-VISIBILITY-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-COLLECTION-VISIBILITY-AUDIT'], reviews=['U4-COLLECTION-VISIBILITY-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-COLLECTION-VISIBILITY-AUDIT against its task/claim_proof and evidence work/u4-collection-visibility-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, collections.csv, objects.csv): known-bad hidden-drawn/no-collection/multi/duplicate/unknown/NaN plants through classify+judge, Unit 3 reference collections 17 PASS 16 PASS-ROOT 1 objects 1631 root_only 4, census collections source 19 judged 19 and objects source 1376 judged 1376 named_unjudged 0, LAYER-SPLIT 2 EMPTY 2, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 source collections visible, root_only 4, no view-layer tree in that dump', 'known_bad': 'planted hidden-collection drawn object, no-collection object, multi double count or NaN hide flag passing', 'live_shape': 'collections 19 EMPTY 2 LAYER-SPLIT 2 PASS 14 PASS-ROOT 1; objects 1376 PASS 1376'})
consumer = (" Consumer requirement from U4-COLLECTION-VISIBILITY-AUDIT (Dec 26, evidence work/u4-collection-visibility-audit/README.md + collections.csv 19 rows + objects.csv 1376 rows, known-bad hidden-drawn/no-collection/multi/duplicate/unknown/NaN plants flagged through classify+judge, Unit 3 reference collections 17 PASS 16 PASS-ROOT 1 objects 1631 root_only 4): collections source 19 judged 19 named_unjudged 0 difference 0, verdicts EMPTY 2 LAYER-SPLIT 2 PASS 14 PASS-ROOT 1; objects source 1376 judged 1376 memberships 1376 unique_objects 1376 multi 0 no_collection 0 root_only 6, verdicts PASS 1376; collection_hide_render_true 0 vlc_hide_render_true 0 view_layers 2. Decide before spec fill: (1) GEN collections named list from kit with visibility declared, membership single, check re-proves memberships=unique, declared=counted, zero hidden/hidden-drawn; (2) Dissolve | linked surfaces 45 excluded ViewLayer drawn_any 0 and Printed surfaces 45 excluded Under the prints are a complementary layer-split pair: reproduce two view layers plus compositor mix or declare merge, Dissolve never dropped as never-drawn (drawn 0 is main-layer basis, renders in second layer); (3) empty 03.01 and 03.03 dropped or declared empty by name; (4) root_only 6 (photo rig plus B046 | FOURTH underline, Indicator | FOURTH) assigned to named collection or declared root per object; (5) low-drawn 06/07/08 not carried whole, members drawn-or-declared only; (6) collection hide_viewport not in dump, GEN declares it per collection.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-COLLECTION-VISIBILITY-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants HIDDEN-DRAWN HIDDEN LAYER-SPLIT EMPTY NONFINITE FAIL-COUNT NEAR-MISS NO-COLLECTION MULTI DUP-MEMBERSHIP UNKNOWN-COLLECTION; aggregate memberships 3 unique_objects 2; reference_u3_source collections 17 verdicts PASS 16 PASS-ROOT 1 objects 1631 root_only 4 hide_render_true 0',
               'source': 'unit3-build/dump/dump-v9.json + synthetic plants',
               'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-collection-visibility-audit/audit.py --known-bad',
               'log': 'work/u4-collection-visibility-audit/known-bad.log'},
              {'claim': 'collections source 19 judged 19 named_unjudged 0 difference 0; verdicts EMPTY 2 LAYER-SPLIT 2 PASS 14 PASS-ROOT 1; objects source 1376 judged 1376 named_unjudged 0 memberships 1376 unique_objects 1376 multi 0 no_collection 0 root_only 6; object verdicts PASS 1376; collections_csv_rows 19 objects_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + v3 geom pres/basis',
               'basis': 'every collection incl root and every object membership judged, none skipped; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-collection-visibility-audit/audit.py --u4',
               'log': 'work/u4-collection-visibility-audit/run.log'}],
              'hostile': [{'shape': 'hidden-collection drawn object, no-collection object, multi-collection double count, duplicate/unknown membership, or NaN/string/int hide flag passing as visible membership',
                           'result': 'plants HIDDEN-DRAWN/NO-COLLECTION/MULTI/DUP-MEMBERSHIP/UNKNOWN-COLLECTION/NONFINITE by name; aggregate counted once; census difference 0'}]},
             census_evidence={'censuses': [
              {'source': 'every collection in unit4-build/dump/dump-v3.json plus Scene Collection root',
               'source_count': 19, 'judged_count': 19, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-collection-visibility-audit/audit.py --u4',
               'cwd': 'PROJ', 'log': 'work/u4-collection-visibility-audit/run.log'},
              {'source': 'every object membership in unit4-build/dump/dump-v3.json',
               'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-collection-visibility-audit/audit.py --u4',
               'cwd': 'PROJ', 'log': 'work/u4-collection-visibility-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-collection-visibility-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-collection-visibility-audit/known-bad.log', 'work/u4-collection-visibility-audit/run.log', 'work/u4-collection-visibility-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'},
                         {'token': '6', 'reason': 'decision number, not a count'},
              ]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-COLLECTION-VISIBILITY-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-COLLECTION-VISIBILITY-AUDIT')
            if 'U4-COLLECTION-VISIBILITY-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-COLLECTION-VISIBILITY-AUDIT' in j['task'], 'U4-COLLECTION-VISIBILITY-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-COLLECTION-VISIBILITY-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-COLLECTION-VISIBILITY-AUDIT'])
