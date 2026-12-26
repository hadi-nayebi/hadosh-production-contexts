"""Unit 6 . Ravi v2 rollout music bed (Option B, no chimes), Dec 23 2026 - v1 WM builder, in-point follows Unit 5 v2 end (+10 frames).
Bed = workshop-score recording, ONE continuous run starting exactly where Unit 5's bed stops (sample 7,785,864),
length 2346 frames x 1600 samples. Only volume changes: bed[n] = REC[p + n] * env[n].
Envelope = Unit 6's own fitted Cut 16 ducking (env_u6_knots.npy), mapped through the VOICE edit map (sample level),
raised so its under-voice level equals Units 3-5 (-24.84 dB), floored at -24.84 dB like Units 3-5, no fade-in,
and an authored raised-cosine fade-out from the onset of the final sentence to exact silence on the last sample.
Usage: python build_u6.py            (writes bed + envelope + QA json)
"""
import numpy as np, soundfile as sf, json, os, subprocess, sys
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); C = P + 'clean-music/'
W = P + 'unit6-ravi-v2/music/'; os.makedirs(W + 'qa', exist_ok=True)
R = 48000; SPF = 1600; K = 400; LEAD = 62 * SPF
REC, r = sf.read(C + 'src/workshop-score.f32.wav', dtype='float64'); assert r == R
PLAN = json.load(open(C + 'logs/plan.json'))
U5 = PLAN['units']['5']; U6 = PLAN['units']['6']
N_ORIG = 2340 * SPF
INS_AT, INS_LEN = 620800, 27200          # pause_365.json: voice silence inserted (hold F365 +17)
CUT_AT, CUT_LEN = 2580800, 17600         # pause_1613.json: voice room-tone removed (drop F1614-1624)
N = N_ORIG + INS_LEN - CUT_LEN; assert N == 2346 * SPF
P6 = U5['p_sample'] + 3095 * SPF; assert P6 == 7801864 == U6['p_sample']
FLOOR_DB = -24.84
VOICE_FILM0 = 13232 * SPF                # Unit 6 local sample 0 in Cut 16 film-voice.wav

def voice_map():
    """output sample -> original Unit 6 sample (-1 = inserted silence). Same map the voice uses."""
    o = np.concatenate([np.arange(0, INS_AT), -np.ones(INS_LEN, np.int64), np.arange(INS_AT, CUT_AT),
                        np.arange(CUT_AT + CUT_LEN, N_ORIG)]); assert len(o) == N; return o

def out_time(t_orig):
    s0 = t_orig * R; s = s0
    if s0 >= INS_AT: s += INS_LEN
    if s0 >= CUT_AT + CUT_LEN: s -= CUT_LEN
    return s / R

# ---- envelope
kn = np.load(C + 'units/env_u6_knots.npy'); kdb = 20 * np.log10(np.maximum(kn, 1e-12))
ref = {u: np.median((d := 20 * np.log10(np.maximum(np.load(C + f'units/env_u{u}_knots.npy'), 1e-12)))[(d > -27.5) & (d < -23)]) for u in (3, 4, 5)}
u6_duck = float(np.median(kdb[(kdb > -27.5) & (kdb < -23)]))
RAISE_DB = float(np.mean(list(ref.values()))) - u6_duck          # ~ +1.618 dB
m = voice_map(); src = np.where(m < 0, INS_AT, m)                   # inserted silence holds the value at the insert point
tau = LEAD + src.astype('float64')
raw = np.interp(tau, np.arange(len(kn)) * K, kn)                    # past the last knot np.interp holds the end (replaced by fade below)
env = raw * 10 ** (RAISE_DB / 20)
floor = 10 ** (FLOOR_DB / 20)
# final sentence "The direction we followed was its average." : clock.json t0('The')=74.86, t1('average.')=76.65 (orig local)
clock = json.load(open(P + 'unit6-ravi-v1/work/project/unit-06/clock.json'))
words = [w for b in clock for w in b['words']]
assert words[-1]['w'] == 'average.' and words[-7]['w'] == 'The'
FADE_START = int(round(out_time(words[-7]['t0']) * R))
LAST_WORD_END = out_time(words[-1]['t1'])
body = np.arange(N) < FADE_START
low = int(((env < floor) & body).sum())
# Ceiling = Units 3-5 gap level (-18.837 dB). Only one 0.18 s fit spike (out 55.53-55.71 s, up to -17.33 dB, 40 ms wide)
# goes above it; it is fitting noise at the end of a swell, not a mix move.
CEIL_DB = FLOOR_DB + 6.0 + 0.003; ceil = 10 ** (CEIL_DB / 20)
high = int(((env > ceil * 10 ** (0.01 / 20)) & body).sum())   # lowered by more than 0.01 dB
env[body] = np.clip(env[body], floor, ceil)
# Fade: from the level at FADE_START (the under-voice duck), raised-cosine amplitude 1 -> 0, exactly 0 at the last sample.
L = N - FADE_START; x = np.arange(L) / (L - 1)
g0 = env[FADE_START - 1]
env[FADE_START:] = g0 * 0.5 * (1 + np.cos(np.pi * x)); assert env[-1] == 0.0

