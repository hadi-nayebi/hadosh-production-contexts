"""U1-AUDIO-KIT (H120/H121; Unit 1 part of RD-AUDIO): build the Unit 1 mix through kit/audio.py
and prove it sample-identical to the shipped Unit 1 mix (unit1-final/work/u1-final-mix.wav, the
source of Mix-01.flac and the FINAL mp4's AAC track).

Method: one library for every unit's audio (kit/audio.build_unit_audio: one continuous score run,
volume only, whole takes placed at their frames) + sample-exact comparison (numpy array equality on
the decoded PCM_24 samples) and kit/audio.verify_music_run on the bed.
Run with the audio env: ~/workspace/tools/audioenv/bin/python3 unit1-fix2/u1_audio_kit.py
Writes /tmp/u1-kit-mix.wav (+ -music-bed.wav, .json) and unit2-build/scratch/u1-audio-kit-recheck.json.
Never writes the shipped mix.
"""
import os, sys, json
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit')
import numpy as np, soundfile as sf
import audio as A

SRC = P + 'work/u1src/u1audio/'
SHIPPED = P + 'unit1-final/work/u1-final-mix.wav'
SHIPPED_BED = P + 'unit1-final/work/u1-final-mix-music-bed.wav'
LOG = json.load(open(P + 'unit1-final/logs/audio_final.json'))
OUT = P + 'unit2-build/scratch/u1-kit-mix.wav'

takes = [(SRC + 'takes/%s.wav' % t['beat'], t['final_frame']) for t in LOG['takes']]
log = A.build_unit_audio(SRC + 'score.wav', takes, LOG['frames'], OUT, pauses=(), score_offset=0, gain=1.0)

def rd(p):
    a, r = sf.read(p, dtype='int32'); assert r == 48000; return a

res = {}
for name, new, old in (('mix', OUT, SHIPPED), ('music bed', OUT.replace('.wav', '-music-bed.wav'), SHIPPED_BED)):
    a, b = rd(new), rd(old)
    same_shape = a.shape == b.shape
    diff = int(np.abs(a.astype(np.int64) - b).max()) if same_shape else None
    res[name] = dict(samples=list(a.shape), shipped=list(b.shape), identical=bool(same_shape and diff == 0),
                     max_abs_diff_int32=diff)
vm = A.verify_music_run(OUT.replace('.wav', '-music-bed.wav'), SRC + 'score.wav', score_offset=0, gain=1.0, fade=0)
out = dict(job='U1-AUDIO-KIT', kit_log=log, compare=res, verify_music_run=vm,
           verdict='PASS' if all(v['identical'] for v in res.values()) else 'FAIL')
json.dump(out, open(P + 'unit2-build/scratch/u1-audio-kit-recheck.json', 'w'), indent=1, default=str)
print('U1-AUDIO-KIT', out['verdict'], json.dumps(res), 'verify_music_run:', vm)
