"""Unit 1 FINAL mix under Hadi's music rule (Dec 22, 2026):
the music is ONE continuous, unedited run of the Unit 1 score (score.wav) starting at film frame 1.
No cuts, loops, repeats, stretches or crossfades in the music. Only volume may change (none applied here).
Voice: the nine original takes, sample-for-sample, placed at the agreed v5 frames (silence between takes only).
Usage: python3 build_audio_final.py <mode: cut13|final> <out.wav> <log.json>"""
import numpy as np, sys, json, os
from scipy.io import wavfile
import soundfile as sf
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/work/cut13/opening/workshop'))
from cues import TAKES
SRC = os.path.expanduser('~/workspace/projects/section-zero-blender/work/u1src/u1audio')
MODE, OUT, LOG = sys.argv[1:4]
R = 48000; SPF = 1600
ADDS = {} if MODE == 'cut13' else {492: 13, 531: 13, 776: 27, 1212: 13}   # v5 pause edits (after old frame, frames added)
FRAMES = 1290 + sum(ADDS.values())
score, r = sf.read(os.path.join(SRC, 'score.wav'), dtype='float64'); assert r == R and score.shape[1] == 2
music_gain = 1.0                      # volume is the only permitted music change; unchanged from Cut 13
total = FRAMES * SPF
bed = np.zeros((total, 2)); n = min(len(score), total)
bed[:n] = score[:n] * music_gain      # one contiguous copy, offset 0, untouched samples
mix = bed.copy(); placed = []
for beat, s, e, line, w in TAKES:
    sh = sum(v for k, v in ADDS.items() if s > k)
    t, rr = sf.read(os.path.join(SRC, 'takes', beat + '.wav'), dtype='float64'); assert rr == R and t.ndim == 1
    a = (s - 1 + sh) * SPF
    mix[a:a + len(t)] += t[:, None]
    placed.append(dict(beat=beat, cut13_frame=s, final_frame=s + sh, end_frame=s + sh + len(t) // SPF - 1))
peak = float(np.abs(mix).max())
sf.write(OUT, mix, R, subtype='PCM_24')
sf.write(OUT.replace('.wav', '-music-bed.wav'), bed, R, subtype='PCM_24')
json.dump(dict(mode=MODE, frames=FRAMES, seconds=total / R, music=dict(source='u1audio/score.wav', source_seconds=len(score) / R,
          offset_samples=0, music_gain=music_gain, music_ends_at_s=len(score) / R, edits=[]), takes=placed, peak=round(peak, 4)),
          open(LOG, 'w'), indent=1)
print('wrote', OUT, FRAMES, 'frames', total / R, 's peak', round(peak, 4))
