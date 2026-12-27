"""U4-C2-ROWS-REDO code-done + REV-U4-C2-ROWS-REDO registration + U4-GEN-C2 task note (rule 13), one jobsdb.update batch.
cwd OPS: python3 ~/workspace/projects/section-zero-blender/work/u4-c2-rows-redo/register_codedone.py"""
import os, subprocess, sys
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, OPS); os.chdir(OPS)
import jobsdb
now = subprocess.check_output(['date', '-Iseconds'], env={'TZ': 'America/New_York'}).decode().strip()
R = 'work/u4-c2-rows-redo/'
code_done = {
 'derived': [
  {'claim': 'SPLICE CHANNELS 48 FRAMES 1962 FAILURES 0', 'source': 'unit4-build/spec-c2-fill.json splice_keys entries vs work/u4-spec-merge/spec-before/look.json + unit4-build/dump v3 look| channels',
   'basis': 'every NE-4 splice channel, every frame 1..1962, parts A-F', 'cwd': 'PROJ',
   'command': 'python3 work/u4-c2-rows-redo/check_splice_frames.py', 'log': R + 'check_splice.log'},
  {'claim': 'SPLICE ENTRIES 48 EVENTS CARRIED 6 HOLDS ADDED 24', 'source': 'work/u4-c2-rows-redo/backup/spec-c2-fill.json NE-4 entries + spec-before look.json dense key runs in f681-1298',
   'basis': '48 NE-4 splice entries', 'cwd': 'PROJ', 'command': 'python3 work/u4-c2-rows-redo/redo_fill.py', 'log': R + 'redo_fill.log'},
  {'claim': 'entries differing rebuild vs redone fill: 0; non-splice entries differing rebuild vs pre-redo fill: 0', 'source': 'build_c2.py output (U4_C2_FILL_OUT) vs stored fill and backup',
   'basis': 'all 97 entries', 'cwd': 'PROJ',
   'command': 'python3 work/u4-c2-rows-redo/rebuild_diff.py', 'log': R + 'rebuild_diff.log'},
  {'claim': 'PROBES ALL OK', 'source': 'probe_splice.py plants (pre-redo fill, reviewer P3-c3-hold.json, f1290 stray key, dropped hold, scaled peak, removed pulse, narrow window, moved ramp key) + hostile shapes',
   'basis': 'each plant caught only when a failure names its channel and part', 'cwd': 'PROJ',
   'command': 'python3 work/u4-c2-rows-redo/probe_splice.py', 'log': R + 'probe_splice.log'},
  {'claim': 'ROWS 19 BAD 0', 'source': 'check_c2.py rows incl. new NE-4-FRAMES row', 'basis': '18 rows + NE-4-FRAMES', 'cwd': 'PROJ',
   'command': 'python3 work/u4-c2-rows/check_c2.py', 'log': 'work/u4-c2-rows/check.log'},
  {'claim': 'ROWS 19 BAD 1', 'source': 'check_c2.py on the pre-redo fill and on work/rev-u4-c2-rows/P3-c3-hold.json', 'basis': 'known-bad fills, NE-4-FRAMES row', 'cwd': 'PROJ',
   'command': 'python3 work/u4-c2-rows-redo/check_c2_knownbad.py', 'log': R + 'check_c2_knownbad.log'},
  {'claim': 'PROBES ALL OK', 'source': 'probe_c2.py row-drop fills + hostile shapes against the changed check_c2.py', 'basis': 'original U4-C2-ROWS probe set', 'cwd': 'PROJ',
   'command': 'python3 work/u4-c2-rows/probe_c2.py', 'log': 'work/u4-c2-rows/probes.log'},
  {'claim': 'splice entries 48 with carried event 6 with boundary hold 24', 'source': 'stored fill carried notes + spec-before pulse keys', 'basis': 'NE-4 splice entries', 'cwd': 'PROJ',
   'command': 'python3 work/u4-c2-rows-redo/facts_redo.py', 'log': R + 'facts.log'},
 ],
 'hostile': [
  {'shape': 'empty entries', 'result': 'refused by name: REFUSED fill entries missing/empty', 'log': R + 'probe_splice.log'},
  {'shape': 'no splice entries', 'result': 'refused by name: REFUSED fill has no splice_keys entries to judge', 'log': R + 'probe_splice.log'},
  {'shape': 'null splice window', 'result': 'refused by name: REFUSED splice entry NE-4 malformed (select/window/value)', 'log': R + 'probe_splice.log'},
  {'shape': 'select names a param absent from look.json', 'result': 'refused by name: REFUSED splice_keys: 0 look params for Map | cutter | edgeX', 'log': R + 'probe_splice.log'},
  {'shape': 'derived.NE-4.plan missing', 'result': 'refused by name: REFUSED fill derived.NE-4.plan missing', 'log': R + 'probe_splice.log'},
 ],
 'limits': 'work/u4-c2-rows-redo/README.md Named limits 1-5 (C1 dependency on rows-A f680 key; cutter window f681-1299; C3 cutter colour open, owner U4-GEN-C2; houseboat pulse from context colour; dryrun not re-run)',
}
prose = {'files': [{'path': R + 'README.md', 'cwd': 'PROJ',
  'logs': [R + 'redo_fill.log', R + 'rebuild_diff.log', R + 'check_splice.log', R + 'probe_splice.log', R + 'check_c2_knownbad.log',
           'work/u4-c2-rows/check.log', 'work/u4-c2-rows/probes.log', R + 'facts.log'],
  'exempt': []}]}
