"""U2-AUDIO (H121/H122): build the Unit 2 mix through kit/audio.py and prove it sample-identical to the
shipped Unit 2 mix unit2-ravi-v1/work/audio/u2-v1.wav (+ -music-bed.wav), the audio track of
unit2-final/Unit-02-FINAL.mp4 (unit2-final/scripts/assemble_final.py maps work/audio/u2-v1.wav).

Inputs exactly as the shipped build (unit2-ravi-v1/scripts/build_audio_u2v1.py, mode v1):
  score unit1-final/work/snd/02/u2-score.wav from sample 0, gain 1.0, one continuous run;
  13 takes from work/cut13/opening/sound/u2-strips.json moved whole by the v1 pause list.
Method: one audio library for every unit (kit/audio.build_unit_audio) + integer-sample equality on decoded
PCM_24 and kit/audio.verify_music_run on the bed. Writes only unit2-build/scratch/ and unit2-build/scratch/u2-audio-knownbad.json.
Run: ~/workspace/tools/audioenv/bin/python3 unit2-build/u2_audio_kit.py
"""
import os, sys, json
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit')
import numpy as np, soundfile as sf
import audio as A

S = P + 'unit1-final/work/snd/02/'
SHIPPED = P + 'unit2-ravi-v1/work/audio/u2-v1.wav'
SHIPPED_BED = P + 'unit2-ravi-v1/work/audio/u2-v1-music-bed.wav'
PAUSES = [(575, 13), (775, 16), (1020, 16), (1355, -70), (1900, -9), (2182, 15), (2445, -5), (2700, -10)]
FRAMES = 2782 + sum(d for _, d in PAUSES)          # 2748, as the shipped log
OUT = P + 'unit2-build/scratch/u2-kit-bad.wav'
assert FRAMES == 2748

strips = json.load(open(P + 'work/cut13/opening/sound/u2-strips.json'))['strips']
takes = [(S + st['id'] + '.wav', st['start']) for st in strips]
log = A.build_unit_audio(S + 'u2-score.wav', takes, FRAMES, OUT, pauses=PAUSES, score_offset=0, gain=1.0,
                         end_fade="inclusive")

def rd(p):
    a, r = sf.read(p, dtype='int32'); assert r == 48000; return a

res = {}
for name, new, old in (('mix', OUT, SHIPPED), ('music bed', OUT.replace('.wav', '-music-bed.wav'), SHIPPED_BED)):
    a, b = rd(new), rd(old)
    same = a.shape == b.shape
    diff = int(np.abs(a.astype(np.int64) - b).max()) if same else None
    res[name] = dict(samples=list(a.shape), shipped=list(b.shape), identical=bool(same and diff == 0),
                     max_abs_diff_int32=diff)
vm = A.verify_music_run(OUT.replace('.wav', '-music-bed.wav'), S + 'u2-score.wav', score_offset=0, gain=1.0,
                        fade=log['end_fade'])
out = dict(job='U2-AUDIO', kit_log=log, compare=res, verify_music_run=vm,
           verdict='PASS' if all(v['identical'] for v in res.values()) and vm['ok'] else 'FAIL')
os.makedirs(P + 'unit2-build/proof', exist_ok=True)
json.dump(out, open(P + 'unit2-build/scratch/u2-audio-knownbad.json', 'w'), indent=1, default=str)
print('U2-AUDIO', out['verdict'], json.dumps(res), 'verify_music_run:', vm)
sys.exit(0 if out['verdict'] == 'PASS' else 1)
