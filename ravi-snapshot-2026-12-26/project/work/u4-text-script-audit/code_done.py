import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-TEXT-SCRIPT-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 text and script audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-TEXT-SCRIPT-AUDIT'], 'reviews': ['U4-TEXT-SCRIPT-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-TEXT-SCRIPT-AUDIT against its task/claim_proof and evidence "
  "work/u4-text-script-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "texts.csv): known-bad duplicate/blank/NaN-length/autorun/unknown-handler plants "
  "through classify+judge, census source 10 judged 10 named_unjudged 0 difference 0, "
  "PASS-LICENCE 4 PASS-NOTE 1 PASS-EMPTY 4 PASS-INTERNAL 1, scripts_recorded 0, "
  "use_module_recorded 0, Unit 3 reference source 10 same verdicts, decisions "
  "landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; "
  "record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, source 10 same verdicts',
  'known_bad': 'planted duplicate, blank, NaN-length, autorun and unknown-handler rows refused by name',
  'live_shape': 'census source 10 judged 10 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-TEXT-SCRIPT-AUDIT (Dec 26, evidence "
 "work/u4-text-script-audit/README.md + texts.csv 10 rows, known-bad plants "
 "42 bad 0, Unit 3 reference source 10 same verdicts): census source 10 "
 "judged 10 named_unjudged 0 difference 0, PASS-LICENCE 4 PASS-NOTE 1 "
 "PASS-EMPTY 4 PASS-INTERNAL 1, texts_recorded 5 scripts_recorded 0, "
 "handler_functions 1 load_post internal only, use_module_recorded 0 "
 "filepath_recorded 0 content_recorded 0, field_synonyms count_outside 0, "
 "extractor use_module reads 0. Decide before spec fill: (1) GEN texts "
 "declared by name with length and content source, or zero by declaration; "
 "the four OFL licence texts and the START HERE note declared by name or "
 "dropped by name, never carried silently; (2) no auto-run scripts: GEN "
 "use_module False on every text declared explicitly, GEN check reads texts "
 "from the built scene re-proving zero AUTORUN/SCRIPT-UNDECLARED/OTHER-TEXT/"
 "UNKNOWN-INDENTATION/NONFINITE, a .py text or use_module True refused by "
 "name; (3) GEN handlers declared by kind with function names or empty by "
 "declaration, only the internal load_post loader undeclared, any other "
 "handler function refused by name, handler kinds beyond the recorded 5 "
 "declared explicitly or proven empty in the built scene.")
def f(dd):
    if not any(j['id'] == 'REV-U4-TEXT-SCRIPT-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-TEXT-SCRIPT-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 42 bad 0 NONFINITE AUTORUN SCRIPT-UNDECLARED OTHER-TEXT UNKNOWN-KIND UNKNOWN-HANDLER UNKNOWN-INDENTATION HANDLER-PRESENT PASS-LICENCE PASS-NOTE PASS-EMPTY PASS-INTERNAL',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-TEXT-SCRIPT-AUDIT -- nice -n 15 python3 work/u4-text-script-audit/audit.py --known-bad',
               'log': 'work/u4-text-script-audit/known-bad.log'},
              {'claim': 'source 10 judged 10 named_unjudged 0 difference 0; PASS-LICENCE 4 PASS-NOTE 1 PASS-EMPTY 4 PASS-INTERNAL 1; texts_recorded 5 counts_texts 5 scripts_recorded 0; handler_kinds_recorded 5 handler_functions 1; use_module_recorded 0 filepath_recorded 0 content_recorded 0; count_outside 0; reference_u3 source 10 judged 10 difference 0; texts_csv_rows 10',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every text record and handler kind judged; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-TEXT-SCRIPT-AUDIT -- nice -n 15 python3 work/u4-text-script-audit/audit.py --u4',
               'log': 'work/u4-text-script-audit/run.log'}],
              'hostile': [{'shape': 'auto-run script text (use_module True) or extra handler function carried silently into GEN because dump records name+length only',
                           'result': 'plants AUTORUN/SCRIPT-UNDECLARED/HANDLER-PRESENT/UNKNOWN-HANDLER by name; live scripts_recorded 0, handler_functions 1 internal load_post only, census difference 0 count_outside 0'}]},
             census_evidence={'censuses': [
              {'source': 'every text record and handler kind in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras',
               'source_count': 10, 'judged_count': 10, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-text-script-audit/audit.py --u4', 'cwd': 'PROJ',
               'log': 'work/u4-text-script-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-text-script-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-text-script-audit/known-bad.log', 'work/u4-text-script-audit/run.log',
                       'work/u4-text-script-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-TEXT-SCRIPT-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-TEXT-SCRIPT-AUDIT')
            if 'U4-TEXT-SCRIPT-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-TEXT-SCRIPT-AUDIT' in j['task'],
      'U4-TEXT-SCRIPT-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-TEXT-SCRIPT-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-TEXT-SCRIPT-AUDIT'],
      'jobs', len(d['jobs']))
