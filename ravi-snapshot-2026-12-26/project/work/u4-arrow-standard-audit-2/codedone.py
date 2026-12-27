import os, sys
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime(
    '%Y-%m-%dT%H:%M:%S-05:00')
consumer = (" Consumer requirement from U4-ARROW-STANDARD-AUDIT-2 redo (Dec 26, supersedes "
 "round-one arrow segment; evidence work/u4-arrow-standard-audit-2/README.md + pairs.csv "
 "19 pairs PASS 15 FAIL-SMALL-HEAD 4 + census.csv 90 rows difference 0 + unpaired.csv, "
 "known-bad extra Arrowhead.099 / B045 Highlight.003 refused by name through "
 "classify+pairs+judge, completeness heads 19 shafts 20 paired 19 named_unpaired 1 "
 "problems 0): every pair ROUND/ROUND, no flat arrow in computer space; boat arrows PASS "
 "local head 0.154 base 0.124 shaft 0.018 ratio 8.56; census judged 39 named_unjudged 51. "
 "Decide before spec fill: (1) register size/speed heads ratio 6.40 below kit line 7.65 "
 "while history 8.27: rebuild trio at kit proportion 8.5x base 0.80x or declare; "
 "(2) B045 highlights: size/speed head 0.174 vs highlight rod 0.024 ratio 7.25 FAIL: "
 "enlarge head, thin highlight, or declare highlight not the shaft; AND history highlight "
 "B045 | Highlight.001 FAIL-NO-HEAD (rod 0.024 x 1.903, drawn f1405-f1438, parent "
 "B045 | history; size/speed siblings each carry an arrowhead, history none): give history "
 "a head like its siblings at the same proportion or declare the headless highlight, trio "
 "consistent either way; (3) focus world ratio cutter med 3.30 houseboat med 3.91 (shaft "
 "thickened, head shrunk): focus emphasis keeps head proportion in world or declare; "
 "(4) speed axis ratio 12.00 oversize: normalise or leave readable; (5) Direction head "
 "flat never drawn: do not carry into GEN.")

