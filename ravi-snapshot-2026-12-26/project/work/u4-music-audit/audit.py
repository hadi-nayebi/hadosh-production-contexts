#!/usr/bin/env python3
"""U4-MUSIC-AUDIT: Unit 4 music bed vs the clean recording.

Method: every 0.5 s segment of a bed is fitted as gain(t) x recording at the
expected contiguous offset, gain re-fitted every 400 samples (volume may
change; nothing else may). Residual RMS above -65 dBFS in a segment means
something besides the recording at that offset is present: a baked effect,
a splice, a loop or a cut. Clean beds measure <= -76 dB (24-bit quantisation
plus gain-knot error); the old Unit 6 chimes measure -51.7 dB and the old
Unit 4 baked shutter -40.3 dB, so -65 sits between with >10 dB margin both
ways. Level rule (clean-music PLAN): no stretch of 1 s or more below -55 dB.
"""
import csv, json, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[2]
SR = 48000
BLOCK = 24000          # 0.5 s segment
KNOT = 400             # gain re-fit interval, samples
RESID_FLAG_DB = -65.0
LOW_DB = -55.0

REC = ROOT / 'clean-music/src/workshop-score.f32.wav'
U3_BED, U3_P = ROOT / 'clean-music/units/u3-clean-bed.wav', 2040335
U4_BED, U4_P = ROOT / 'clean-music/units/u4-clean-bed.wav', 8574735
U5_BED, U5_P = ROOT / 'clean-music/units/u5-clean-bed.wav', 2849864
U4_FRAMES = 1962

# Exact-name file census: role each candidate file plays for the GEN build.
FILE_ROLES = {
    'clean-music/units/u4-clean-bed.wav': ('GEN-MUSIC', 'one continuous run, 1962 f'),
    'unit4-ravi-v2/work/audio/u4-v2-effects.wav': ('GEN-EFFECTS', 'shutter separate track'),
    'clean-music/units/u3-clean-bed.wav': ('REFERENCE', 'locked Unit 3 clean run'),
    'clean-music/units/u5-clean-bed.wav': ('JOIN', 'Unit 5 bed, restart crossfade in first second'),
    'clean-music/units/u6-clean-bed.wav': ('OTHER-UNIT', 'not Unit 4 input'),
    'clean-music/u4-clean-part.wav': ('DO-NOT-USE', 'pre-rollout length, superseded'),
    'clean-music/u4-score-clean-candidate.wav': ('DO-NOT-USE', 'candidate, superseded'),
    'clean-music/u3-clean-part.wav': ('DO-NOT-USE', 'still contains old splice'),
    'clean-music/shutter-clean-original.wav': ('SFX-SOURCE', 'clean shutter sample'),
    'clean-music/units/shutter-x0346.wav': ('SFX-SOURCE', 'shutter at film gain'),
    'clean-music/units/u4-effects.wav': ('DO-NOT-USE', 'pre-rollout shutter placement'),
    'unit4-ravi-v2/work/audio/u4-v1-music-bed.wav': ('DO-NOT-USE', 'v1 length 1928 f'),
    'unit4-ravi-v2/work/audio/u4-v1.wav': ('DO-NOT-USE', 'v1 mix'),
    'unit4-ravi-v2/work/audio/u4-v1-reviewfix.wav': ('DO-NOT-USE', 'v1 mix'),
    'unit4-ravi-v2/work/audio/u4-v1-effects-reviewfix.wav': ('DO-NOT-USE', 'v1 effects'),
    'unit4-ravi-v2/work/audio/u4-v2-mix.wav': ('REFERENCE', 'v2 mix, not a GEN input'),
    'unit4-ravi-v2/work/audio/u4-v2-voice.wav': ('VOICE', 'not music'),
    'unit4-ravi-v2/work/audio/u4-v2-voice-effects.wav': ('VOICE', 'not music'),
}


def load(p):
    sr, x = wavfile.read(str(p))
    dt = x.dtype
    x = x.astype(np.float64)
    if dt == np.int32:
        x /= 2147483648.0
    elif dt == np.int16:
        x /= 32768.0
    return sr, x.reshape(len(x), -1)


def classify_file(rel):
    """Exact anchored names only; variants are named, never silently judged."""
    if rel in FILE_ROLES:
        return FILE_ROLES[rel]
    return ('UNJUDGED', 'no exact-name role; named, not used')


