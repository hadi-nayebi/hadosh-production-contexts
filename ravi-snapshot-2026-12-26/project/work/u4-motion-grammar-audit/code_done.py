import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-MOTION-GRAMMAR-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-MOTION-GRAMMAR-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-MOTION-GRAMMAR-AUDIT'], reviews=['U4-MOTION-GRAMMAR-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-MOTION-GRAMMAR-AUDIT against its task/claim_proof and evidence work/u4-motion-grammar-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, entrances.csv): known-bad slide/pop/grow-straight-no-bounce/grow-arc-bounce/NaN plants through classify+judge, locked Unit 3 reference distribution and apex-ratio 0.844, census keys 1516 judged 438 named 1078, events 446 GROW-SLIDE 0 apex-ratio 0.224, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump + locked Unit 3 GEN dump; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 entrances GROW-ARC 43 apex-ratio 0.844', 'known_bad': 'planted slide/pop/no-bounce settle passing as grammar', 'live_shape': 'Unit 4 entrances 446, GROW-SLIDE 0, apex-ratio 0.224'})
consumer = (" Consumer requirement from U4-MOTION-GRAMMAR-AUDIT (Dec 26, evidence work/u4-motion-grammar-audit/README.md + entrances.csv 446 rows, known-bad slide/pop/grow-straight-no-bounce/grow-arc-bounce/NaN plants flagged and locked Unit 3 reference through same code path): census keys 1516 judged-objects 438 never-drawn 160 from-f1-no-entrance 918; events 446 GROW-ARC 142 GROW-IN-PLACE 202 PARTIAL-GROW 47 POP-IN-PLACE 40 POP-SLIDE 15 GROW-SLIDE 0; grow bounce-flagged 161 of 344, frames-to-full median 13.0 max 39. Decide before spec fill: (1) growth lags flight, apex-ratio median 0.224 vs locked Unit 3 0.844 - land full-size-at-apex or declare landing-full; (2) f9 coordinates ink 11 ratio 0.909 and f128 plumb/drop 43 ratio 0.803 partial-grow assemblies - grow from dot or declare assembly reveal; (3) f58 Z spindle/arrowhead and f696 shutter blades full-size travel - declare assembly/shutter motion or grow; (4) slow grows over tf 30 (18, focus rings tf 38-39) - declare assembly pacing or retime toward 16 frames; (5) GEN keeps source bounce where flagged, no blanket no-bounce settle.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-MOTION-GRAMMAR-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants POP-SLIDE POP-IN-PLACE GROW-SLIDE NO-BOUNCE GROW-ARC bounce NONFINITE; reference events 214 GROW-ARC 43 apex-ratio 0.844',
               'source': 'unit3-build/dump-gen gen dump + synthetic plants', 'basis': 'classify+judge same code path as live; behaviour-only classification',
               'cwd': 'PROJ', 'command': 'python3 work/u4-motion-grammar-audit/audit.py --known-bad', 'log': 'work/u4-motion-grammar-audit/known-bad.log'},
              {'claim': 'census keys 1516 judged-objects 438 never-drawn 160 from-f1-no-entrance 918 sum 1516; events 446 GROW-ARC 142 GROW-IN-PLACE 202 PARTIAL-GROW 47 POP-IN-PLACE 40 POP-SLIDE 15 GROW-SLIDE 0; apex-ratio median 0.224',
               'source': 'unit4-build/dump v3 dump', 'basis': 'every entrance measured; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'python3 work/u4-motion-grammar-audit/audit.py --u4', 'log': 'work/u4-motion-grammar-audit/run.log'}],
              'hostile': [{'shape': 'full-size slide, straight grow, no-bounce settle, or NaN basis passing as motion grammar; name-spelling classification',
                           'result': 'plants POP-SLIDE/GROW-SLIDE+NO-BOUNCE/NONFINITE by behaviour; unseen-spelling plant names classified by motion only'}]},
             census_evidence={'censuses': [{'source': 'every key in unit4-build/dump v3 (keys 1516); entrances judged by behaviour',
              'source_count': 1516, 'judged_count': 438, 'named_unjudged_count': 1078,
              'unjudged_reasons': ['never drawn 160', 'drawn from frame 1 with no entrance 918'],
              'command': 'python3 work/u4-motion-grammar-audit/audit.py --u4', 'cwd': 'PROJ',
              'log': 'work/u4-motion-grammar-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-motion-grammar-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-motion-grammar-audit/known-bad.log', 'work/u4-motion-grammar-audit/run.log', 'work/u4-motion-grammar-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'}, {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'unit number, not a count'}, {'token': '3%', 'reason': 'standards grow-from-dot constant'},
                         {'token': '16', 'reason': 'standards arc-duration constant'},
                         {'token': '5', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-MOTION-GRAMMAR-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-MOTION-GRAMMAR-AUDIT')
            if 'U4-MOTION-GRAMMAR-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-MOTION-GRAMMAR-AUDIT' in j['task'], 'U4-MOTION-GRAMMAR-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-MOTION-GRAMMAR-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-MOTION-GRAMMAR-AUDIT'])
