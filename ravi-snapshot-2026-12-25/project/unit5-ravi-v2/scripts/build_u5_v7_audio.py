"""Unit 5 v7 audio (Dec 24 2026): voice + music bed + mix for the 3330-frame picture. Audio only, no Blender.

Voice: u5-v2-voice.wav with five room-tone fills inserted (v2 timeline frames, 1-based, 30 fps, 1600 samples/frame).
  Insert (P, +d) follows the pause convention of kit/retime_scene.py and clean-music/build_units.py: frame P is held,
  so the fill starts at sample P*1600 (end of frame P) and old frame P+1 lands at new frame P+1+cum.
  Every source sample is kept bit-identical, only shifted: out = src[:s1] + fill1 + src[s1:s2] + fill2 + ...
  Each fill is the voice track's own room tone: tiles of a quiet stretch inside the same silence, joined with
  equal-power crossfades; the fill begins by crossfading out of the natural continuation src[s:] and ends by
  crossfading into the material just before s (src[s-X:s]), so both edges are waveform-continuous (no clicks).
Music: clean-music/build_units.py method unchanged (one continuous run of workshop-score from p_sample 2849864 =
  59.372 s, Cut 16 envelope re-timed with the pause map, floor -24.84 dB, 1 s equal-power restart crossfade from the
  Unit 4 run end 11713935). The five inserts are added to Unit 5's pause list in orig-frame numbering, so the duck
  envelope holds through each new silence exactly like items 21/27 did. plan.json and the v2 bed are NOT modified.
Mix = voice + bed (float32), as in clean-music/rollout_mix.py (no gain stage).
Outputs (new names only): work/audio/u5-v7-voice.wav, u5-v7-bed.wav, u5-v7-envelope.npy, u5-v7-mix.wav, u5-v7-audio.json
"""
import numpy as np, soundfile as sf, json, os, sys, subprocess, re
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); C = P + 'clean-music/'
A = P + 'unit5-ravi-v2/work/audio/'
sys.path.insert(0, C)
import build_units as bu                        # same envelope / bed functions as the v2 bed (read-only use)
R = 48000; SPF = 1600; XF_RT = 960              # 20 ms equal-power crossfades inside the room-tone fills
rd = lambda p: sf.read(p, dtype='float64')[0]
blk = lambda x: float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12))

# (v2 frame P, +frames, silence window first..last frame) from the brief
INSERTS = [(1610, 105, 1594, 1644), (1704, 60, 1698, 1710), (1772, 20, 1766, 1780), (1980, 20, 1966, 1990), (2944, 30, 2938, 2950)]
OUT = {}

def no_overwrite(path):
    assert not os.path.exists(path) or os.environ.get('U5V7_REBUILD') == '1', f'refusing to overwrite {path} (set U5V7_REBUILD=1 to rebuild v7 files)'

# ---------------- voice
src = rd(A + 'u5-v2-voice.wav'); assert len(src) == 3095 * SPF
ep = lambda n: (np.sin(np.linspace(0, np.pi / 2, n, endpoint=False)), np.cos(np.linspace(0, np.pi / 2, n, endpoint=False)))

def quiet_tile(a, z, s):
    """Steady room tone inside silence frames a..z: frames within 4 dB of the quietest frame in the window (so word
    tails and breaths are excluded); the longest such run (tie: nearest the insert), capped at 12 frames around its
    middle, at least 4 frames. Lies wholly inside the silence."""
    fl = {f: blk(src[(f - 1) * SPF:f * SPF]) for f in range(a, z + 1)}; fmin = min(fl.values())
    runs = []; f = a
    while f <= z:
        if fl[f] <= fmin + 4:
            g = f
            while g + 1 <= z and fl[g + 1] <= fmin + 4: g += 1
            runs.append((f, g)); f = g + 1
        else: f += 1
    p = s // SPF; f0, f1 = max(runs, key=lambda r: (r[1] - r[0], -abs((r[0] + r[1]) / 2 - p)))
    assert f1 - f0 + 1 >= 4, (a, z, runs)
    L = min(12, f1 - f0 + 1); f0 = f0 + (f1 - f0 + 1 - L) // 2
    return src[(f0 - 1) * SPF:(f0 - 1 + L) * SPF], dict(tile_frames=[f0, f0 + L - 1], window_floor_dB=round(fmin, 1),
                                                         tile_max_frame_dB=round(max(fl[x] for x in range(f0, f0 + L)), 1))

