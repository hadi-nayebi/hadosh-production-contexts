"""Unit 2 · Ravi v1 audio under Hadi's music rule.
Music: ONE continuous, unedited run of u2-score.wav from sample 0, gain 1.0, cut at the (shorter) unit end.
Voice: the 13 original takes, sample-for-sample, moved as whole takes to the v1 frames (silence only between takes).
Usage: python build_audio_u2v1.py <cut13|v1> <out.wav> <log.json>"""
import numpy as np, sys, json, os
import soundfile as sf
H = os.path.expanduser('~/workspace/projects/section-zero-blender')
S = H + '/unit1-final/work/snd/02/'
MODE, OUT, LOG = sys.argv[1:4]
R = 48000; SPF = 1600
PAUSES = [] if MODE == 'cut13' else [(575, 13), (775, 16), (1020, 16), (1355, -70), (1900, -9), (2182, 15), (2445, -5), (2700, -10)]
FRAMES = 2782 + sum(d for _, d in PAUSES)
def shift(f): return f + sum(d for p, d in PAUSES if f > p)
score, r = sf.read(S + 'u2-score.wav', dtype='float64'); assert r == R and score.shape[1] == 2
gain = 1.0
total = FRAMES * SPF
bed = np.zeros((total, 2)); n = min(len(score), total); bed[:n] = score[:n] * gain
FADE = 480 if n < len(score) else 0      # volume only: 10 ms fade-out where the unit now ends inside the score (no click at the U3 join)
env = np.ones(n); env[n - FADE:] = np.linspace(1, 0, FADE + 1)[1:] if FADE else 1
bed[:n] *= env[:, None]
mix = bed.copy(); placed = []
strips = json.load(open(H + '/work/cut13/opening/sound/u2-strips.json'))['strips']
for st in strips:
    t, rr = sf.read(S + st['id'] + '.wav', dtype='float64'); assert rr == R and t.ndim == 1
    a = (shift(st['start']) - 1) * SPF
    t = t[:total - a]
    mix[a:a + len(t)] += t[:, None]
    placed.append(dict(beat=st['id'], cut13_frame=st['start'], v1_frame=shift(st['start']), samples=len(t)))
sf.write(OUT, mix, R, subtype='PCM_24')
sf.write(OUT.replace('.wav', '-music-bed.wav'), bed, R, subtype='PCM_24')
json.dump(dict(mode=MODE, frames=FRAMES, seconds=total / R, music=dict(source='u2-score.wav', source_seconds=len(score) / R, offset_samples=0,
          gain=gain, end_fade_samples=FADE, used_samples=n, unused_tail_s=(len(score) - n) / R, covers_whole_unit=len(score) >= total), takes=placed,
          peak=float(np.abs(mix).max())), open(LOG, 'w'), indent=1)
print('wrote', OUT, FRAMES, total / R, 'peak', np.abs(mix).max())