def segments(x, rec, offset):
    rows = []
    for i in range(0, len(x), BLOCK):
        seg = x[i:i + BLOCK]
        r = rec[offset + i:offset + i + len(seg)]
        resid = np.empty_like(seg)
        gains = []
        for j in range(0, len(seg), KNOT):
            s, q = seg[j:j + KNOT], r[j:j + KNOT]
            g = float(np.sum(s * q) / np.sum(q * q))
            gains.append(g)
            resid[j:j + KNOT] = s - g * q
        rms = float(np.sqrt(np.mean(seg ** 2)))
        rr = float(np.sqrt(np.mean(resid ** 2)))
        rows.append({
            't_s': i / SR, 'samples': len(seg),
            'gain_med': float(np.median(gains)),
            'gain_min': float(np.min(gains)), 'gain_max': float(np.max(gains)),
            'rms_db': 20 * np.log10(rms + 1e-12),
            'resid_db': 20 * np.log10(rr + 1e-12),
            'resid_peak': float(np.max(np.abs(resid))),
        })
    return rows


def judge(rows):
    """Verdict per segment; returns (flagged rows, low stretches >= 1 s)."""
    flagged = []
    for row in rows:
        reasons = []
        if row['resid_db'] > RESID_FLAG_DB:
            reasons.append('BAKED-OR-SPLICE')
        if row['rms_db'] < LOW_DB:
            reasons.append('LOW')
        row['verdict'] = '+'.join(reasons) if reasons else 'PASS'
        if reasons:
            flagged.append(row)
    low, run = [], []
    for row in rows + [{'verdict': 'PASS'}]:
        if 'LOW' in row['verdict']:
            run.append(row)
        else:
            if len(run) >= 2:
                low.append(run)
            run = []
    return flagged, low


def summarise(name, rows):
    flagged, low = judge(rows)
    resid = [r['resid_db'] for r in rows]
    rms = [r['rms_db'] for r in rows]
    print(f"{name}: segments {len(rows)} flagged {len(flagged)} "
          f"resid_max_db {max(resid):.1f} resid_med_db {float(np.median(resid)):.1f} "
          f"rms_min_db {min(rms):.1f} low_stretches_ge_1s {len(low)}")
    for r in flagged:
        print(f"  FLAG t {r['t_s']:.1f} {r['verdict']} resid_db {r['resid_db']:.1f} rms_db {r['rms_db']:.1f}")
    return flagged, low


def known_bad(rec):
    ok = True
    # Live known-bad 1: old Unit 6 score, baked chimes (offset 68.22 s).
    _, x = load(ROOT / 'unit1-final/work/snd/06/u6-score.wav')
    flagged, _ = summarise('KNOWN-BAD old U6 chimes', segments(x, rec, int(68.22 * SR)))
    ok &= len(flagged) >= 5
    # Live known-bad 2: old Unit 4 score, baked shutter at ~23.0 s.
    _, x = load(ROOT / 'unit1-final/work/snd/04/u4-score.wav')
    flagged, _ = summarise('KNOWN-BAD old U4 shutter', segments(x, rec, 5692389))
    ok &= any(22.5 <= r['t_s'] <= 24.0 for r in flagged)
    # Reference: locked Unit 3 clean run; only the 2->3 crossfade second flags.
    _, x = load(U3_BED)
    flagged, low = summarise('REFERENCE locked U3 clean', segments(x, rec, U3_P))
    ok &= all(r['t_s'] < 1.0 for r in flagged if 'BAKED' in r['verdict']) and len(low) == 0
    # Plants on the clean Unit 4 bed, through classify+judge together.
    _, bed = load(U4_BED)
    splice = bed.copy(); splice[480000:576000] = bed[96000:192000]   # loop jump at 10 s
    flagged, _ = summarise('PLANT loop splice 10-12 s', segments(splice, rec, U4_P))
    ok &= any(10.0 <= r['t_s'] < 12.0 for r in flagged)
    dip = bed.copy(); dip[480000:576000] *= 0.05                     # 2 s level dip
    flagged, low = summarise('PLANT level dip 10-12 s', segments(dip, rec, U4_P))
    ok &= len(low) >= 1
    _, shutter = load(ROOT / 'clean-music/units/shutter-x0346.wav')
    baked = bed.copy(); baked[480000:480000 + len(shutter)] += shutter[:len(baked) - 480000]
    flagged, _ = summarise('PLANT baked shutter at 10 s', segments(baked, rec, U4_P))
    ok &= any(10.0 <= r['t_s'] < 11.0 for r in flagged)
    for rel in ('clean-music/units/u4-clean-bed#2.wav', 'clean-music/units/U4-CLEAN-BED.wav',
                'clean-music/units/u4-clean-bed.wav.bak'):
        role, why = classify_file(rel)
        print(f"PLANT file variant {rel}: {role} ({why})")
        ok &= role == 'UNJUDGED'
    print('KNOWN-BAD', 'PASS' if ok else 'FAIL')
    return ok


