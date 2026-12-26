"""Proof for kit.audio.author_envelope (Units 7-14 envelope authoring, TAIL-PLAN.md):
rebuild Unit 5's music bed from its voice stem alone and compare with the shipped bed
(clean-music/units/u5-clean-bed.wav, whose envelope was inherited from the fitted Cut 16
curve). Read-only: writes only logs/author_envelope_u5.json. No unit file is changed.
Run: ~/workspace/tools/audioenv/bin/python3 clean-music/author_envelope_proof.py"""
import numpy as np, soundfile as sf, json, os, sys
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); C = P + 'clean-music/'
sys.path.insert(0, P + 'kit'); import audio as A
R = 48000
plan = json.load(open(C + 'logs/plan.json'))['units']['5']
voice, r = sf.read(P + 'unit5-ravi-v1/work/audio/u5-v1-voice.wav', dtype='float64'); assert r == R
shipped_env = np.load(C + 'units/u5-envelope.npy')
authored = A.author_envelope(voice)
assert len(authored) == len(shipped_env) == plan['frames'] * 1600
adb, sdb = 20 * np.log10(authored), 20 * np.log10(shipped_env)
diff = np.abs(adb - sdb)
# beds: same recording span and same 1 s restart crossfade as build_units.bed()
rec, r = sf.read(C + 'src/workshop-score.f32.wav', dtype='float64'); assert r == R
def bed(env):
    p, xf, n = plan['p_sample'], plan['xf_from_sample'], len(env)
    b = rec[p:p + n] * env[:, None]
    th = np.linspace(0, np.pi / 2, R, endpoint=False)
    b[:R] = rec[p:p + R] * (env[:R] * np.sin(th))[:, None] + rec[xf:xf + R] * (env[:R] * np.cos(th))[:, None]
    return b
shipped_bed, r = sf.read(C + 'units/u5-clean-bed.wav', dtype='float64')
proof_shipped = float(np.abs(bed(shipped_env) - shipped_bed).max())
authored_bed = bed(authored)
bed_diff = np.abs(authored_bed - shipped_bed)
# why they differ: shipped bumps vs voice gaps (10 ms blocks, -45 dBFS RMS, 0.3 s hangover)
v = voice.mean(1); B = 480; nb = len(v) // B
rms = np.sqrt((v[:nb * B].reshape(nb, B) ** 2).mean(1)); act = 20 * np.log10(rms + 1e-12) > -45
a = act.copy(); i = 0
while i < nb:
    if not a[i]:
        j = i
        while j < nb and not a[j]: j += 1
        if j - i < 30: a[i:j] = True
        i = j
    else: i += 1
sdb_b = sdb[:nb * B].reshape(nb, B).mean(1)
long_gaps = []; i = 0
while i < nb:
    if not a[i]:
        j = i
        while j < nb and not a[j]: j += 1
        if (j - i) / 100 >= 1.0: long_gaps.append((round(i / 100, 2), round(j / 100, 2),
                                                   round(float(sdb_b[i:j].max()), 2)))
        i = j
    else: i += 1
out = dict(
    unit=5, frames=plan['frames'], samples=len(authored),
    shipped_bed_reproduced_max_err=proof_shipped, shipped_bed_reproduced_lsb24=proof_shipped * 2 ** 23,
    envelope_db_diff=dict(mean=round(float(diff.mean()), 3), median=round(float(np.median(diff)), 3),
                          p95=round(float(np.percentile(diff, 95)), 3), max=round(float(diff.max()), 3),
                          frac_within_0p1db=round(float((diff < 0.1).mean()), 3)),
    floor_frac=dict(authored=round(float((adb < A.DUCK_DB + 0.04).mean()), 3),
                    shipped=round(float((sdb < A.DUCK_DB + 0.04).mean()), 3)),
    gap_frac=dict(authored=round(float((adb > A.GAP_DB - 0.16).mean()), 3),
                  shipped=round(float((sdb > A.GAP_DB - 0.16).mean()), 3)),
    bed_diff=dict(max=round(float(bed_diff.max()), 5),
                  rms_dbfs=round(float(20 * np.log10(np.sqrt((bed_diff ** 2).mean()))), 2),
                  shipped_rms_dbfs=round(float(20 * np.log10(np.sqrt((shipped_bed ** 2).mean()))), 2)),
    shipped_bump_time_during_voice_frac=round(float(a[sdb_b > -23].mean()), 3) if (sdb_b > -23).any() else None,
    voice_gaps_over_1s_start_end_shipped_max_db=long_gaps,
    explanation=('Shipped Unit 5 envelope is the fitted Cut 16 curve: sparse manual bumps, not '
                 'voice-driven -- most bump time sits under speech and several >1 s voice gaps '
                 'stay at the duck floor (see long_gaps). author_envelope follows TAIL-PLAN: '
                 'duck under voice, rise at the measured +10 dB/s only in gaps >= 1 s, fall '
                 '~150 dB/s pre-rolled to the voice return. Levels, ramp rates and floor '
                 'fraction match Units 3-5; bump placement deliberately differs.'))
json.dump(out, open(C + 'logs/author_envelope_u5.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
