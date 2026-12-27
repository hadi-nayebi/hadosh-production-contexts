import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-LIGHTING-SHADOW-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-LIGHTING-SHADOW-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-LIGHTING-SHADOW-AUDIT'], reviews=['U4-LIGHTING-SHADOW-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-LIGHTING-SHADOW-AUDIT against its task/claim_proof and evidence work/u4-lighting-shadow-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, emissive.csv): known-bad second-light/animated-energy/colour/rotation/shadow-off plants through classify+judge, locked Unit 3 GEN sun PASS, census keys 1516 judged 44 named unjudged 1472, one sun on contract constant every frame, emissive drawn19 drawn0 24, shadow_vis true 924 false 452, common-name shadow diffs 77 vs Unit 3 source, world black nodeless, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump + locked Unit 3 GEN dump; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 GEN Window wash sun PASS, energy constant', 'known_bad': 'planted second light or animated sun passing as one-sun contract', 'live_shape': 'Unit 4 dump lights 1, emissive 43, shadow false 452'})
consumer = (" Consumer requirement from U4-LIGHTING-SHADOW-AUDIT (Dec 26, evidence work/u4-lighting-shadow-audit/README.md + emissive.csv 43 rows, known-bad second-light/animated-sun/shadow-off plants flagged and locked Unit 3 GEN sun PASS through same code path): census keys 1516 judged 44 (light 1, emissive 43) near-miss 98 other 1374 difference 0; lights 1 verdict PASS, Window wash SUN energy 2.8700..2.8700 colour constant shadow True rot 0.6879 0.0 -1.1325 matrix_spread 0.000000 no anim/constraints/hide, lib local; emissive drawn>0 19 drawn0 24 (lamp assembly, Glint, Ray never drawn), Home Lamp f1213..f1816 shadow off, radial passing-light animated; materials 224 emission-node 224 animated-emission 81, max_bounces 0 light_tree False so emission cannot light neighbours; inventory 1376 shadow_vis true 924 false 452 (annotation/ink/card/grid families), shadow_catcher only Window wash, holdout 0; common names vs Unit 3 source 999 shadow diffs 77 (75 annotation off in Unit 4 plus Fleet Houseboat/Speedboat cast nothing; Leader thread carrack/houseboat cast, against kit grammar); world Atelier black nodeless unanimated, exposure 0.000 gamma 1.000. Decide before spec fill: (1) GEN exactly the linked set's one sun, channels proved constant on contract, no second/fill/animated light; (2) emissive props look-only never LIGHT data, drawn0 lamp/Glint/Ray never carried, re-judge emissive lighting if max_bounces/light_tree changes; (3) shadow grammar declared per family, Fleet boat shapes cast or declared shadowless, leader threads shadow off; (4) world black nodeless, sun angle proved through linked set (not in dump).")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-LIGHTING-SHADOW-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS reference u3-gen keys 1582 lights 1 verdict PASS; plants FAIL-SECOND-LIGHT FAIL-NO-LIGHT FAIL-ANIMATED-ENERGY FAIL-ANIMATED-COLOR FAIL-ANIMATED-ROTATION FAIL-SHADOW-OFF FAIL-TYPE FAIL-HIDDEN FAIL-ANIMATED FAIL-ENERGY NONFINITE',
               'source': 'unit3-build/dump-gen locked reference + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-lighting-shadow-audit/audit.py --known-bad', 'log': 'work/u4-lighting-shadow-audit/known-bad.log'},
              {'claim': 'census keys 1516 judged 44 light 1 emissive 43 near-miss 98 other 1374 difference 0 named unjudged 1472; lights 1 verdict PASS energy 2.8700; emissive drawn>0 19 drawn0 24; inventory objects 1376 shadow_vis true 924 false 452; common names 999 shadow diffs 77; materials 224 emission-node 224 animated-emission 81',
               'source': 'unit4-build/dump v3 dump + dump-v3.json inventory vs locked Unit 3 GEN + Unit 3 source inventory', 'basis': 'every key classified; light channels/matrix every frame; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'python3 work/u4-lighting-shadow-audit/audit.py --u4', 'log': 'work/u4-lighting-shadow-audit/run.log'}],
              'hostile': [{'shape': 'second/fill light, animated sun, lowercase light variant, or emissive prop acting as a light source passing as one-sun contract',
                           'result': 'plants FAIL-SECOND-LIGHT/FAIL-ANIMATED-ENERGY by name; lowercase window wash near-miss named not judged; census universe is every dump key, difference 0; emission cannot light neighbours at max_bounces 0'}]},
             census_evidence={'censuses': [
              {'source': 'every key in unit4-build/dump v3 dump', 'source_count': 1516, 'judged_count': 44, 'named_unjudged_count': 1472,
               'unjudged_reasons': ['near-miss light-token props named in run.log', 'non-lighting beat/actor objects'],
               'command': 'python3 work/u4-lighting-shadow-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-lighting-shadow-audit/run.log'},
              {'source': 'every object in unit4-build/dump dump-v3.json inventory (shadow flags)', 'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-lighting-shadow-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-lighting-shadow-audit/run.log'},
              {'source': 'every material in unit4-build/dump dump-v3.json inventory (emission node)', 'source_count': 224, 'judged_count': 224, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-lighting-shadow-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-lighting-shadow-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-lighting-shadow-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-lighting-shadow-audit/known-bad.log', 'work/u4-lighting-shadow-audit/run.log', 'work/u4-lighting-shadow-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '2.8700', 'reason': 'sun contract constant, printed as energy range 2.8700..2.8700 in run.log'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-LIGHTING-SHADOW-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-LIGHTING-SHADOW-AUDIT')
            if 'U4-LIGHTING-SHADOW-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-LIGHTING-SHADOW-AUDIT' in j['task'], 'U4-LIGHTING-SHADOW-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-LIGHTING-SHADOW-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-LIGHTING-SHADOW-AUDIT'])