census = {'censuses': [{'source': 'every splice_keys entry in unit4-build/spec-c2-fill.json', 'source_count': 48, 'judged_count': 48,
  'named_unjudged_count': 0, 'unjudged_reasons': [], 'command': 'python3 work/u4-c2-rows-redo/facts_redo.py', 'cwd': 'PROJ', 'log': R + 'facts.log'}]}
EXEMPT = [x for x in sys.argv[1:]]
for t in EXEMPT:
    tok, why = t.split('=', 1); prose['files'][0]['exempt'].append({'token': tok, 'reason': why})

def fn(d):
    J = {j['id']: j for j in d['jobs']}
    j = J['U4-C2-ROWS-REDO']
    assert not any(x['id'] == 'REV-U4-C2-ROWS-REDO' for x in d['jobs'])
    j.update({'status': 'code-done', 'code_done_at': now, 'code_done': code_done, 'prose_count_evidence': prose, 'census_evidence': census,
              'outputs': ['unit4-build/spec-c2-fill.json', R + 'README.md', R + 'ne4_carry.py', R + 'check_splice_frames.py', R + 'probe_splice.py',
                          'work/u4-c2-rows/build_c2.py', 'work/u4-c2-rows/check_c2.py']})
    g = J['U4-GEN-C2']
    g['task'] = g.get('task', '') + (' | Added by U4-C2-ROWS-REDO %s (rule 13, owner of an open question): the redone NE-4 fill steps the cutter from '
        'context (plan, f1204-f1298) back to v3 focus at f1299 (C2/C3 join) because v3 keeps the cutter in focus through C3. C3 is about the '
        'houseboat, so dimming the cutter in C3 may be right: judge the join on the built chunk, and hand this row to U4-GEN-C3 when it is registered '
        '(and to Hadi with the watchable join). Also the glow C6 Bounce pulse f1059-1073 ("it comes close") is carried on both boat lines, the '
        'houseboat one starting from the context colour.' % now)
    d['jobs'].append({'id': 'REV-U4-C2-ROWS-REDO', 'type': 'review', 'unit': 'U4', 'kind': 'video', 'est_min': 6, 'status': 'scheduled',
      'created': now, 'reviews': ['U4-C2-ROWS-REDO'], 'depends_on': ['U4-C2-ROWS-REDO'],
      'skills': ['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_build/SKILL.md'],
      'task': 'Judge U4-C2-ROWS-REDO (REV-U4-C2-ROWS must-fix 1+2): glow C6 Bounce pulse f1059-1073 carried on both boat lines; cutter C3 '
              'f1299-1962 equal to v3; nothing outside f681-1298 changes on the merge target; per-frame check check_splice_frames.py and its '
              'probes (work/u4-c2-rows-redo/README.md). Use your own independent per-frame route (numpy), baseline pinned spec-before + v3 dump.',
      'claim_proof': {'scope': 'single', 'boundary': 'NE-4 splice entries of unit4-build/spec-c2-fill.json and the new check; out of scope: other C2 rows, live spec/, C1, C3 build',
        'reference': 'work/u4-spec-merge/spec-before/look.json + unit4-build/dump v3 look| channels',
        'known_bad': 'work/u4-c2-rows-redo/backup/spec-c2-fill.json (pulse deleted, cutter C3 leak) and work/rev-u4-c2-rows/P3-c3-hold.json',
        'live_shape': 'fill-on-live per frame 1-1962: equals live outside 681-1298, equals v3 on C3, plan + carried pulse inside'}})
jobsdb.update(fn); print('jobsdb: code-done + REV registered', now)