def run(rec):
    out = Path(__file__).parent
    sr, bed = load(U4_BED)
    print(f"U4 bed: sr {sr} samples {len(bed)} frames_equiv {len(bed) / 1600:.1f} "
          f"expected_samples {U4_FRAMES * 1600} channels {bed.shape[1]} peak {np.max(np.abs(bed)):.4f}")
    rows = segments(bed, rec, U4_P)
    flagged, low = summarise('U4 clean bed', rows)
    gains = np.array([r['gain_med'] for r in rows])
    print(f"U4 gain_med min {gains.min():.4f} max {gains.max():.4f} "
          f"duck_db {20 * np.log10(0.0573):.2f} gap_db {20 * np.log10(0.1146):.2f}")
    with open(out / 'segments.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) )
        w.writeheader()
        for r in rows:
            w.writerow({k: (f'{v:.4f}' if isinstance(v, float) else v) for k, v in r.items()})
    # Joins: sample arithmetic and level either side.
    _, u3 = load(U3_BED); _, u5 = load(U5_BED)
    print(f"JOIN 3->4: U3 in {U3_P} + samples {len(u3)} = {U3_P + len(u3)} ; U4 in {U4_P} ; "
          f"contiguous {U3_P + len(u3) == U4_P}")
    print(f"JOIN 4->5: U4 in {U4_P} + samples {len(bed)} = {U4_P + len(bed)} ; "
          f"U5 crossfade-from {U4_P + len(bed)} (plan xf_from_sample) ; U5 in {U5_P} restart")
    for name, x, off, take in (('U3 tail', u3, U3_P, slice(-4, None)),
                               ('U4 head', bed, U4_P, slice(0, 4)),
                               ('U4 tail', bed, U4_P, slice(-4, None)),
                               ('U5 head', u5, U5_P, slice(0, 4))):
        rr = segments(x, rec, off)[take]
        print(f"{name}: rms_db " + ' '.join(f"{r['rms_db']:.1f}" for r in rr) +
              f" gain_med {rr[0]['gain_med']:.4f}..{rr[-1]['gain_med']:.4f}")
    # Effects track: shutter separate, onset and span; bed clean underneath.
    sr, fx = load(ROOT / 'unit4-ravi-v2/work/audio/u4-v2-effects.wav')
    nz = np.where(np.max(np.abs(fx), axis=1) > 1e-4)[0]
    print(f"EFFECTS u4-v2: sr {sr} samples {len(fx)} nonzero {nz[0]}..{nz[-1]} "
          f"onset_frame {nz[0] / 1600:.2f} peak {np.max(np.abs(fx)):.4f}")
    win = rows[int(nz[0] // BLOCK)]
    print(f"EFFECTS window bed segment t {win['t_s']:.1f} resid_db {win['resid_db']:.1f} verdict {win['verdict']}")
    # File census: every wav in the three candidate dirs, exact-name roles.
    rels = []
    for d in ('clean-music', 'clean-music/units', 'unit4-ravi-v2/work/audio'):
        rels += sorted(str(p.relative_to(ROOT)) for p in (ROOT / d).glob('*.wav'))
    counts = {}
    with open(out / 'files.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['file', 'role', 'samples', 'frames_equiv', 'note'])
        for rel in rels:
            role, note = classify_file(rel)
            counts[role] = counts.get(role, 0) + 1
            _, x = load(ROOT / rel)
            w.writerow([rel, role, len(x), f'{len(x) / 1600:.1f}', note])
    print(f"FILES census {len(rels)} rows roles " +
          ' '.join(f'{k} {v}' for k, v in sorted(counts.items())))
    print(f"RESULT U4 flagged {len(flagged)} low_stretches {len(low)}")


if __name__ == '__main__':
    _, rec = load(REC)
    print(f"recording samples {len(rec)} seconds {len(rec) / SR:.3f}")
    print(f"thresholds segment_s {BLOCK / SR} gain_knot_samples {KNOT} "
          f"resid_flag_db {RESID_FLAG_DB} low_db {LOW_DB}")
    if '--known-bad' in sys.argv:
        sys.exit(0 if known_bad(rec) else 1)
    run(rec)
