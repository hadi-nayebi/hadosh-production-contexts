#!/usr/bin/env python3
"""REV-U5-AUDIO independent check (reviewer's own code; does not import the builder).
From PROJ: ~/workspace/tools/audioenv/bin/python3 work/rev-u5-audio/check_u5_audio.py [--plant NAME]
Judges the real files in unit5-build/audio against the v7A voice, the clean recording, retime.json and
the current Unit 4 run end. Prints one line per check, then PASS or FAIL (names)."""
import sys, json, os
import numpy as np, soundfile as sf

P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
SPF, R = 1600, 48000
LSB = 2.0 ** -23
A = P + 'unit5-build/audio/'
plant = sys.argv[sys.argv.index('--plant') + 1] if '--plant' in sys.argv else None


def rd(p):
    x, sr = sf.read(p, dtype='float64', always_2d=True)
    assert sr == R and x.shape[1] == 2, (p, sr, x.shape)
    return x


def db(x):
    return 10 * np.log10(np.mean(x ** 2) + 1e-20)


rt = json.load(open(P + 'work/u5-gen-inputs/retime.json'))
edits = sorted([tuple(e) for e in rt['edits']])
frames = rt['total_new']
src = rd(P + 'unit5-ravi-v2/work/audio/u5-v7A-voice.wav')
voice = rd(A + 'u5-gen-voice.wav')
bed = rd(A + 'u5-gen-music-bed.wav')
mix = rd(A + 'u5-gen.wav')
env = np.load(A + 'u5-gen-envelope.npy')
rec = rd(P + 'clean-music/src/workshop-score.f32.wav')
snd = json.load(open(A + 'sound.json'))['mix']
u4 = json.load(open(P + 'unit4-build/audio/u4-gen-retimed.json'))
plan = json.load(open(P + 'clean-music/logs/plan.json'))
p5 = int(plan['units']['5']['p_sample']); p4 = int(plan['units']['4']['p_sample'])
xf = p4 + int(u4['next_unit_offset'])

# ---------------- plants (known-bads), applied to in-memory copies of the real product
if plant == 'bed_splice':          # drop 0.1 s of music at 60 s (cut inside the unit)
    k = 60 * R; bed = np.concatenate([bed[:k], bed[k + 4800:], bed[-4800:]])
elif plant == 'bed_stretch':       # unseen shape: 0.05% time-stretch of the bed
    t = np.arange(len(bed)) * 1.0005; t = np.clip(t, 0, len(bed) - 1)
    bed = np.stack([np.interp(t, np.arange(len(bed)), bed[:, c]) for c in (0, 1)], 1)
elif plant == 'bed_loop':          # repeat 2 s of music at 80 s
    k = 80 * R; bed = np.concatenate([bed[:k], bed[k - 2 * R:k], bed[k:]])[:len(bed)]
elif plant == 'effect_in_bed':     # a 30 ms click/shutter baked into the bed at 50 s
    bed = bed.copy(); bed[50 * R:50 * R + 1440] += 0.3 * np.sin(np.arange(1440) / 3.0)[:, None]
elif plant == 'word_moved':        # one voiced stretch shifted 10 ms late
    voice = voice.copy(); k = 1200 * SPF; voice[k + 480:k + 480 + 8000] = voice[k:k + 8000].copy()
elif plant == 'loud_fill':         # a fill that is speech-loud (breaks silence)
    voice = voice.copy(); s = (60 + 0) * SPF; voice[s + 1000:s + 3000] += 0.2
elif plant == 'stale_u4':          # crossfade source from Unit 4's old 1962-frame end
    xf = p4 + 3139200
elif plant == 'mix_not_sum':
    mix = mix.copy(); mix[100 * R:100 * R + 10] += 0.01
