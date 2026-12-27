import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-WORKSHOP-LOOK-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-WORKSHOP-LOOK-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-WORKSHOP-LOOK-AUDIT'], reviews=['U4-WORKSHOP-LOOK-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-WORKSHOP-LOOK-AUDIT against its task/claim_proof and evidence work/u4-workshop-look-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, members.csv): known-bad moved/hidden/shrunk/extra member and moved-sun/shadow-off/energy/colour/NaN plants through classify+judge, locked Unit 3 set PASS 639, census keys 1516 judged 717 named unjudged 799, membership common 637 extra 27 missing 2, verdicts PASS 626 ABSENT 10 ANIMATED 1, sun PASS on contract, decision landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump + locked Unit 3 GEN dump + kit workshop set file; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 GEN workshop set members PASS 639, sun on contract', 'known_bad': 'moved light / missing set member / shadow change passing as same look', 'live_shape': 'Unit 4 dump set collections 664 vs set 639, common 637'})
consumer = (" Consumer requirement from U4-WORKSHOP-LOOK-AUDIT (Dec 26, evidence work/u4-workshop-look-audit/README.md + members.csv 637 rows, known-bad moved/hidden/shrunk/extra member and moved-sun/shadow-off plants flagged and locked Unit 3 set PASS 639 through same code path): census keys 1516 judged 717 near-miss 18 other 781 difference 0; membership set 639 u4-set-collections 664 common 637 extra 27 missing 2 (Set rest sign/tray rigs); verdicts PASS 626 ABSENT 10 (sign family, sign audit decision stands) ANIMATED 1 (camera); static pos_dev max 0.0000 basis_ratio 1.0000..1.0000; sun Window wash PASS energy 2.8700 color 1.0 0.9300 0.8200 shadow True rot 0.6879 0.0 -1.1325 constant every frame; cycles preset values match; set materials 70 used-by-common 55 not-in-set 0; source libraries none (local copy, divergent). Decide before spec fill: (1) GEN links kit/workshop_set.blend, never carries the Unit 4 local workshop copy; (2) extra 27 in set collections (lamp assembly, Amber spill, Google, B001 LLM, B006 pair, Echo fork family, Glint, Ray family) land in their beat layers or are declared, never set overrides; (3) CRT housing family drawn 1949 of 1962: declare the end exit or keep drawn; sun/shadow/materials/preset need no decision, already match.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-WORKSHOP-LOOK-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS reference verdicts PASS 639; plants MOVED ABSENT SCALED NONFINITE EXTRA; light plants FAIL-ROTATION FAIL-SHADOW-OFF FAIL-ENERGY FAIL-COLOR NONFINITE',
               'source': 'kit/workshop_set.blend census + unit3-build/dump-gen reference + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-workshop-look-audit/audit.py --known-bad', 'log': 'work/u4-workshop-look-audit/known-bad.log'},
              {'claim': 'census keys 1516 judged 717 near-miss 18 other 781 difference 0 named unjudged 799; membership set 639 common 637 extra 27 missing 2; verdicts PASS 626 ABSENT 10 ANIMATED 1; pos_dev max 0.0000; sun energy 2.8700 verdict PASS; materials not-in-set 0',
               'source': 'unit4-build/dump v3 dump + dump-v3.json inventory vs kit set file + locked Unit 3 GEN c01', 'basis': 'every key classified; per-member drawn/place/basis every frame; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'python3 work/u4-workshop-look-audit/audit.py --u4', 'log': 'work/u4-workshop-look-audit/run.log'}],
              'hostile': [{'shape': 'moved light, missing set member, shadow off, lowercase variant, or keyword-free look member passing as same environment',
                           'result': 'plants MOVED/ABSENT/FAIL-ROTATION/FAIL-SHADOW-OFF by name; lowercase window wash near-miss named not judged; census universe is every dump key, difference 0'}]},
             census_evidence={'censuses': [{'source': 'every key in unit4-build/dump v3 dump',
              'source_count': 1516, 'judged_count': 717, 'named_unjudged_count': 799,
              'unjudged_reasons': ['near-miss look-token props named in run.log', 'non-workshop beat/actor objects'],
              'command': 'python3 work/u4-workshop-look-audit/audit.py --u4', 'cwd': 'PROJ',
              'log': 'work/u4-workshop-look-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-workshop-look-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-workshop-look-audit/known-bad.log', 'work/u4-workshop-look-audit/run.log', 'work/u4-workshop-look-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-WORKSHOP-LOOK-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-WORKSHOP-LOOK-AUDIT')
            if 'U4-WORKSHOP-LOOK-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-WORKSHOP-LOOK-AUDIT' in j['task'], 'U4-WORKSHOP-LOOK-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-WORKSHOP-LOOK-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-WORKSHOP-LOOK-AUDIT'])
