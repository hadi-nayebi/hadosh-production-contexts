"""U5-AUDIO register edit: code-done record + fresh REV-U5-AUDIO (scheduled). Run from OPS:
python3 ~/workspace/projects/section-zero-blender/work/u5-audio/register_codedone.py"""
import datetime, os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import jobsdb
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).replace(microsecond=0).isoformat()
F = 'work/u5-audio/facts.log'; C = 'python3 work/u5-audio/facts.py'
def de(claim, source, basis): return dict(claim=claim, source=source, basis=basis, cwd='PROJ', command=C, log=F)
H = lambda s, r: dict(shape=s, result='refused by name: ' + r)
EX = [('LSB24', 'unit name'), ('4→5', 'unit join name'), ('B049.1', 'transcript beat id'), ('0.5', 'PLAN.md music block size constant'),
      ('15', 'nice level in the run command'), ('/workspace/tools/audioenv/bin/python3', 'interpreter path'), ('5', 'unit number'),
      ('7', 'spec layer number'), ('4', 'unit number'), ("4's", 'unit number'), ('6', 'unit number'), ('-55', 'PLAN.md music level floor constant')]
PJ = '~/workspace/projects/section-zero-blender/'
def fn(d):
    j = [x for x in d['jobs'] if x['id'] == 'U5-AUDIO'][0]
    j['status'] = 'code-done'; j['code_done_at'] = now
    j['outputs'] = [PJ + p for p in ('unit5-build/build_u5_audio.py', 'unit5-build/audio/sound.json', 'unit5-build/audio/u5-gen.wav',
                                     'unit5-build/audio/u5-gen-voice.wav', 'unit5-build/audio/u5-gen-music-bed.wav',
                                     'unit5-build/proof/u5-audio.json', 'work/u5-audio/README.md')]
    j['code_done'] = {'derived': [
        de('verdict PASS frames 3380 inserts 17 plus_frames 144', 'unit5-build/proof/u5-audio.json verdict/frames/edits', 'whole unit, reviewed retime.json edits'),
        de('in_sample 2849864 out_sample 8257864 end_extension_s 4.8', 'proof music', 'one run of workshop-score.f32.wav'),
        de('xfade_from 11694735 unit4_frames 1950 plan_xf 11713935', 'proof music + unit4-build/audio/u4-gen-retimed.json', 'restart source at the Unit 4 to 5 join'),
        de('unit6_run_end_s 250.239 recording_s 262.032', 'proof music unit6_in_sample_next + Unit 6 frames', 'knock-on for Unit 6 owner'),
        de('word_blocks 176 identical 176', 'proof word_blocks', 'voiced runs above -40 dB on the v7A voice'),
        de('pause_rows 42 judged 42 unjudged 0', 'proof pause_check', 'every silence of 9+ frames re-measured on the built voice'),
        de('known_bads_caught 8 of 8', 'proof known_bads', 'judge() on planted bad mixes'),
        de('lufs -14.7 true_peak -1.9 v7a_envelope_lsb24 0.998', 'proof loudness + v7A bed proof', 'whole mix, ebur128')],
        'hostile': [H('missing retime file', 'REFUSED: retime file unreadable (probes.log)'),
                    H('malformed JSON', 'REFUSED: retime file unreadable (probes.log)'),
                    H('empty object / container not object', 'REFUSED: retime basis None / retime.json is not an object'),
                    H('falsy edits {} and empty list', 'REFUSED: retime.edits missing/empty/not a list'),
                    H('bool, NaN, unhashable, negative, padded, past-end edit', 'REFUSED: retime edit ... is not [after_frame in 1..3235, positive int]'),
                    H('huge int delta 10**400', 'REFUSED: retime.total_new 3380 != 3236 + sum(edits)'),
                    H('duplicate edit frame', 'REFUSED: duplicate edit frames in retime.edits'),
                    H('edit with no pause row / delta mismatch', 'REFUSED: edit at 61 has no pause row / delta 30 != row delta 31'),
                    H('insert outside its silence', 'REFUSED: insert at f60 (sample 96000) is not inside its silence 61-68 with edge room')]}
    j['prose_count_evidence'] = {'files': [{'path': 'work/u5-audio/README.md', 'cwd': 'PROJ',
                                            'logs': ['work/u5-audio/facts.log', 'work/u5-audio/build.log', 'work/u5-audio/probes.log'],
                                            'exempt': [{'token': t, 'reason': r} for t, r in EX]}]}
    j['census_evidence'] = {'censuses': [{'source': 'every silence of 9+ frames measured on the built Unit 5 GEN voice (pauses.py method)',
                                          'source_count': 42, 'judged_count': 42, 'named_unjudged_count': 0, 'unjudged_reasons': [],
                                          'command': C, 'cwd': 'PROJ', 'log': F}]}
    if not any(x['id'] == 'REV-U5-AUDIO' for x in d['jobs']):
        d['jobs'].append({"id": "REV-U5-AUDIO", "kind": "video", "type": "review", "unit": ["U5"], "request": "H201",
            "title": "Review Unit 5 GEN audio", "status": "scheduled", "est_min": 10, "created": now,
            "depends_on": ["U5-AUDIO"], "reviews": ["U5-AUDIO"], "film_consumer": "Unit 5 GEN build sound layer + draft audio",
            "skills": ["~/workspace/custom-skills/worker_review/SKILL.md", "~/workspace/custom-skills/section_zero_standards/SKILL.md",
                       "~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md"],
            "task": "Review U5-AUDIO (work/u5-audio/README.md, unit5-build/build_u5_audio.py, proof unit5-build/proof/u5-audio.json, sound.json): rerun builder/probes/facts under cpulock and diff logs; prove music one continuous run (only end extends), voice-only retime with word blocks bit-identical, every pause in bounds on the built voice, 4->5 restart from the current Unit 4 run end, line A flagged as Hadi's call; listen-check the 17 room-tone joins. Must-fix/archive; verdict right way or shortcut. Read-only.",
            "claim_proof": {"scope": "single", "boundary": "U5-AUDIO outputs only; out of scope: picture, Blender, A/B/C pick, Unit 6 rebuild",
                            "reference": "u5-v7A-voice.wav/u5-v7A-bed.wav, clean-music/logs/plan.json, work/u5-gen-inputs/retime.json, clean-music/src/workshop-score.f32.wav",
                            "known_bad": "a music splice, a moved word, a fill outside its silence, a pause out of bounds, a stale Unit 4 crossfade source must be found",
                            "live_shape": "3380 f, 17 inserts, bed one run 2849864..8257864, 42 silences judged"}})
jobsdb.update(fn); print('ok', now)
