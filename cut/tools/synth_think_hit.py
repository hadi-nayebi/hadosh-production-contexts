#!/usr/bin/env python3
"""Render the "Think about it" hit (PLAN 2.9, Hadi P6) as its own effect file.

    python3 tools/synth_think_hit.py [--check R2_FX_WAV]

Hadi (r2 review, P6): "You have a nice sound effect where you say think about it, which silence everything with a
good sound effect. That part is very nice. Don't change it." In r2 that effect was two things at once: everything cut
to silence, and a low hit. r3's score keeps the cut (music-r3 is silent through the line); the hit was in r2's
retired effects bed (units/02-work/assets/audio/fx.wav, unit 37.00-37.60 s), so r3's Unit 2 lost it (gate run 2,
row 4t). This renders the same hit from its measured parameters, so no retired file is mounted:

    a sine kick: pitch f(t) = 40 + 15 exp(-t / 0.08 s) Hz (55 -> 40 Hz, from the zero crossings), starting at
    phase 0, amplitude 0.906 exp(-t / 0.25 s) (least-squares fit on r2's samples, residual 0.004% of its energy), 0.60 s long.

The one change: r2's hit stopped dead at 0.60 s at 9% of its peak, a step that can click; here the last 15 ms fade
to zero (explainer-audio-mix: no clicks; the decay's character is unchanged). With --check, the render is compared
with r2's hit sample for sample (correlation and level difference).
Output: units/02-work/assets/audio/sfx-think-hit.wav, 24 kHz 16-bit mono like the delivered Unit 2 effects.
"""
import sys, wave
from pathlib import Path
import numpy as np

SR, F1, DF, K, PEAK, TAU, DUR, FADE = 24000, 40.0, 15.0, 0.08, 0.906, 0.25, 0.60, 0.015
root = Path(__file__).resolve().parent.parent
out = root / 'units/02-work/assets/audio/sfx-think-hit.wav'

def render(sr=SR):
    t = np.arange(int(DUR * sr)) / sr
    y = PEAK * np.exp(-t / TAU) * np.sin(2 * np.pi * (F1 * t + DF * K * (1 - np.exp(-t / K))))
    n = int(FADE * sr); y[-n:] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, n)))
    return y

y = render()
with wave.open(str(out), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1) * 32767).round().astype('<i2').tobytes())
print(f'wrote {out.relative_to(root)}: {DUR:.2f} s, {F1 + DF:.0f} -> {F1:.0f} Hz, peak {20 * np.log10(np.abs(y).max()):.1f} dBFS')

if '--check' in sys.argv:
    with wave.open(sys.argv[sys.argv.index('--check') + 1]) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    r2 = x[int(37.00 * sr):int(37.00 * sr) + int(DUR * sr)]
    me = render(sr)[:len(r2)]
    body = slice(0, len(r2) - int(FADE * sr))
    c = np.corrcoef(r2[body], me[body])[0, 1]
    d = 10 * np.log10((me[body] ** 2).mean() / (r2[body] ** 2).mean())
    print(f'against r2 (unit 37.00 s): correlation {c:.4f}, level {d:+.2f} dB')
    if c < 0.99 or abs(d) > 0.5: sys.exit('not the same hit')
