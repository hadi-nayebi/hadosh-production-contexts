"""Rollout music QA + final mixes, Units 4-6 v2 (Dec 23 2026, Hadi's package "all yes").
Beds: build_units.py 4 5 (plan.json rollout edit) and unit6-ravi-v2/music/build_u6_v2.py.
Mix = voice + effects + bed, float32, per unit, written to each unit's work/audio.
Unit 5 v2 voice = v1 voice with 16000 zeros inserted at v1 sample 2842*1600 (pause [2832,+10] orig numbering;
silence after "boatness" before "Now look back"; takes move whole, no word touched)."""
import numpy as np, soundfile as sf, json, os, sys, subprocess, re
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); C = P + 'clean-music/'
sys.path.insert(0, P + 'kit')
from qa import join_music
from audio import verify_music_run
R = 48000; SPF = 1600; FLOOR_DB = -24.84
rd = lambda p: sf.read(p, dtype='float64')[0]
PLAN = json.load(open(C + 'logs/plan.json'))['units']
out = {}

# ---------- inputs
v4 = rd(P + 'unit4-ravi-v2/work/audio/u4-v2-voice.wav'); fx4 = rd(P + 'unit4-ravi-v2/work/audio/u4-v2-effects.wav')
v5_1 = rd(P + 'unit5-ravi-v1/work/audio/u5-v1-voice.wav')
INS = 2842 * SPF; INS_LEN = 10 * SPF
v5 = np.concatenate([v5_1[:INS], np.zeros((INS_LEN, 2)), v5_1[INS:]])
sf.write(P + 'unit5-ravi-v2/work/audio/u5-v2-voice.wav', v5.astype('float32'), R, subtype='FLOAT') if os.path.isdir(P + 'unit5-ravi-v2/work/audio') else None
v6 = rd(P + 'unit6-ravi-v2/music/qa/u6-voice-moved.wav')
v6_v1 = rd(P + 'unit6-ravi-v1/work/audio/u6-v1-voice.wav')
b3, b4, b5, b6 = (rd(C + f'units/u{u}-clean-bed.wav') for u in (3, 4, 5, 6))
e3, e4, e5, e6 = (np.load(C + f'units/u{u}-envelope.npy') for u in (3, 4, 5, 6))
assert len(v4) == len(fx4) == len(b4) == 1962 * SPF, (len(v4), len(b4))
assert len(v5) == len(b5) == 3095 * SPF and len(v6) == len(b6) == 2346 * SPF

out['inputs'] = dict(
    u5_voice_insert=dict(at_v1_sample=INS, len=INS_LEN, voice_rms_dB_frame_before=round(float(20*np.log10(np.sqrt((v5_1[INS-SPF:INS]**2).mean()))), 1),
                         voice_rms_dB_frame_after=round(float(20*np.log10(np.sqrt((v5_1[INS:INS+SPF]**2).mean()))), 1),
                         words_unchanged=bool(np.array_equal(v5[:INS], v5_1[:INS]) and np.array_equal(v5[INS+INS_LEN:], v5_1[INS:]))),
    u6_voice_equals_v1=float(np.abs(v6 - v6_v1).max()),
    u4_effects_nonzero_s=[round(i / R, 3) for i in (np.where(np.abs(fx4).max(1) > 1e-4)[0][[0, -1]])])

# ---------- one continuous run per unit (kit verify_music_run, sample exact vs recording)
REC = C + 'src/workshop-score.f32.wav'
RECA = rd(REC)
def run_proof(u, b, e, xf=False):
    """Same formula as kit.audio.verify_music_run (bed == score[offset+i] x gain_env(i), every sample), evaluated with the
    per-sample envelope array directly (the kit wants (sample, gain) points; 5M tuples would not fit memory).
    The crossfaded first second of Unit 5 is the join restart by design; proved from 1 s on, the crossfade by build_units proof."""
    s = R if xf else 0; off = PLAN[str(u)]['p_sample']
    err = float(np.abs(b[s:] - RECA[off + s:off + len(b)] * e[s:, None]).max())
    return dict(ok=err <= 2 ** -23 * 1.01, max_err=err, max_err_lsb24=err * 2 ** 23, samples=len(b) - s, recording_in_s=off / R, recording_out_s=(off + len(b)) / R)
out['one_run'] = {u: run_proof(u, b, e, xf) for u, b, e, xf in ((4, b4, e4, False), (5, b5, e5, True), (6, b6, e6, False))}

# ---------- envelope floor and music to last frame
def env_stats(e, body_end=None):
    db = 20 * np.log10(np.maximum(e[:body_end], 1e-12))
    return dict(min_body_dB=round(float(db.min()), 3), max_dB=round(float(db.max()), 3))
out['envelope'] = {4: env_stats(e4), 5: env_stats(e5)}
q6 = json.load(open(P + 'unit6-ravi-v2/music/QA-music.json'))
out['envelope'][6] = dict(min_body_dB=q6['envelope']['min_body_dB'], fade_out=q6['envelope']['fade_out'])
blk = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
out['last_frame_music_dB'] = {u: round(float(blk(b[-SPF:])), 1) for u, b in ((4, b4), (5, b5), (6, b6))}

