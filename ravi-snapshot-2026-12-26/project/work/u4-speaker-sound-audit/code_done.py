import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-SPEAKER-SOUND-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 speaker and sound audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-SPEAKER-SOUND-AUDIT'], 'reviews': ['U4-SPEAKER-SOUND-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-SPEAKER-SOUND-AUDIT against its task/claim_proof and evidence "
  "work/u4-speaker-sound-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, "
  "speakers.csv): known-bad duplicate/blank/NaN-volume/unknown-channels/unknown-owner "
  "plants through classify+judge, census source 1376 judged 1376 named_unjudged 0 "
  "difference 0, UNRECORDED 1376 speakers_recorded 0 speaker_objects 0, "
  "geom/sdna sound_datablocks 0, Unit 3 reference source 1631 UNRECORDED 1631, "
  "decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, "
  "must-fix/archive; record spelling_shape_evidence on close. "
  "Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, UNRECORDED 1631 of 1631',
  'known_bad': 'planted duplicate, blank, NaN-volume, unknown-channels and unknown-owner speakers refused by name',
  'live_shape': 'census source 1376 judged 1376 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-SPEAKER-SOUND-AUDIT (Dec 26, evidence "
 "work/u4-speaker-sound-audit/README.md + speakers.csv 1376 rows, known-bad plants "
 "40 bad 0, Unit 3 reference source 1631 UNRECORDED 1631): census source 1376 "
 "judged 1376 named_unjudged 0 difference 0, UNRECORDED 1376 speakers_recorded 0 "
 "speaker_objects 0, field_synonyms claimed_sound_datablocks 2 count_outside 0, "
 "geom_sound_datablocks 0 sdna_sound_datablocks 0, extractor reads 0. Decide "
 "before spec fill: (1) GEN speakers declared by owner and datablock name with "
 "sound named or None, or zero by declaration; GEN check reads speakers and "
 "sounds from the built scene re-proving zero NONFINITE/UNKNOWN-CHANNELS/"
 "FAIL-RANGE/UNKNOWN-OWNER (dump records none); (2) speaker values declared "
 "(volume, volume_min, volume_max, pitch, attenuation, cone angles, "
 "cone_volume_outer, distances, muted) and sound declared with filepath, "
 "packed state, channels and samplerate, or dropped by name, a declared "
 "filepath must exist or be packed; (3) audio stays the external mix, a GEN "
 "speaker or sound with no declared consumer in the mix plan refused by name, "
 "built-scene speaker-object and sound-datablock counts re-prove declared zero.")
def f(dd):
    if not any(j['id'] == 'REV-U4-SPEAKER-SOUND-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-SPEAKER-SOUND-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 40 bad 0 NONFINITE UNKNOWN-CHANNELS FAIL-RANGE UNRECORDED UNKNOWN-OWNER PASS',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-SPEAKER-SOUND-AUDIT -- nice -n 15 python3 work/u4-speaker-sound-audit/audit.py --known-bad',
               'log': 'work/u4-speaker-sound-audit/known-bad.log'},
              {'claim': 'source 1376 judged 1376 named_unjudged 0 difference 0; UNRECORDED 1376; speakers_recorded 0; speaker_objects 0; count_outside 0; geom_sound_datablocks 0 sdna_sound_datablocks 0; extractor_speaker_reads 0; reference_u3_source source 1631 UNRECORDED 1631; speakers_csv_rows 1376',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every object record judged; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-SPEAKER-SOUND-AUDIT -- nice -n 15 python3 work/u4-speaker-sound-audit/audit.py --u4',
               'log': 'work/u4-speaker-sound-audit/run.log'}],
              'hostile': [{'shape': 'recorded speaker with duplicate/blank name, nonfinite volume/pitch, unknown channels enum or out-of-doc range passing as declared GEN state; unrecorded speakers read as clean',
                           'result': 'plants NONFINITE/UNKNOWN-CHANNELS/FAIL-RANGE/UNKNOWN-OWNER by name; live absence verdicts UNRECORDED 1376, never PASS, census difference 0 count_outside 0, speaker_objects 0 and sound_datablocks 0 presence channels'}]},
             census_evidence={'censuses': [
              {'source': 'every object record in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras',
               'source_count': 1376, 'judged_count': 1376, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-speaker-sound-audit/audit.py --u4', 'cwd': 'PROJ',
               'log': 'work/u4-speaker-sound-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-speaker-sound-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-speaker-sound-audit/known-bad.log', 'work/u4-speaker-sound-audit/run.log',
                       'work/u4-speaker-sound-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '0.1', 'reason': 'Blender doc pitch floor constant'},
                         {'token': '10', 'reason': 'Blender doc pitch ceiling constant'},
                         {'token': '360', 'reason': 'Blender doc cone angle constant'},
                         {'token': 'SURROUND_51/SURROUND_61/SURROUND_71', 'reason': 'Blender doc channels enum names'},
                         {'token': 'dump-v3', 'reason': 'dump filename'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-SPEAKER-SOUND-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-SPEAKER-SOUND-AUDIT')
            if 'U4-SPEAKER-SOUND-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-SPEAKER-SOUND-AUDIT' in j['task'],
      'U4-SPEAKER-SOUND-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-SPEAKER-SOUND-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-SPEAKER-SOUND-AUDIT'],
      'jobs', len(d['jobs']))
