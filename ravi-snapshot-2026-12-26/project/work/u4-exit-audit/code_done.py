import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-EXIT-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-EXIT-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-EXIT-AUDIT'], reviews=['U4-EXIT-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-EXIT-AUDIT against its task/claim_proof and evidence work/u4-exit-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, exits.csv): known-bad shrink/fade/pop/slide/NaN/mixed-nearby/beat-overrun plants through classify+judge, locked Unit 3 reference events 305 mixed clusters 2, census keys 1516 judged 500 named 1016, events 508 FADE 0 mixed clusters 4 beat-overruns 0, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump + locked Unit 3 GEN dump; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 exits events 305, mixed-nearby clusters 2', 'known_bad': 'planted same-type different-mode nearby / beat overrun passing unflagged', 'live_shape': 'Unit 4 exits 508, FADE 0, mixed clusters 4, beat-overruns 0'})
consumer = (" Consumer requirement from U4-EXIT-AUDIT (Dec 26, evidence work/u4-exit-audit/README.md + exits.csv 508 rows, known-bad shrink/fade/pop/slide/NaN/mixed-nearby/beat-overrun plants flagged and locked Unit 3 reference events 305 mixed clusters 2 through same code path): census keys 1516 judged-objects 500 never-drawn 160 drawn-to-end-no-exit 856; events 508 PARTIAL-SHRINK 3 POP-OUT 194 SHRINK 159 SHRINK-TRAVEL 149 SLIDE-OUT 3 FADE 0; mixed-nearby clusters 4; beat-overrun exits 0; duration median 13.0 max 89. Decide before spec fill: (1) no fade anywhere, object-colour alpha never drops - GEN exits shrink/pop/slide or declare shader fade unjudged from dump; (2) grid mixed f527-617 shrink 43 vs staggered pop 46 and f1801 pop 36 vs shrink 2 - one grid exit mode per scene or declare staggered dissolve; (3) label mixed f8-36 pop 10 vs shrink 28 - unify tray-label exit or declare; (4) arrow mixed f1325-1387 speed-axis pop 1 vs indicator shrink 2 - shrink axis with indicators or declare; (5) end-rush pop-outs labels/indicators/CRT - declare exit-by-camera or shrink before rush; (6) card/boat-shape/leader exits all shrink family - keep; (7) slow partial-shrink exit duration 89 ratio 0.898 - declare assembly pacing or retime.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-EXIT-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants SHRINK FADE POP-OUT SLIDE-OUT NONFINITE mixed cluster 1 beat-overrun 1; reference events 305 mixed clusters 2',
               'source': 'unit3-build/dump-gen gen dump + synthetic plants', 'basis': 'classify+judge same code path as live; type by anchored pattern, mode by behaviour',
               'cwd': 'PROJ', 'command': 'python3 work/u4-exit-audit/audit.py --known-bad', 'log': 'work/u4-exit-audit/known-bad.log'},
              {'claim': 'census keys 1516 judged-objects 500 never-drawn 160 drawn-to-end-no-exit 856 sum 1516; events 508 POP-OUT 194 SHRINK 159 SHRINK-TRAVEL 149 FADE 0; mixed-nearby clusters 4; beat-overrun exits 0',
               'source': 'unit4-build/dump v3 dump', 'basis': 'every exit measured; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'python3 work/u4-exit-audit/audit.py --u4', 'log': 'work/u4-exit-audit/run.log'}],
              'hostile': [{'shape': 'same-type different-mode nearby, beat-overrunning exit, full-size slide-out, or NaN basis passing unflagged; name-spelling typing',
                           'result': 'plants mixed cluster 1, beat-overrun 1, SLIDE-OUT, NONFINITE; unseen-spelling names typed by anchored pattern or named near-miss'}]},
             census_evidence={'censuses': [{'source': 'every key in unit4-build/dump v3 (keys 1516); exits judged by behaviour',
              'source_count': 1516, 'judged_count': 500, 'named_unjudged_count': 1016,
              'unjudged_reasons': ['never drawn 160', 'drawn to final frame with no exit 856'],
              'command': 'python3 work/u4-exit-audit/audit.py --u4', 'cwd': 'PROJ',
              'log': 'work/u4-exit-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-exit-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-exit-audit/known-bad.log', 'work/u4-exit-audit/run.log', 'work/u4-exit-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'}, {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'}, {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'}, {'token': '6', 'reason': 'decision number, not a count'},
                         {'token': '7', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-EXIT-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-EXIT-AUDIT')
            if 'U4-EXIT-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-EXIT-AUDIT' in j['task'], 'U4-EXIT-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-EXIT-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-EXIT-AUDIT'])