def bed_ref(): return REC[P6:P6 + N] * env[:, None]

if __name__ == '__main__':
    assert P6 + N <= len(REC)
    b = bed_ref(); path = C + 'units/u6-clean-bed.wav'
    sf.write(path, b, R, subtype='PCM_24'); np.save(C + 'units/u6-envelope.npy', env)
    a, _ = sf.read(path, dtype='float64'); err = np.abs(a - b).max()
    # Unit 5 contiguity: its last sample is REC[P6-1] x env5[-1]
    b5, _ = sf.read(C + 'units/u5-clean-bed.wav', dtype='float64'); e5 = np.load(C + 'units/u5-envelope.npy')
    assert len(b5) == 3095 * SPF
    u5_tail_err = np.abs(b5[-R:] - REC[P6 - R:P6] * e5[-R:, None]).max()
    # moved voice (QA reference only)
    v, _ = sf.read(P + 'cut16-build/work/film-voice.wav', dtype='float64', start=VOICE_FILM0, frames=N_ORIG)
    assert len(v) == N_ORIG
    vm = np.concatenate([v[:INS_AT], np.zeros((INS_LEN, 2)), v[INS_AT:CUT_AT], v[CUT_AT + CUT_LEN:]])
    removed_peak = float(np.abs(v[CUT_AT:CUT_AT + CUT_LEN]).max())
    sf.write(W + 'qa/u6-voice-moved.wav', vm, R, subtype='FLOAT')
    mix = vm + b; sf.write(W + 'qa/u6-mix-preview.wav', mix, R, subtype='FLOAT')
    mix_err = float(np.abs(sf.read(W + 'qa/u6-mix-preview.wav', dtype='float64')[0] - (vm + a)).max())

    def blocks(x, hop=R // 2):
        n = len(x) // hop; y = x[:n * hop].reshape(n, hop, -1)
        return 10 * np.log10(np.maximum((y ** 2).mean(axis=(1, 2)), 1e-20))
    bd = blocks(a); vd = blocks(vm)
    voiced = vd > -45                                                  # block has speech
    fade_blk = np.arange(len(bd)) * 0.5 >= FADE_START / R - 0.5
    lowb = (bd < -55)
    runs = []; i = 0
    while i < len(lowb):
        if lowb[i]:
            j = i
            while j < len(lowb) and lowb[j]: j += 1
            runs.append(dict(start_s=i * 0.5, len_s=(j - i) * 0.5, min_dB=round(float(bd[i:j].min()), 1),
                             under_voice=bool(voiced[i:j].any()), in_fade_out=bool(fade_blk[i:j].all())))
            i = j
        else: i += 1
    flags = [r_ for r_ in runs if r_['len_s'] >= 1.0 and not r_['in_fade_out']]
    join = dict(u5_tail_dB=[round(float(x_), 1) for x_ in blocks(b5[-5 * R:])], u6_head_dB=[round(float(x_), 1) for x_ in bd[:10]],
                env_u5_last_dB=round(20 * np.log10(e5[-1]), 3), env_u6_first_dB=round(20 * np.log10(env[0]), 3),
                env_step_dB=round(20 * np.log10(env[0] / e5[-1]), 3),
                env_u5_last_0p5s_dB_minmax=[round(20 * np.log10(e5[-R // 2:].min()), 3), round(20 * np.log10(e5[-R // 2:].max()), 3)],
                env_u6_first_0p5s_dB_minmax=[round(20 * np.log10(env[:R // 2].min()), 3), round(20 * np.log10(env[:R // 2].max()), 3)],
                recording_contiguous=dict(u5_ends_before_sample=U5['p_sample'] + len(b5), u6_starts_at_sample=P6),
                u5_tail_matches_formula_lsb24=round(float(u5_tail_err * 2 ** 23), 3),
                waveform_step_at_join=float(np.abs(a[0] - b5[-1]).max()),
                typical_step_last_1s_u5=float(np.percentile(np.abs(np.diff(b5[-R:], axis=0)).max(axis=1), 99.9)))
    def lufs(path):
        o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        s = o[o.rfind('Summary:'):]; I = float(s.split('I:')[1].split('LUFS')[0]); TP = float(s.split('Peak:')[1].split('dBFS')[0])
        return dict(integrated_LUFS=I, true_peak_dBFS=TP)
    edb = 20 * np.log10(np.maximum(env, 1e-12))
    qa = dict(
        bed=dict(path='clean-music/units/u6-clean-bed.wav', samples=len(a), frames=len(a) / SPF, seconds=len(a) / R,
                 recording_in_sample=P6, recording_in_s=P6 / R, recording_out_s=(P6 + N) / R, peak=float(np.abs(a).max())),
        sample_exact=dict(compare='bed == recording[7801864 + n] x env[n], every sample, both channels', max_err=float(err),
                          max_err_lsb24=float(err * 2 ** 23), pass_=bool(err <= 2 ** -23 * 1.01)),
        envelope=dict(source='env_u6_knots.npy (Cut 16 u6-score fit) at tau = 62*1600 + voice-mapped original sample',
                      raise_dB=round(RAISE_DB, 4), u6_duck_before_dB=round(u6_duck, 3), units345_duck_dB={k_: round(v_, 4) for k_, v_ in ref.items()},
                      floor_dB=FLOOR_DB, seconds_raised_to_floor=round(low / R, 3), ceiling_dB=CEIL_DB, seconds_lowered_to_ceiling=round(high / R, 3),
                      under_voice_median_dB=round(float(np.median(edb[:FADE_START][(edb[:FADE_START] < -23)])), 3),
                      gap_median_dB=round(float(np.median(edb[:FADE_START][(edb[:FADE_START] > -21) & (edb[:FADE_START] < -17)])), 3),
                      max_dB=round(float(edb.max()), 3), min_body_dB=round(float(edb[:FADE_START].min()), 3),
                      pause_365='voice silence 27200 samples at out 620800: envelope held at its value there (%.2f dB)' % edb[INS_AT],
                      pause_1613='17600 samples removed at out 2580800 (+27200 offset in orig map): envelope skips them with the voice',
                      fade_out=dict(start_sample=FADE_START, start_s=FADE_START / R, length_s=L / R, shape='raised cosine amplitude 1->0',
                                    starts_at='onset of final sentence "The direction we followed was its average."',
                                    last_word_end_s=round(LAST_WORD_END, 3), level_at_last_word_end_dB=round(float(edb[int(LAST_WORD_END * R)]), 2),
                                    last_sample_gain=float(env[-1]), last_frame_first_sample_dB=round(float(edb[N - SPF]), 1))),
        join_5_6=join,
        levels_every_0p5s=dict(min_dB_body=round(float(bd[~fade_blk].min()), 1), blocks_below_55_body=int((lowb & ~fade_blk).sum()),
                               low_runs=runs, flags_ge_1s_below_55=flags, pass_=not flags,
                               all_blocks_dB=[round(float(x_), 1) for x_ in bd]),
        chimes='absent by construction: bed is recording x envelope only (chimes were added tones in u6-score.wav)',
        voice=dict(source='cut16-build/work/film-voice.wav from film sample %d' % VOICE_FILM0, inserted_zeros=[INS_AT, INS_LEN],
                   removed=[CUT_AT + INS_LEN, CUT_LEN], removed_segment_peak_dBFS=round(20 * np.log10(removed_peak), 1),
                   path='unit6-ravi-v2/music/qa/u6-voice-moved.wav'),
        mix_is_voice_plus_bed_max_err=mix_err,
        loudness_mix=lufs(W + 'qa/u6-mix-preview.wav'), loudness_bed=lufs(path), loudness_voice=lufs(W + 'qa/u6-voice-moved.wav'))
    json.dump(qa, open(W + 'QA-music.json', 'w'), indent=1)
    s = dict(qa); s['levels_every_0p5s'] = {k_: v_ for k_, v_ in qa['levels_every_0p5s'].items() if k_ != 'all_blocks_dB'}
    print(json.dumps(s, indent=1))
