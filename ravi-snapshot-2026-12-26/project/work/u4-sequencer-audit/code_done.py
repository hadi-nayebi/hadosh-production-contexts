import copy, json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-SEQUENCER-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-SEQUENCER-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-SEQUENCER-AUDIT'], reviews=['U4-SEQUENCER-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-SEQUENCER-AUDIT against its task/claim_proof and evidence work/u4-sequencer-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, strips.csv): known-bad muted/NaN-volume/overlap/unknown-type plants through classify+judge, Unit 3 reference source 0 and GEN spec strips 0 mix_takes 17, census source 0 judged 0 named_unjudged 0 difference 0 in three agreeing extractors, sound coverage 0 of 1962, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 source sequencer source 0, GEN spec strips 0 mix external kit/audio', 'known_bad': 'planted muted, NaN-volume, overlapping or unknown-type strip passing as declared GEN state', 'live_shape': 'source 0 judged 0 difference 0, extractors agree, sound coverage 0 of 1962'})
consumer = (" Consumer requirement from U4-SEQUENCER-AUDIT (Dec 26, evidence work/u4-sequencer-audit/README.md + strips.csv 0 rows, known-bad muted/NaN-volume/overlap/unknown-type plants flagged through classify+judge, Unit 3 reference source 0 GEN spec strips 0 layer 7 mix_frames 4084 mix_takes 17): census source 0 judged 0 named_unjudged 0 difference 0, extractors agree strip_counts [0, 0, 0]; sequencer_present True, use_sequencer False, sound_datablocks 0; sound_coverage_frames 0 of unit_frames 1962 gaps 1; muted_strips 0 volume_animated_strips 0. Decide before spec fill: (1) GEN sequencer strips declared empty, audio external kit mix, music one continuous run, voice per beat, effects separate; (2) GEN check re-proves strips 0, zero MUTED/OVERLAP/UNKNOWN-TYPE, any later strip declared per channel with type/range/volume; (3) volume change only through mix gain envelope, no strip volume keyframes; (4) use_sequencer False and sound_datablocks 0 re-proved in GEN. Named limit: no extractor dumps mute; dump-v3 anim_volume always None.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-SEQUENCER-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 20 bad 0 MUTED NONFINITE OVERLAP UNKNOWN-TYPE PASS; reference_u3 source 0 judged 0 named_unjudged 0 difference 0; reference_u3_gen_spec strips 0 layer 7 mix_frames 4084 mix_takes 17',
               'source': 'unit3-build/dump/dump-v9.json + sdna-v6/geom-v6 + unit3-build/spec/sound.json + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-sequencer-audit/audit.py --known-bad', 'log': 'work/u4-sequencer-audit/known-bad.log'},
              {'claim': 'dump-v3 source 0 judged 0 named_unjudged 0 difference 0; sdna-v3 source 0; geom-v3 source 0; extractors_agree True strip_counts [0, 0, 0]; use_sequencer False sound_datablocks 0; sound_coverage_frames 0 unit_frames 1962 gaps 1; muted_strips 0 volume_animated_strips 0; strips_csv_rows 0',
               'source': 'unit4-build/dump/dump-v3.json + sdna-v3.json + geom-v3.json', 'basis': 'every sequencer strip record in three extractors judged; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-sequencer-audit/audit.py', 'log': 'work/u4-sequencer-audit/run.log'}],
              'hostile': [{'shape': 'muted, NaN/bool volume, same-channel overlap, unknown/lowercase type, duplicate name or animated-flag mismatch passing as declared GEN sequencer state',
                           'result': 'plants MUTED/NONFINITE/OVERLAP/UNKNOWN-TYPE/DUPLICATE-NAME/FAIL-ANIMATED-FLAG by name; census difference 0, count_outside 0'}]},
             census_evidence={'censuses': [
              {'source': 'every frame of the Unit 4 range judged for sequencer sound coverage from unit4-build/dump/sdna-v3.json strips, cross-checked dump-v3/geom-v3 agreeing empty',
               'source_count': 1962, 'judged_count': 1962, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-sequencer-audit/audit.py', 'cwd': 'PROJ', 'log': 'work/u4-sequencer-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-sequencer-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-sequencer-audit/known-bad.log', 'work/u4-sequencer-audit/run.log', 'work/u4-sequencer-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-SEQUENCER-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-SEQUENCER-AUDIT')
            if 'U4-SEQUENCER-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-SEQUENCER-AUDIT' in j['task'], 'U4-SEQUENCER-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-SEQUENCER-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-SEQUENCER-AUDIT'], 'jobs', len(d['jobs']))
