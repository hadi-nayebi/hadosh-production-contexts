"""Unit 6 v1 audio QA. Run with ~/workspace/tools/audioenv/bin/python3 (or python3 with numpy)."""
import sys, os, json, subprocess as sp, numpy as np
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); W = P + 'unit6-ravi-v1/'
sys.path.insert(0, P + 'unit5-ravi-v1/scripts'); import wavio
bed, sr = wavio.read(P + 'clean-music/units/u6-clean-bed.wav')
v, _ = wavio.read(W + 'work/audio/u6-v1-voice.wav'); mix, _ = wavio.read(W + 'work/audio/u6-v1-mix-B.wav')
N = len(bed); out = {'samples': N, 'expected': 2346 * 1600, 'length_ok': N == 2346 * 1600 == len(v) == len(mix)}
out['mix_is_bed_plus_voice_maxerr'] = round(float(np.abs(mix - (bed + v)).max()), 9)
# mp4 audio track == mix-B (decode)
r = sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', W + 'deliver/Unit-06-Ravi-v1.mp4', '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'], capture_output=True).stdout
dm = np.frombuffer(r, '<f4').reshape(-1, 2); n = min(len(dm), N)
out['mp4_audio_samples'] = len(dm); out['mp4_vs_mixB_corr'] = round(float(np.corrcoef(dm[:n, 0], mix[:n, 0])[0, 1]), 5)
# voice identical to Cut 16 apart from the two pause edits
U0 = 13232 * 1600
c16, _ = wavio.read(P + 'cut16-build/work/film-voice.wav', U0, 2340 * 1600)
INS, INSN, CUT, CUTN = 620800, 27200, 2580800, 17600
a = np.abs(v[:INS] - c16[:INS]).max()
z = np.abs(v[INS:INS + INSN]).max()
b = np.abs(v[INS + INSN:CUT + INSN] - c16[INS:CUT]).max()
removed = c16[CUT:CUT + CUTN]; rem_db = 20 * np.log10(np.sqrt((removed ** 2).mean()) + 1e-12)
cc = np.abs(v[CUT + INSN:] - c16[CUT + CUTN:]).max()
out['voice'] = dict(before_insert_maxdiff=float(a), inserted_is_zero=float(z), middle_maxdiff=float(b), after_cut_maxdiff=float(cc), removed_rms_dB=round(float(rem_db), 1))
R = sr // 2
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
mb = [db(bed[i:i + R]) for i in range(0, N - R + 1, R)]; vb = [db(v[i:i + R]) for i in range(0, N - R + 1, R)]
run = best = 0
for mm, vv in zip(mb, vb):
    run = run + 1 if (mm < -55 and vv > -45) else 0; best = max(best, run)
out['music_every_0.5s'] = dict(values_dB=[round(x, 1) for x in mb], min_dB=round(min(mb), 1), blocks_below_55=int(sum(x < -55 for x in mb)),
                              longest_low_under_voice_s=best * 0.5, pass_=best * 0.5 < 1.0)
u5, _ = wavio.read(P + 'clean-music/units/u5-clean-bed.wav')
x = np.concatenate([u5[-4 * sr:], bed[:4 * sr]])
out['join_5_6_bed_dB_every_0.5s_from_-4s'] = [round(db(x[i:i + R]), 1) for i in range(0, 8 * sr, R)]
out['join_5_6_sample_step'] = round(float(np.abs(bed[0] - u5[-1]).max()), 5)
out['end'] = dict(last_sample_abs=float(np.abs(bed[-1]).max()), last_0p5s_dB=round(mb[-1], 1), last_2s_dB=[round(x, 1) for x in mb[-4:]])
rr = sp.run(['ffmpeg', '-nostdin', '-i', W + 'work/audio/u6-v1-mix-B.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
out['loudness_B'] = ' '.join(rr[rr.rfind('Summary:'):].split())
rr = sp.run(['ffmpeg', '-nostdin', '-i', W + 'work/audio/u6-v1-mix-A.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
out['loudness_A'] = ' '.join(rr[rr.rfind('Summary:'):].split())
out['max_sample_step_mix'] = round(float(np.abs(np.diff(mix, axis=0)).max()), 4)
out['max_sample_step_bed'] = round(float(np.abs(np.diff(bed, axis=0)).max()), 4)
json.dump(out, open(W + 'deliver/QA-audio.json', 'w'), indent=1, default=float)
o2 = dict(out); o2['music_every_0.5s'] = {k: v_ for k, v_ in out['music_every_0.5s'].items() if k != 'values_dB'}; print(json.dumps(o2, indent=1, default=float))
