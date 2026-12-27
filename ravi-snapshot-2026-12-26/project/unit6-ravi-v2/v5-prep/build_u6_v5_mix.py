"""Unit 6 v5 mix (J52 prep for J08): voice unchanged, music in-point shifted +4.7 s.

Unit 5 v7 is 3236 frames (was 3095): +141 frames = +4.7 s. The bed is the SAME
one continuous clean recording run, starting exactly where Unit 5 v7's bed stops:
  P6 = U5 p_sample + 3236*1600 = 8027464  (was 7801864 at 3095 frames)
Only volume changes: bed[n] = REC[P6+n] * env[n], env = Unit 6's existing fitted
ducking envelope (clean-music/units/u6-envelope.npy), unchanged. No cut/loop/
crossfade inside the unit; the 5->6 join is seamless by construction (recording
contiguity asserted against Unit 5's bed tail formula).
Voice: unit6-ravi-v2/music/qa/u6-voice-moved.wav, bit-identical narration.
Loudness: measured with ffmpeg ebur128; single gain to v4b's -14.76 LUFS only if
off by >0.5 LU, capped so true peak stays <= -1 dBTP.
Usage: ~/workspace/tools/audioenv/bin/python build_u6_v5_mix.py [--dry-run]
Writes v5-prep/u6-v5-bed.wav, u6-v5-mix.wav, u6-v5-mix-QA.json. Refuses overwrite
without --force.
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf

P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
C, PREP = P + 'clean-music/', P + 'unit6-ravi-v2/v5-prep/'
R, SPF, FRAMES = 48000, 1600, 2346
N = FRAMES * SPF
U5_FRAMES_V7, U5_FRAMES_OLD = 3236, 3095
PLAN = json.load(open(C + 'logs/plan.json'))
P6_OLD = PLAN['units']['5']['p_sample'] + U5_FRAMES_OLD * SPF
P6 = PLAN['units']['5']['p_sample'] + U5_FRAMES_V7 * SPF
assert P6_OLD == 7801864 and P6 - P6_OLD == 141 * SPF == 225600  # +4.7 s
TARGET_LUFS = -14.76  # Unit 6 v4b delivered loudness

def lufs(path):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path,
                        '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    s = o[o.rfind('Summary:'):]
    return (float(s.split('I:')[1].split('LUFS')[0]),
            float(s.split('Peak:')[1].split('dBFS')[0]))

def main():
    dry = '--dry-run' in sys.argv
    force = '--force' in sys.argv
    outs = [PREP + f for f in ('u6-v5-bed.wav', 'u6-v5-mix.wav')]
    if not dry and not force and any(os.path.exists(o) for o in outs):
        raise SystemExit('refusing overwrite (use --force): ' + ', '.join(outs))
    rec, r = sf.read(C + 'src/workshop-score.f32.wav', dtype='float64')
    assert r == R and P6 + N <= len(rec), (P6, N, len(rec))
    env = np.load(C + 'units/u6-envelope.npy'); assert len(env) == N
    voice, r = sf.read(P + 'unit6-ravi-v2/music/qa/u6-voice-moved.wav', dtype='float64')
    assert r == R and len(voice) == N
    bed = rec[P6:P6 + N] * env[:, None]
    mix = voice + bed
    qa = dict(frames=FRAMES, samples=N, u5_frames=U5_FRAMES_V7,
              music_in_sample=P6, music_in_s=P6 / R, shift_s=(P6 - P6_OLD) / R,
              recording_end_margin_s=(len(rec) - (P6 + N)) / R,
              bed_peak=float(np.abs(bed).max()), mix_peak=float(np.abs(mix).max()),
              env_first_dB=round(float(20 * np.log10(env[0])), 3),
              env_last=float(env[-1]))
    if dry:
        print(json.dumps(qa, indent=1)); print('DRY RUN ok: inputs valid, nothing written')
        return
    sf.write(outs[0], bed, R, subtype='PCM_24')
    sf.write(outs[1], mix, R, subtype='FLOAT')
    # sample-exact bed check + loudness match
    a, _ = sf.read(outs[0], dtype='float64')
    qa['bed_max_err_lsb24'] = float(np.abs(a - bed).max() * 2 ** 23)
    i0, tp0 = lufs(outs[1]); qa['loudness_before'] = dict(LUFS=i0, true_peak_dBTP=tp0)
    gain_db = 0.0
    if abs(i0 - TARGET_LUFS) > 0.5:
        gain_db = min(TARGET_LUFS - i0, -1.0 - tp0)
        sf.write(outs[1], mix * 10 ** (gain_db / 20), R, subtype='FLOAT')
    qa['gain_dB'] = round(gain_db, 3)
    i1, tp1 = lufs(outs[1]); qa['loudness_after'] = dict(LUFS=i1, true_peak_dBTP=tp1)
    json.dump(qa, open(PREP + 'u6-v5-mix-QA.json', 'w'), indent=1)
    print(json.dumps(qa, indent=1))

if __name__ == '__main__':
    main()