elif plant == 'pause_over':        # unseen: an extra 0.5 s of silence inserted in a sentence gap (B052 area)
    k = 1100 * SPF; voice = np.concatenate([voice[:k], np.zeros((R // 2, 2)), voice[k:]])[:len(voice)]

bad = []


def check(name, ok, detail):
    print(('OK   ' if ok else 'FAIL ') + name + ' :: ' + detail)
    if not ok: bad.append(name)


N = frames * SPF
check('lengths', len(voice) == len(bed) == len(mix) == N == len(env),
      'voice %d bed %d mix %d env %d expect %d' % (len(voice), len(bed), len(mix), len(env), N))

# 1. voice-only retime: every v7A sample outside the inserts sits bit-identical at its shifted place
segs, prev, cum, err = [], 0, 0, 0.0
for at, d in edits:
    s = at * SPF
    seg_src = src[prev:s]; seg_gen = voice[prev + cum * SPF: s + cum * SPF]
    err = max(err, float(np.abs(seg_src - seg_gen).max()) if len(seg_gen) == len(seg_src) else 9)
    cum += d; prev = s
seg_src = src[prev:]; seg_gen = voice[prev + cum * SPF:prev + cum * SPF + len(seg_src)]
err = max(err, float(np.abs(seg_src - seg_gen).max()) if len(seg_gen) == len(seg_src) else 9)
check('voice_only_bit_identical', err == 0.0 and cum == frames - 3236, 'max |diff| %.3g over all v7A samples, +%d f' % (err, cum))

# 2. every insert is room tone inside its silence: fill RMS at or below the surrounding silence + 6 dB, peak < -40 dBFS
rows = {r.get('edit_at'): r for r in rt['pauses'] if r.get('edit_at') is not None}
cum, worst = 0, -999.0
for at, d in edits:
    s = (at + cum) * SPF; f = voice[s:s + d * SPF]
    r = rows[at]; sil = src[(r['first'] - 1) * SPF:r['last'] * SPF]
    rise = db(f) - db(sil); pk = 20 * np.log10(np.abs(f).max() + 1e-12)
    worst = max(worst, rise)
    if rise > 6 or pk > -40:
        bad.append('fill_f%d' % at); print('FAIL fill f%d rise %.1f dB peak %.1f dBFS' % (at, rise, pk))
    cum += d
check('fills_are_room_tone', not any(b.startswith('fill_') for b in bad), 'worst fill level vs its silence %+.1f dB' % worst)

# 3. pauses on the BUILT voice: re-measure each retime row's silence (frames under -45 dB, 1-frame blocks)
fl = np.array([db(voice[i * SPF:(i + 1) * SPF]) for i in range(frames)])
def newf(f): return f + sum(d for at, d in edits if at < f)
over, under = [], []
for r in rt['pauses']:
    if r['kind'] in ('head', 'tail') or r['verdict'] == 'n/a': continue
    a, z = newf(r['first']), newf(r['last']) + sum(d for at, d in edits if r['first'] <= at <= r['last'])
    # grow/shrink to the actual quiet run around the middle
    m = (a + z) // 2
    if fl[m - 1] > -45:
        under.append((r['before'], 0)); continue
    lo, hi = m, m
    while lo - 1 >= 1 and fl[lo - 2] <= -45: lo -= 1
    while hi + 1 <= frames and fl[hi] <= -45: hi += 1
    sec = (hi - lo + 1) / 30.0
    lo_b, hi_b = {'sentence': (0.7, 0.95), 'idea': (1.1, 1.5), 'section': (1.1, 1.5), 'rhetorical': (1.4, 1.8)}.get(r['kind'], (0.0, 99))
    kept = r.get('decision', '').startswith('keep') and r['verdict'] == 'OVER'
    if sec > hi_b + 0.1 and not kept: over.append((r['before'], round(sec, 2), r['kind']))
    if sec < lo_b - 0.1: under.append((r['before'], round(sec, 2), r['kind']))
check('pauses_in_bounds', not over and not under, 'over %s under %s' % (over[:5], under[:5]))

# 4. music: one continuous run of the recording, volume only; first 1 s = restart crossfade from the current Unit 4 end
run = rec[p5:p5 + N]
e_run = float(np.abs(bed[R:] - run[R:] * env[R:, None]).max())
check('music_one_run_volume_only', e_run <= 1.01 * LSB, 'bed vs rec[p5+n]*env[n] from 1 s: %.2f LSB24' % (e_run / LSB))
# crossfade: exact equal-power 1 s restart (independent restatement): bed[n] = env[n]*(rec[p5+n] sin + rec[xf+n] cos)
th = np.linspace(0, np.pi / 2, R, endpoint=False)
exp = run[:R] * (env[:R] * np.sin(th))[:, None] + rec[xf:xf + R] * (env[:R] * np.cos(th))[:, None]
res = float(np.abs(bed[:R] - exp).max())
check('restart_xfade_from_current_u4_end', res <= 20 * LSB, 'xfade residual %.2f LSB24 with source sample %d (Unit 4 %d f)' % (res / LSB, xf, u4['frames']))
# env is volume automation: no hard steps (> 1 dB within 1 ms)
envm = env if env.ndim == 1 else env.mean(1)
step = np.abs(np.diff(20 * np.log10(np.maximum(envm[::48], 1e-6))))
check('envelope_smooth', step.max() < 1.0, 'max env step per 1 ms %.3f dB; env range %.3f..%.3f' % (step.max(), envm.min(), envm.max()))
check('bed_end_extends_not_faded', db(bed[-R:]) > -50, 'last 1 s bed level %.1f dB' % db(bed[-R:]))

# 5. mix = voice + bed, no effects anywhere
e_mix = float(np.abs(mix - (voice + bed)).max())
check('mix_is_voice_plus_bed', e_mix <= 1.01 * LSB, 'max %.2f LSB24' % (e_mix / LSB))
check('no_effect_strips', snd.get('shutter') == [] and snd.get('pauses') == [], 'shutter %r pauses %r' % (snd.get('shutter'), snd.get('pauses')))

# 6. join: Unit 4 retimed end -> Unit 5 start, music continuity across the boundary (no gap, no click)
u4b = rd(P + 'unit4-build/audio/u4-gen-retimed-music-bed.wav'); u4m = rd(P + 'unit4-build/audio/u4-gen-retimed.wav')
jm = np.concatenate([u4m[-R:], mix[:R]]); jb = np.concatenate([u4b[-2 * R:], bed[:2 * R]])
step_j = float(np.abs(jm[R] - jm[R - 1]).max()); typ = float(np.percentile(np.abs(np.diff(jm[R - 4800:R + 4800], axis=0)), 99.9))
lv = [db(jb[i:i + R // 2]) for i in range(0, len(jb), R // 2)]
check('join_no_click', step_j <= 2 * typ + 1e-4, 'boundary step %.5f vs local p99.9 %.5f' % (step_j, typ))
check('join_music_no_drop', min(lv) > -55, 'bed 0.5 s levels across join min %.1f dB' % min(lv))
# Unit 4 continuation actually continues: Unit 4 bed's last sample run aligns with rec[xf - n]
# Unit 4 bed really ends at recording sample xf (so the restart continues Unit 4's own music): least squares gain on last 0.1 s
seg4 = u4b[-4800:].ravel(); ref4 = rec[xf - 4800:xf].ravel(); g4 = float(seg4 @ ref4 / (ref4 @ ref4 + 1e-20))
rel4 = float(np.abs(seg4 - g4 * ref4).max() / (np.abs(seg4).max() + 1e-12))
check('u4_bed_ends_at_xf', rel4 < 0.05, 'Unit 4 bed last 0.1 s vs rec[xf-4800:xf]: gain %.4f, rel residual %.4f' % (g4, rel4))

# 7. take flag
check('take_A_flagged_hadis_call', snd.get('line_take') == 'A' and "HADI'S CALL" in snd.get('line_take_flag', ''), snd.get('line_take_flag', '')[:60])

print('VERDICT', 'PASS' if not bad else 'FAIL ' + ','.join(bad), '(plant=%s)' % plant)
