#!/usr/bin/env python3
"""Self-test for kit.audio.loudness_span + loudness_step_gate (ASM-LOUDNESS-GATE, Dec 25 2026).
Plain Python + ffmpeg, seconds, no Blender. Run with ~/workspace/tools/audioenv/bin/python3.
Known-good must PASS, known-bad must FAIL, a step the shipped cut already has must FLAG."""
import os, sys, tempfile
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A

SR = 48000
ok = []


def t(name, cond, info=''):
    ok.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name, info)


def tone(sec, dbfs, f=997.0):
    n = int(sec * SR); x = 10 ** (dbfs / 20) * np.sin(2 * np.pi * f * np.arange(n) / SR)
    return np.stack([x, x], 1).astype(np.float32)


with tempfile.TemporaryDirectory(prefix='loudtest-') as d:
    same = os.path.join(d, 'same.wav'); sf.write(same, np.concatenate([tone(10, -20), tone(10, -20.3)]), SR, subtype='FLOAT')
    jump = os.path.join(d, 'jump.wav'); sf.write(jump, np.concatenate([tone(10, -20), tone(10, -23)]), SR, subtype='FLOAT')

    a = A.loudness_span(same, 0, 10); b = A.loudness_span(same, 10, 20)
    # BS.1770: sine RMS is -3 dB of peak, two equal channels sum +3 dB, K-weighting ~0 dB at 997 Hz -> -20 LUFS
    t('span measure: 997 Hz -20 dBFS stereo sine = -20 LUFS (+-0.3)', abs(a['lufs'] + 20.0) <= 0.3, a['lufs'])
    t('span measure: true peak of -20 dBFS sine ~ -20 dBTP', abs(a['true_peak'] + 20) <= 0.3, a['true_peak'])
    step_same = b['lufs'] - a['lufs']
    t('known-good: 0.3 dB step measures ~-0.3 LU and gates PASS', abs(step_same + 0.3) <= 0.15 and A.loudness_step_gate(step_same, 0.0) == 'PASS', step_same)
    ja = A.loudness_span(jump, 0, 10); jb = A.loudness_span(jump, 10, 20); step_jump = jb['lufs'] - ja['lufs']
    t('known-bad: 3 dB drop measures ~-3 LU', abs(step_jump + 3.0) <= 0.15, step_jump)
    t('known-bad: 3 LU step not in shipped cut -> FAIL', A.loudness_step_gate(step_jump, 0.1) == 'FAIL')
    t('3 LU step with shipped cut at same step -> FLAG', A.loudness_step_gate(step_jump, step_jump + 0.1) == 'FLAG')
    t('3 LU step, shipped has a different big step -> FAIL', A.loudness_step_gate(step_jump, -1.5) == 'FAIL')
    t('no reference -> FAIL over limit', A.loudness_step_gate(-1.2, None) == 'FAIL')
    w = A.loudness_span(jump, 5, 15); ser = w['short_term']
    s_before = [S for tt, S in ser if abs(tt - 5.0) < 0.051][0]; s_after = [S for tt, S in ser if abs(tt - 8.0) < 0.051][0]
    t('short-term series: S before join > S 3 s after by ~3 LU', abs((s_before - s_after) - 3.0) <= 0.3, (s_before, s_after))
    print('SELFTEST loudness %s %d/%d' % ('PASS' if all(ok) else 'FAIL', sum(ok), len(ok)))
    sys.exit(0 if all(ok) else 1)
