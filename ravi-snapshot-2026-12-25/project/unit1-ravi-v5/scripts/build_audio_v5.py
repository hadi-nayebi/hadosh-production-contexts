"""Build the Ravi v5 Unit 1 mix: same 9 voice takes (untouched samples, only moved later in time)
plus the same score with whole music beats repeated inside four pauses (equal-power crossfades).
Usage: python3 build_audio_v4.py <u1audio dir> <out.wav> <log.json>"""
import numpy as np, sys, json, os
from scipy.io import wavfile
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/work/cut13/opening/workshop'))
from cues import TAKES
SRC, OUT, LOG = sys.argv[1:4]
R = 48000; SPF = 1600
def load(p):
    r, d = wavfile.read(p); assert r == R
    return d.astype(np.float64) / 2147483648.0 if d.dtype == np.int32 else d.astype(np.float64) / 32768.0
score = load(os.path.join(SRC, 'score.wav'))
BEAT = 3.53 / 8; PH = -0.006
# (after film frame, frames added, beat index where the music repeat goes)  -- frames from apply_v4.py
EDITS = [(492, 13, 37), (531, 13, 41), (776, 27, 59), (1212, 13, 92)]
XF = int(0.030 * R)
def splice(x, at, n):
    """repeat x[at-n:at] at sample 'at' (crossfaded join)."""
    seg = x[at - n:at].copy()
    tail = x[at:].copy()
    w = np.linspace(0, np.pi / 2, XF)[:, None]
    # join A: end of original up to 'at' flows into the repeated segment start
    head = x[:at].copy()
    seg[:XF] = head[-XF:] * np.cos(w) + seg[:XF] * np.sin(w)  # crossfade into repeat
    head = head[:-XF]
    return np.concatenate([head, seg, tail])
music_log = []
shift = 0
for f, d, k in EDITS:
    at = int(round((k * BEAT + PH) * R)) + shift
    n = d * SPF
    score = splice(score, at, n)
    music_log.append(dict(after_frame=f, frames=d, seconds=round(d / 30, 3), music_beat=k, at_s=round(at / R, 3)))
    shift += n - XF
# crossfades shortened the score by XF per edit: pad tail (score ends in a fade, so add silence)
total = 1356 * SPF
score = np.concatenate([score, np.zeros((max(0, total - len(score)), 2))])[:total]
mix = score.copy()
cum = 0; placed = []
adds = {492: 13, 531: 13, 776: 27, 1212: 13}
for beat, s, e, line, w in TAKES:
    shift_f = sum(v for k, v in adds.items() if s > k)
    t = load(os.path.join(SRC, 'takes', beat + '.wav'))
    a = (s - 1 + shift_f) * SPF
    mix[a:a + len(t)] += t[:, None]
    placed.append(dict(beat=beat, old_start_frame=s, new_start_frame=s + shift_f, samples=len(t)))
peak = np.abs(mix).max()
wavfile.write(OUT, R, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
json.dump(dict(music=music_log, takes=placed, peak=round(float(peak), 4), seconds=total / R), open(LOG, 'w'), indent=1)
print('wrote', OUT, total / R, 's peak', round(float(peak), 3))