def f(dd):
    for j in dd['jobs']:
        if j['id'] == 'U4-ARROW-STANDARD-AUDIT-2':
            j.update(status='code-done', finished_at=now,
                census_evidence={'censuses': [
                    # inherited copied round-one entry, kept (gate:
                    # recorded entries never removed); superseded by
                    # the redo census below, judged 39 not 78.
                    {'source': 'every dump key matching broad arrow pattern in unit4-build/dump v3 (1516 keys)',
                     'source_count': 84, 'judged_count': 78,
                     'named_unjudged_count': 6,
                     'unjudged_reasons': [
                         'Direction head flat never drawn',
                         'Major axis grid bars, grid audit scope',
                         'Panel rails set furniture',
                         'Speed heading label, label audit scope'],
                     'command': 'python3 work/u4-arrow-standard-audit/audit.py',
                     'cwd': 'PROJ',
                     'log': 'work/u4-arrow-standard-audit/run.log'},
                    {'source': 'every dump key matching broad arrow/synonym pattern in unit4-build/dump v3 (1516 keys)',
                    'source_count': 90, 'judged_count': 39,
                    'named_unjudged_count': 51,
                    'unjudged_reasons': [
                        'rig empties (Vector/Length/Head parents), not arrows',
                        'Direction head flat never drawn',
                        'Major axis grid bars, grid audit scope',
                        'Panel rails set furniture',
                        'Speed heading label, label audit scope',
                        'Indicator rods, dashed-line audit scope',
                        'pencil props, not arrows'],
                    'command': 'python3 work/u4-arrow-standard-audit-2/audit.py',
                    'cwd': 'PROJ',
                    'log': 'work/u4-arrow-standard-audit-2/run.log'}]},
                code_done={'derived': [
                    {'claim': 'KNOWN-BAD PASS extra Arrowhead.099 and B045 Highlight.003 refused by name completeness problems 0 needle FAIL-NARROW-BASE',
                     'source': 'planted extra members through classify+pairs+judge',
                     'basis': 'same completeness code path as live census; known-bad-before.log shows round-one silent drop',
                     'cwd': 'PROJ',
                     'command': 'nice -n 15 python3 work/u4-arrow-standard-audit-2/audit.py --known-bad',
                     'log': 'work/u4-arrow-standard-audit-2/known-bad.log'},
                    {'claim': 'census keys 1516 broad 90 rows 90 difference 0 judged 39 named_unjudged 51 completeness problems 0 pairs 19 PASS 15 FAIL-SMALL-HEAD 4 unpaired FAIL-NO-HEAD f1405-f1438',
                     'source': 'unit4-build/dump v3 + geom-v3',
                     'basis': 'anchored classify incl synonyms, completeness assert, local dims, world basis norms, rerun diff-empty',
                     'cwd': 'PROJ',
                     'command': 'python3 work/u4-arrow-standard-audit-2/audit.py',
                     'log': 'work/u4-arrow-standard-audit-2/run.log'}],
                    'hostile': [
                        'Arrowhead.099 extra head and B045 | Highlight.003 extra shaft refused by name; duplicate pairing and swapped head/shaft refuse (known-bad.log)',
                        'Arrowhead#2, arrow_head, Vector | speedboats, Shaft | speed_boat, ARROWHEAD, Head | canoe#2 refused by name; NaN refused by name']},
                prose_count_evidence={'files': [{
                    'path': 'work/u4-arrow-standard-audit-2/README.md',
                    'cwd': 'PROJ',
                    'logs': ['work/u4-arrow-standard-audit-2/known-bad-before.log',
                             'work/u4-arrow-standard-audit-2/known-bad.log',
                             'work/u4-arrow-standard-audit-2/run.log',
                             'work/u4-arrow-standard-audit-2/rerun.log'],
                    'exempt': [
                        {'token': '0.077', 'reason': 'kit-documented old head length, planted known-bad'}]}]},
                reviews=['REV-U4-ARROW-STANDARD-AUDIT-2'])
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-ARROW-STANDARD-AUDIT-2' not in j['depends_on']:
                j['depends_on'].append('U4-ARROW-STANDARD-AUDIT-2')
            t = j['task']
            start = t.find(' Consumer requirement from U4-ARROW-STANDARD-AUDIT (')
            end = t.find(' Consumer requirement from', start + 10)
            assert start >= 0 and end > start, (start, end)
            j['task'] = t[:start] + consumer + t[end:]
    if not any(j['id'] == 'REV-U4-ARROW-STANDARD-AUDIT-2' for j in dd['jobs']):
        dd['jobs'].append({
            'id': 'REV-U4-ARROW-STANDARD-AUDIT-2', 'type': 'review',
            'kind': 'video', 'unit': ['U4'], 'request': 'H199',
            'est_min': 6, 'status': 'scheduled', 'created': now,
            'depends_on': ['U4-ARROW-STANDARD-AUDIT-2'],
            'reviews': ['U4-ARROW-STANDARD-AUDIT-2'],
            'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
                       '~/workspace/custom-skills/worker_research/SKILL.md',
                       '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
            'task': "Review U4-ARROW-STANDARD-AUDIT-2 redo against its task/claim_proof and evidence work/u4-arrow-standard-audit-2/ (README, audit.py, known-bad-before.log, known-bad.log, run.log, rerun.log, pairs.csv, census.csv, unpaired.csv): completeness assert every classified head/shaft paired or named-unpaired, extra Arrowhead.099 / B045 Highlight.003 refused by name through classify+pairs+judge, history highlight FAIL-NO-HEAD decision in U4-GEN-INPUTS (2), census judged 39 named 51 of 90, pairs 19 PASS 15 FAIL 4 unchanged. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
            'claim_proof': {
                'scope': 'single',
                'boundary': 'read-only audit evidence vs Unit 4 dump; out of scope: spec, Blender, pins, delivery',
                'reference': 'kit proportion head 0.154 base 0.124 shaft 0.018 ratio 8.56 PASS',
                'known_bad': 'extra classified head/shaft silently dropped, or headless history highlight unnamed',
                'live_shape': 'Unit 4 dump pairs 19, census 90 rows, unpaired 1'}})

jobsdb.update(f)
print('ok', now)