def room_tone_fill(s, n, tile):
    fin, fout = ep(XF_RT)
    # tone bed of length n: tiles chained with equal-power crossfades
    T = len(tile); step = T - XF_RT; tone = np.zeros((n + T, 2)); pos = 0; k = 0
    while pos < n:
        t = tile.copy() if k % 2 == 0 else tile[::-1].copy()     # alternate direction: fewer audible repeats
        if pos > 0: t[:XF_RT] *= fin[:, None]
        t[-XF_RT:] *= fout[:, None]
        tone[pos:pos + T] += t; pos += step; k += 1
    tone = tone[:n]
    # first tile has no fade-in and is overwritten by the head crossfade anyway
    fill = tone.copy()
    fill[:XF_RT] = src[s:s + XF_RT] * fout[:, None] + tone[:XF_RT] * fin[:, None]          # continue src, fade into tone
    fill[-XF_RT:] = tone[-XF_RT:] * fout[:, None] + src[s - XF_RT:s] * fin[:, None]        # fade into pre-cut material
    return fill

parts = []; prev = 0; cum = 0; fills = []
for p, d, a, z in INSERTS:
    s = p * SPF; assert a <= p <= z
    tile, tinfo = quiet_tile(a, z, s); f = room_tone_fill(s, d * SPF, tile)
    parts += [src[prev:s], f]; prev = s; cum += d
    edge = lambda x, y: float(np.abs(x - y).max())
    fills.append(dict(v2_frame=p, plus_frames=d, cum_frames=cum, insert_at_v2_sample=s, new_sample_of_fill=s + (cum - d) * SPF,
                      fill_samples=d * SPF, silence_window=[a, z], **tinfo,
                      level_dB_frame_before=round(blk(src[s - SPF:s]), 1), level_dB_frame_after=round(blk(src[s:s + SPF]), 1),
                      fill_level_dB=round(blk(f), 1), fill_peak=float(np.abs(f).max()),
                      edge_step_in=edge(f[0], src[s - 1]), edge_step_out=edge(src[s], f[-1]),
                      local_sample_step_rms_src=float(np.sqrt((np.diff(src[s - SPF:s + SPF], axis=0) ** 2).mean()))))
parts.append(src[prev:]); voice = np.concatenate(parts)
assert len(voice) == 3330 * SPF, len(voice)
OUT['voice_fills'] = fills

# shift proof: every source segment between cuts equals the source sample-for-sample at its new place
cuts = [0] + [p * SPF for p, *_ in INSERTS] + [len(src)]; offs = np.cumsum([0] + [d for _, d, *_ in INSERTS]) * SPF
segs = []
for i in range(len(cuts) - 1):
    a, b = cuts[i], cuts[i + 1]; o = int(offs[i])
    segs.append(dict(v2_samples=[a, b], new_samples=[a + o, b + o], shift_frames=o // SPF, shift_samples=o,
                     bit_identical=bool(np.array_equal(voice[a + o:b + o], src[a:b]))))
