"""Verify Unit 2 v1 audio: music bed sample-exact vs u2-score (one continuous run from sample 0), each voice take
sample-exact at its new place, silence-only changes between takes, word cues vs picture shift, pause lengths."""
import numpy as np, json, os, soundfile as sf
H = os.path.expanduser('~/workspace/projects/section-zero-blender'); W = H + '/unit2-ravi-v1/'
S = H + '/unit1-final/work/snd/02/'
score, R = sf.read(S + 'u2-score.wav', dtype='float64')
bed, _ = sf.read(W + 'work/audio/u2-v1-music-bed.wav', dtype='float64')
mix, _ = sf.read(W + 'work/audio/u2-v1.wav', dtype='float64')
out = {}
n = len(bed)
out['bed_equals_score_except_last_10ms'] = bool(np.array_equal(bed[:n - 480], score[:n - 480]))
ramp = np.linspace(1, 0, 481)[1:]
out['last_10ms_is_score_times_fade_only'] = bool(np.abs(bed[n - 480:] - score[n - 480:n] * ramp[:, None]).max() < 2e-7)
# continuity: best offset of every 1 s block of the bed in the score must be exactly its own position
offs = []
for a in range(0, n - R, R):
    blk = bed[a:a + R, 0]
    # exact check at expected place and +-1 beat around
    offs.append(int(np.argmin([np.abs(score[a + d:a + d + R, 0] - blk).max() if 0 <= a + d and a + d + R <= len(score) else 9 for d in (-22320, 0, 22320)])) - 1)
out['blocks_at_own_position'] = sum(1 for o in offs if o == 0); out['blocks'] = len(offs)
PAUSES = [(575, 13), (775, 16), (1020, 16), (1355, -70), (1900, -9), (2182, 15), (2445, -5), (2700, -10)]
def shift(f): return f + sum(d for p, d in PAUSES if f > p)
strips = json.load(open(H + '/work/cut13/opening/sound/u2-strips.json'))['strips']
voice = mix - bed
takes = []; prev_end = 0; ok_sil = True
for st in strips:
    t, _ = sf.read(S + st['id'] + '.wav', dtype='float64')
    a = (shift(st['start']) - 1) * 1600; t = t[:n - a]
    seg = voice[a:a + len(t), 0]
    err = float(np.abs(seg - t).max())
    gap = voice[prev_end:a, 0]; ok_sil &= bool(np.abs(gap).max() < 1e-6) if len(gap) else True
    takes.append(dict(take=st['id'], old=st['start'], new=shift(st['start']), max_err=err)); prev_end = a + len(t)
out['takes'] = takes; out['takes_exact_(<1e-6, 24-bit rounding)'] = all(t['max_err'] < 2e-6 for t in takes); out['only_silence_between_takes'] = ok_sil
U = json.load(open(H + '/work/cut13/opening/sound/u2.json'))
cues = []
for b in U['beats']:
    s0 = [s for s in strips if s['id'] == b['id']][0]['start']
    for f, w in b['words']:
        cues.append(dict(take=b['id'], word=w, old=f, voice_new=f - s0 + shift(s0), picture_new=shift(f)))
bad = [c for c in cues if abs(c['voice_new'] - c['picture_new']) > 1]
out['word_cues'] = len(cues); out['word_cues_off_by_more_than_1_frame'] = bad
# acoustic pauses (RMS gate -45 dB, 10 ms) between takes
win = 480; e = voice[:, 0]; rms = np.sqrt(np.convolve(e * e, np.ones(win) / win, 'same')[::win]); on = 20 * np.log10(rms + 1e-12) > -45
gaps = []
for i in range(len(strips) - 1):
    a = (shift(strips[i]['start']) - 1) * 1600 // win; b = (shift(strips[i + 1]['start']) - 1) * 1600 // win
    seg = on[a:b + 40]; last_on = a + np.where(on[a:b])[0].max(); nxt = b + np.where(on[b:b + 400])[0].min()
    gaps.append(dict(between=strips[i]['id'] + '->' + strips[i + 1]['id'], seconds=round((nxt - last_on) * win / R, 3)))
out['pauses_v1'] = gaps
json.dump(out, open(W + 'logs/verify_audio_v1.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('takes', 'word_cues_off_by_more_than_1_frame')}, indent=1), 'bad cues', len(bad))
