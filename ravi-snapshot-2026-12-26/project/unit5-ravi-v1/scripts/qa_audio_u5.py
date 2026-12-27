"""Unit 5 v1 audio QA (final audio from the clean recording). Run with ~/workspace/tools/audioenv/bin/python3 (numpy)."""
import sys, os, json, subprocess as sp, numpy as np
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); W = P + 'unit5-ravi-v1/'
sys.path.insert(0, W + 'scripts'); sys.path.insert(0, P + 'kit'); import wavio
plan = json.load(open(P + 'clean-music/logs/plan.json'))['units']['5']
bed, sr = wavio.read(P + 'clean-music/units/u5-clean-bed.wav')
v, _ = wavio.read(W + 'work/audio/u5-v1-voice.wav'); mix, _ = wavio.read(W + 'work/audio/u5-v1-mix.wav')
env = np.load(P + 'clean-music/units/u5-envelope.npy')
N = len(bed); out = {}
rec, _ = wavio.read(P + 'clean-music/src/workshop-score.f32.wav', plan['p_sample'], N)
e = env.reshape(-1, 1) if env.ndim == 1 else env
a = 48000   # after the 1 s incoming crossfade
err = np.abs(bed[a:] - rec[a:] * e[a:]) * 8388608
out['sample_exact'] = dict(compare='bed == recording[59.372 s + n] x envelope (n >= 1 s, after the join crossfade)',
                           max_err_lsb24=round(float(err.max()), 3), pass_=bool(err.max() <= 1.5))
out['mix_is_bed_plus_voice'] = round(float(np.abs(mix - (bed + v)).max()), 9)
# voice takes moved whole: compare with Cut 16 voice slice
c16, _ = wavio.read(P + 'cut16-build/work/film-voice.wav', 10157 * 1600, 3075 * 1600)
ins = [(1313600, 9600), (2313600, 6400)]
o = 0; segs = []; prev = 0
for s, n in ins:
    segs.append(np.abs(v[prev + o:s + o] - c16[prev:s]).max()); assert np.all(v[s + o:s + o + n] == 0); o += n; prev = s
segs.append(np.abs(v[prev + o:] - c16[prev:]).max())
out['voice_takes_identical_to_cut16'] = [float(x) for x in segs]
# levels every 0.5 s (music bed) and longest run below -55 dB while voice speaks
R = sr // 2
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
mb = [db(bed[i:i + R]) for i in range(0, N - R + 1, R)]; vb = [db(v[i:i + R]) for i in range(0, N - R + 1, R)]
run = best = 0
for m, vv in zip(mb, vb):
    run = run + 1 if (m < -55 and vv > -45) else 0; best = max(best, run)
out['music_every_0.5s'] = dict(min_dB=round(min(mb), 1), blocks_below_55=int(sum(m < -55 for m in mb)), longest_low_under_voice_s=best * 0.5, pass_=best * 0.5 < 1.0)
u4, _ = wavio.read(P + 'clean-music/units/u4-clean-bed.wav')
x = np.concatenate([u4[-4 * sr:], bed[:4 * sr]]); out['join_4_5_bed_dB_m4_p4'] = [round(db(x[i:i + R]), 1) for i in range(0, 8 * sr, R)]
out['join_5_6'] = 'seamless by plan (recording contiguous at sample %d); Unit 6 bed built in its upgrade; plan check min -49.6 dB (clean-music/logs/qa_joins.json)' % (plan['p_sample'] + N)
# loudness
r = sp.run(['ffmpeg', '-nostdin', '-i', W + 'work/audio/u5-v1-mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
tail = r[r.rfind('Summary:'):]
out['loudness'] = ' '.join(tail.split())
# clicks: biggest sample-to-sample jump in mix
d = np.abs(np.diff(mix, axis=0)).max(); out['max_sample_step'] = round(float(d), 4)
json.dump(out, open(W + 'deliver/QA-audio.json', 'w'), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