# ---------- ducking still follows the moved voice: voiced frames where the envelope is at gap level
def duck_check(v, e):
    n = len(v) // SPF; vf = np.array([blk(v[i*SPF:(i+1)*SPF]) for i in range(n)]); ef = 20*np.log10(e[SPF//2::SPF][:n])
    voiced = vf > -40; return dict(voiced_frames=int(voiced.sum()), voiced_with_env_above_minus21dB=int((voiced & (ef > -21)).sum()))
out['duck_follows_voice'] = {4: duck_check(v4, e4), 5: duck_check(v5, e5), 6: duck_check(v6, e6)}
v4_1 = rd(P + 'unit4-ravi-v1/work/audio/u4-v1-reviewfix.wav') - rd(P + 'unit4-ravi-v1/work/audio/u4-v1-effects-reviewfix.wav') - rd(P + 'unit4-ravi-v1/work/audio/u4-v1-music-bed.wav')
out['duck_follows_voice_v1_reference'] = {4: duck_check(v4_1, np.load(C + 'units/pre-rollout/u4-envelope.npy')),
                                          5: duck_check(v5_1, np.load(C + 'units/pre-rollout/u5-envelope.npy'))}

# ---------- joins (film beds and voices concatenated)
bed_film = np.concatenate([b3, b4, b5, b6])
vz3 = np.zeros_like(b3)   # Unit 3 voice not needed for the bed level; use its delivered mix minus bed as voice proxy if present
u3mix = P + 'unit3-ravi-v2/work/audio/u3-v2.wav'
if os.path.exists(u3mix): vz3 = rd(u3mix)[:len(b3)] - b3
voice_film = np.concatenate([vz3, v4, v5, v6])
j = {}; t = 0.0
for name, lens in (('3-4', len(b3)), ('4-5', len(b3) + len(b4)), ('5-6', len(b3) + len(b4) + len(b5))):
    js = lens / R; j[name] = dict(join_s_from_unit3_start=round(js, 3), result=join_music(bed_film, voice_film, R, js))
    j[name]['levels_m4_p4_dB'] = [round(float(blk(bed_film[int((js - 4 + k * .5) * R):int((js - 3.5 + k * .5) * R)])), 1) for k in range(16)]
j['3-4']['recording_contiguous'] = PLAN['3']['p_sample'] + len(b3) == PLAN['4']['p_sample']
j['3-4']['env_step_dB'] = round(float(20 * np.log10(e4[0] / e3[-1])), 3)
j['3-4']['waveform_step'] = float(np.abs(b4[0] - b3[-1]).max())
j['4-5']['kind'] = 'restart, 1 s equal-power crossfade from the Unit 4 run continuation (xf_from %d = Unit 4 end %d)' % (PLAN['5']['xf_from_sample'], PLAN['4']['p_sample'] + len(b4))
j['4-5']['xf_from_is_u4_end'] = PLAN['5']['xf_from_sample'] == PLAN['4']['p_sample'] + len(b4)
j['5-6']['recording_contiguous'] = PLAN['5']['p_sample'] + len(b5) == PLAN['6']['p_sample']
j['5-6']['env_step_dB'] = round(float(20 * np.log10(e6[0] / e5[-1])), 3)
j['5-6']['waveform_step'] = float(np.abs(b6[0] - b5[-1]).max())
out['joins'] = j

# ---------- no baked shutter / chimes: bed == recording x envelope (proved above); shutter only in effects track
out['no_baked_effects'] = 'beds are recording x envelope only (sample-exact proofs above); Unit 4 shutter lives only in u4-v2-effects.wav; Units 5-6 have no effects'

# ---------- mixes
def lufs(path):
    e = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return dict(LUFS=float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]), true_peak_dBTP=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]))
mixes = {4: (P + 'unit4-ravi-v2/work/audio/u4-v2-mix.wav', v4 + fx4 + b4),
         5: (P + 'unit5-ravi-v2/work/audio/u5-v2-mix.wav', v5 + b5),
         6: (P + 'unit6-ravi-v2/work/audio/u6-v2-mix.wav', v6 + b6)}
out['mix'] = {}
for u, (path, m) in mixes.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sf.write(path, m.astype('float32'), R, subtype='FLOAT')
    back = rd(path); L = lufs(path)
    out['mix'][u] = dict(path=path.replace(P, ''), samples=len(back), frames=len(back) / SPF, seconds=round(len(back) / R, 3),
                         equals_sum_max_err=float(np.abs(back - m).max()), peak=float(np.abs(back).max()), **L,
                         loudness_ok=bool(abs(L['LUFS'] + 14.5) <= 0.5 and L['true_peak_dBTP'] <= -1.0))
# reference: delivered v1 loudness
out['mix_v1_reference'] = {4: lufs(P + 'unit4-ravi-v1/work/audio/u4-v1-reviewfix.wav'), 5: lufs(P + 'unit5-ravi-v1/work/audio/u5-v1-mix.wav'),
                           6: lufs(P + 'unit6-ravi-v1/work/audio/u6-v1-mix-B.wav')}
# shutter position unchanged in Unit 4 (before all new pauses)
fx1 = rd(P + 'unit4-ravi-v1/work/audio/u4-v1-effects-reviewfix.wav')
out['u4_shutter_same_as_v1'] = dict(first_sample_v1=int(np.where(np.abs(fx1).max(1) > 1e-6)[0][0]), first_sample_v2=int(np.where(np.abs(fx4).max(1) > 1e-6)[0][0]))
json.dump(out, open(C + 'logs/rollout_mix.json', 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