OUT['segment_shift_proof'] = segs
# word blocks: voiced runs (frame level > -40 dB) in the source, mapped and compared one by one
fl = np.array([blk(src[i * SPF:(i + 1) * SPF]) for i in range(3095)]); vo = fl > -40
blocks = []; i = 0
while i < 3095:
    if vo[i]:
        j = i
        while j < 3095 and vo[j]: j += 1
        a, b = i * SPF, j * SPF; k = max(n for n in range(len(cuts) - 1) if cuts[n] <= a); o = int(offs[k])
        assert b <= cuts[k + 1], 'word block crosses a cut'
        blocks.append(dict(v2_frames=[i + 1, j], new_frames=[i + 1 + o // SPF, j + o // SPF], shift_frames=o // SPF,
                           identical=bool(np.array_equal(voice[a + o:b + o], src[a:b]))))
        i = j
    else: i += 1
OUT['word_blocks'] = dict(count=len(blocks), all_identical=all(b['identical'] for b in blocks), blocks=blocks)
vp = A + 'u5-v7-voice.wav'; no_overwrite(vp); sf.write(vp, voice.astype('float32'), R, subtype='FLOAT')
assert np.array_equal(rd(vp), voice.astype('float32').astype('float64'))

# ---------------- music bed (build_units method, pause list extended)
c = bu.PLAN['units']['5']
order_v2 = bu.order_from_pauses(c['orig_frames'], c['pauses']); assert len(order_v2) == 3095
new_p = [[int(order_v2[p - 1]), d] for p, d, *_ in INSERTS]
for (p, d, *_), (op, _) in zip(INSERTS, new_p): assert order_v2[p] == op + 1, 'insert frame is not a plain frame'
pauses7 = c['pauses'] + new_p
env, order, einfo = bu.unit_env(5, c['orig_frames'], pauses7); assert len(order) == 3330
# envelope of v2 must be reproduced exactly outside the inserts (proves the same automation, only shifted)
env_v2 = np.load(C + 'units/u5-envelope.npy'); eparts = []; prev = 0
for (p, d, *_) in INSERTS:
    s = p * SPF; eparts += [env_v2[prev:s], np.full(d * SPF, np.nan)]; prev = s
eparts.append(env_v2[prev:]); ev2s = np.concatenate(eparts); m = ~np.isnan(ev2s)
held = []
for (p, d, *_), k in zip(INSERTS, np.cumsum([d for _, d, *_ in INSERTS])):
    s0 = (p + k - d) * SPF; held.append(dict(v2_frame=p, env_dB_through_fill=[round(20 * np.log10(env[s0:s0 + d * SPF].min()), 2), round(20 * np.log10(env[s0:s0 + d * SPF].max()), 2)]))
OUT['envelope'] = dict(pauses_v7_orig_numbering=pauses7, new_pauses=new_p, env_equals_v2_shifted_max_err=float(np.abs(env[m] - ev2s[m]).max()),
                       held_through_fills=held, **einfo, min_dB=round(20 * np.log10(env.min()), 3))
p5, xf = c['p_sample'], c['xf_from_sample']
b = bu.bed(p5, env, xf); bp = A + 'u5-v7-bed.wav'; no_overwrite(bp); sf.write(bp, b, R, subtype='PCM_24')
np.save(A + 'u5-v7-envelope.npy', env)
bed = rd(bp)
err = float(np.abs(bed[R:] - bu.REC[p5 + R:p5 + len(bed)] * env[R:, None]).max())
bed_v2 = rd(C + 'units/u5-clean-bed.wav'); s1 = INSERTS[0][0] * SPF
OUT['music'] = dict(recording='clean-music/src/workshop-score.f32.wav', recording_len_s=round(len(bu.REC) / R, 3),
                    in_sample=p5, in_s=round(p5 / R, 3), out_sample=p5 + len(bed), out_s=round((p5 + len(bed)) / R, 3),
                    one_run_from_1s_max_err=err, one_run_from_1s_lsb24=err * 2 ** 23, one_run_ok=err <= 2 ** -23 * 1.01,
                    crossfade_from_sample=xf, crossfade_equals_v2=bool(np.array_equal(bed[:R], bed_v2[:R])),
                    bed_identical_to_v2_before_first_insert=bool(np.array_equal(bed[:s1], bed_v2[:s1])),
                    last_frame_music_dB=round(blk(bed[-SPF:]), 1),
                    unit6_in_sample_new=p5 + len(bed), unit6_in_sample_old=c['p_sample'] + 3095 * SPF,
                    unit6_in_delta_samples=p5 + len(bed) - (c['p_sample'] + 3095 * SPF),
                    unit6_frames=2346, unit6_run_end_sample=p5 + len(bed) + 2346 * SPF,
                    unit6_run_end_s=round((p5 + len(bed) + 2346 * SPF) / R, 3),
                    unit6_margin_to_recording_end_s=round((len(bu.REC) - (p5 + len(bed) + 2346 * SPF)) / R, 3))
assert OUT['music']['unit6_in_sample_old'] == bu.PLAN['units']['6']['p_sample']

def duck_check(v, e):
    n = len(v) // SPF; vf = np.array([blk(v[i*SPF:(i+1)*SPF]) for i in range(n)]); ef = 20*np.log10(e[SPF//2::SPF][:n])
    voiced = vf > -40; return dict(voiced_frames=int(voiced.sum()), voiced_with_env_above_minus21dB=int((voiced & (ef > -21)).sum()))
OUT['duck_follows_voice'] = dict(v7=duck_check(voice, env), v2=duck_check(src, env_v2))

# ---------------- mix
def lufs(path):
    e = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return dict(LUFS=float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]), true_peak_dBTP=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]))
mix = voice + bed; mp = A + 'u5-v7-mix.wav'; no_overwrite(mp); sf.write(mp, mix.astype('float32'), R, subtype='FLOAT')
back = rd(mp)
OUT['mix'] = dict(path='unit5-ravi-v2/work/audio/u5-v7-mix.wav', samples=len(back), frames=len(back) / SPF, seconds=len(back) / R,
                  equals_voice_plus_bed_max_err=float(np.abs(back - mix).max()), **lufs(mp))
OUT['mix_v2'] = dict(samples=sf.info(A + 'u5-v2-mix.wav').frames, **lufs(A + 'u5-v2-mix.wav'))
OUT['mix']['loudness_ok'] = bool(abs(OUT['mix']['LUFS'] + 14.5) <= 0.5 and OUT['mix']['true_peak_dBTP'] <= -1.0)
OUT['durations'] = dict(voice_samples=len(voice), bed_samples=len(bed), mix_samples=len(back), frames=len(back) / SPF, seconds=len(back) / R)
json.dump(OUT, open(A + 'u5-v7-audio.json', 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print(json.dumps({k: v for k, v in OUT.items() if k != 'word_blocks'}, indent=1, default=str))
print('word blocks', OUT['word_blocks']['count'], 'all identical', OUT['word_blocks']['all_identical'])
