"""Unit 3 · Ravi v1 audio on kit/audio.py (Hadi's music rule).
Music: ONE untouched run of u3-score.wav, gain 1.0, starting at score sample 62*1600 at Unit 3 frame 1 = exactly where
Cut 16 placed it (Unit 3 score enters at Unit 2's natural score end, 62 frames before the picture join), so the
Unit 2 -> 3 join is Cut 16's seamless handoff. Voice: the 17 original takes, whole, moved only by the pause remap."""
import sys, os, json
H = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, H + '/kit')
import audio as KA, timing as KT
S = H + '/unit1-final/work/snd/03/'
PAUSES = [(420, -9), (855, -12), (1098, 11), (1648, -10), (3235, -8), (3480, -16), (4070, -17)]
FR = 4145 + sum(d for _, d in PAUSES)
strips = json.load(open(H + '/work/cut13/opening/sound/u3-strips.json'))['strips']
takes = [(S + st['id'] + '.wav', st['start']) for st in strips]
OUT = H + '/unit3-ravi-v1/work/audio/u3-v1.wav'
log = KA.build_unit_audio(S + 'u3-score.wav', takes, FR, OUT, pauses=PAUSES, score_offset=62 * KA.SPF, gain=1.0)
v = KA.verify_music_run(OUT.replace('.wav', '-music-bed.wav'), S + 'u3-score.wav', score_offset=62 * KA.SPF, gain=1.0, fade=0)
log['verify_music_run'] = v; log['loudness'] = KA.loudness(OUT); log['clicks'] = KA.clicks(OUT)
json.dump(log, open(OUT.replace('.wav', '.json'), 'w'), indent=1)
print(FR, json.dumps({k: log[k] for k in ('used', 'covers_unit', 'next_unit_offset', 'end_fade', 'peak', 'verify_music_run', 'loudness', 'clicks')}))
