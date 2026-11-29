#!/usr/bin/env python3
"""Render the synthesized audio a unit declares in its `audioSynth` list (video-agnostic).

    python3 tools/synth_audio.py [unit.json ...]      # default: every unit in video.json

Each entry renders one WAV (48 kHz, 32-bit) at `out`, relative to the unit's folder; the unit's `audio` list places it
like any clip, so the browser player and tools/mix.py play the same file. Kinds:

tuner: an AM valve radio, as one continuous source. A dial position over time (`dial`, keyed like any track and,
  in a film, the same keys as the needle on screen) decides what is heard:
  - each station's audio is heard with strength s = exp(-2.3 (max(0, |dial - freq| - clear) / fade)^2): clear on
    station, sinking into the static as the dial moves off (and muffled toward `muffled` band as it detunes);
  - a heterodyne whistle for every carrier (stations and `carriers`): pitch hzPerUnit x |dial - freq|, zero-beat on
    tune, strongest a few units off, gone beyond `span`: the glide heard while tuning;
  - atmospheric static (band-limited noise, crackle and pops, slow fading) between stations, held down by the set's
    AGC (`agc_dB`) when a carrier is tuned;
  - `power`: switch click, valve warm-up (the set's output rises over `warmup` s), switch-off with `offFade`;
  - `gain`: the set's level over time, in dB relative to `reference` (a voice file; 0 dB = that voice's loudest
    short-term level), e.g. the radio receding as the camera pulls back from it.
  Every station is first normalised to the reference level, so `gain` alone sets how loud the radio is.
  Everything passes a small speaker's band (`speaker`).
"""
import json, sys, wave
from pathlib import Path
import numpy as np

SR = 48000
root = Path(__file__).resolve().parent.parent
video = json.loads((root / 'video.json').read_text())

# ---- tracks and easings: a port of the compiler's keysAt/easeFn, so the dial heard matches the needle seen ----
def bezier(x1, y1, x2, y2):
    cx = 3 * x1; bx = 3 * (x2 - x1) - cx; ax = 1 - cx - bx; cy = 3 * y1; by = 3 * (y2 - y1) - cy; ay = 1 - cy - by
    def f(x):
        x = np.clip(x, 0, 1); t = x.copy()
        for _ in range(8):
            d = (3 * ax * t + 2 * bx) * t + cx; t = t - (((ax * t + bx) * t + cx) * t - x) / np.where(np.abs(d) < 1e-6, 1, d)
        t = np.clip(t, 0, 1); return ((ay * t + by) * t + cy) * t
    return f
EASE = {'linear': lambda v: v, 'hold': lambda v: (v >= 1).astype(float), 'smooth': lambda v: v * v * (3 - 2 * v),
        'smoother': lambda v: v * v * v * (v * (v * 6 - 15) + 10), 'in': lambda v: v ** 3, 'out': lambda v: 1 - (1 - v) ** 3,
        'inout': lambda v: np.where(v < .5, 4 * v ** 3, 1 - (-2 * v + 2) ** 3 / 2)}
def ease(name):
    if not name: return EASE['smoother']
    if name in EASE: return EASE[name]
    if name in video.get('easings', {}): return bezier(*video['easings'][name])
    raise ValueError(f'unknown easing {name}')
def track(keys, t):
    if not isinstance(keys, list): return np.full_like(t, float(keys))
    out = np.full_like(t, float(keys[0][1]))
    for (t0, v0, *_), (t1, v1, *e) in zip(keys, keys[1:]):
        m = (t > t0) & (t <= t1); p = (t[m] - t0) / max(t1 - t0, 1e-9); out[m] = v0 + (v1 - v0) * ease(e[0] if e else None)(p)
    out[t > keys[-1][0]] = keys[-1][1]; return out

# ---- signal helpers ----
def read(path):
    with wave.open(str(path)) as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes(); raw = w.readframes(n)
    x = np.frombuffer(raw, dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float64) / {2: 32768, 4: 2147483648}[sw]
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    if sr != SR: x = np.interp(np.arange(0, len(x) * SR / sr) * sr / SR, np.arange(len(x)), x)
    return x
def band(x, lo, hi, order=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (lo / np.maximum(f, 1)) ** order) / (1 + (f / hi) ** order); return np.fft.irfft(X, len(x))
def st_level(x, win=0.4):  # loudest short-term level, dBFS: RMS over win s after a 100 Hz high-pass (as audioqa)
    y = band(x, 100, 20000, 2); L = int(win * SR); c = np.concatenate([[0], np.cumsum(y * y)])
    ms = (c[L:] - c[:-L]) / L if len(y) > L else np.array([np.mean(y * y)]); return 10 * np.log10(ms.max() + 1e-12)
def smoothstep(v): v = np.clip(v, 0, 1); return v * v * (3 - 2 * v)

def tuner(spec, base):
    D = spec['duration']; n = int(D * SR); t = np.arange(n) / SR; rng = np.random.default_rng(spec.get('seed', 1))
    R = 10 ** (st_level(read((base / spec['reference']).resolve())) / 20)          # reference RMS amplitude
    dial = track(spec['dial'], t); T = spec.get('tuning', {}); clear, fade = T.get('clear', 1.0), T.get('fade', 5.0)
    strength = lambda f: np.exp(-2.3 * (np.maximum(0, np.abs(dial - f) - clear) / fade) ** 2)
    lo, hi = spec.get('band', [300, 3400]); mlo, mhi = spec.get('muffled', [550, 1500])
    voices, agc = np.zeros(n), np.zeros(n)
    for st in spec['stations']:
        x = read((base / st['asset']).resolve()); a, b = int(st.get('from', 0) * SR), int(st['to'] * SR) if 'to' in st else len(x); x = x[a:b]
        buf = np.zeros(n); i = int(st['at'] * SR); j = min(n, i + len(x)); buf[i:j] = x[:j - i]
        s = strength(st['freq']); wide, narrow = band(buf, lo, hi), band(buf, mlo, mhi)
        k = R / 10 ** (st_level(band(wide, *spec.get('speaker', [180, 4500]), 2)) / 20)   # tuned, as heard through the set, at the reference level
        wide, narrow = wide * k, narrow * k
        voices += s * (s * wide + (1 - s) * narrow); agc = np.maximum(agc, s)
    station_agc = agc.copy()
    # heterodyne whistles
    W = spec.get('whistle', {}); k, span = W.get('hzPerUnit', 480), W.get('span', 7.0)
    wh = np.zeros(n)
    for c in [st['freq'] for st in spec['stations']] + spec.get('carriers', []):
        off = dial - c; env = np.exp(-(off / span) ** 2) * (1 - np.exp(-(off / 0.9) ** 2)); f = k * np.abs(off)
        env *= smoothstep((f - 40) / 80); ph = np.cumsum(2 * np.pi * f / SR); wh += env * np.sin(ph + rng.uniform(0, 6.28))
        agc = np.maximum(agc, 0.7 * strength(c))
    # the AGC that holds the static down on a station holds the other carriers' whistles down too: on a station only
    # its own programme is heard; the whistles belong to the dial moving
    wh *= np.sqrt(2) * R * 10 ** (W.get('level_dB', -12) / 20) * (1 - (1 - 10 ** (W.get('agc_dB', -30) / 20)) * station_agc)
    # atmospheric static: band-limited noise, crackle, pops, slow fading; normalised to RMS 1 before its level
    S = spec.get('static', {}); noise = band(rng.standard_normal(n), 250, 4500, 2)
    crack = np.zeros(n)
    for rate, dur, amp in [(S.get('crackle', 22), 0.002, 1.0), (S.get('pops', 1.5), 0.006, 3.0)]:
        for i in rng.choice(n, size=int(rate * D), replace=False):
            L = int(dur * SR * rng.uniform(.5, 1.5)); e = np.exp(-np.arange(L) / (L / 4)) * rng.standard_normal(L) * amp * rng.lognormal(0, .6)
            crack[i:i + L] += e[:max(0, min(L, n - i))]
    crack = band(crack, 300, 5000, 2)
    stat = noise / np.sqrt(np.mean(noise ** 2)) + 0.6 * crack / (np.sqrt(np.mean(crack ** 2)) + 1e-12)
    lf = band(rng.standard_normal(n), 0.5, 4, 2); flutter = 1 + 0.15 * np.tanh(lf / (np.std(lf) + 1e-12))   # slow atmospheric fading
    stat = stat / np.sqrt(np.mean(stat ** 2)) * flutter * R * 10 ** (S.get('level_dB', -6) / 20)
    stat *= 1 - (1 - 10 ** (S.get('agc_dB', -26) / 20)) * agc
    # power: warm-up, switch-off; overall gain
    P = spec.get('power', {}); on, wu = P.get('on', 0), P.get('warmup', 0.8)
    pw = np.where(t < on, 0, smoothstep((t - on) / wu) ** 1.5)
    if 'off' in P: pw *= 1 - smoothstep((t - P['off']) / P.get('offFade', 0.1))
    out = band((voices + wh + stat) * pw, *spec.get('speaker', [180, 4500]), 2)
    if 'click_dB' in P:  # rotary switch: a sharp tick, a small metal ring, a body thump
        L = int(0.06 * SR); tt = np.arange(L) / SR
        ck = 0.5 * rng.standard_normal(L) * np.exp(-tt / 0.0012) + 0.45 * np.sin(2 * np.pi * 2300 * tt) * np.exp(-tt / 0.005) + 0.5 * np.sin(2 * np.pi * 150 * tt) * np.exp(-tt / 0.02)
        ck *= R * 10 ** (P['click_dB'] / 20) / np.sqrt(np.mean(ck[:int(0.05 * SR)] ** 2))
        i = int(on * SR); out[i:i + L] += ck[:max(0, min(L, n - i))]
    out *= 10 ** (track(spec.get('gain', 0), t) / 20)
    return out

KINDS = {'tuner': tuner}
RELOCK = None   # --relock "<who, when, their words>": update a locked render after an explicit request from Hadi
if '--relock' in sys.argv: i = sys.argv.index('--relock'); RELOCK = {'at': sys.argv[i + 1]}; del sys.argv[i:i + 2]
units = [root / a for a in sys.argv[1:]] or [root / u['src'] for u in video['units']]
for up in units:
    u = json.loads(up.read_text())
    for spec in u.get('audioSynth', []):
        x = KINDS[spec['kind']](spec, up.parent); p = up.parent / spec['out']; p.parent.mkdir(parents=True, exist_ok=True)
        for lp in (root / 'plan/locked').glob('*.json') if (root / 'plan/locked').exists() else []:
            L = json.loads(lp.read_text())
            if L.get('render', {}).get('file') == str((up.parent / spec['out']).relative_to(root)):
                import hashlib, io
                buf = io.BytesIO()
                with wave.open(buf, 'wb') as w: w.setnchannels(1); w.setsampwidth(4); w.setframerate(SR); w.writeframes((x * 2147483647).astype(np.int32).tobytes())
                h = hashlib.sha256(buf.getvalue()).hexdigest()
                if RELOCK:   # only on Hadi's explicit request: the lock follows the new render and records why
                    L['render']['sha256'] = h; L['spec'] = spec; L.setdefault('revisions', []).append(RELOCK); lp.write_text(json.dumps(L, indent=1, ensure_ascii=False) + '\n')
                    print(f'relocked {lp.relative_to(root)}: {RELOCK}')
                assert h == L['render']['sha256'], f'{spec["id"]} is locked ({lp.relative_to(root)}): the render no longer matches the approved one'
        pk = np.max(np.abs(x)); assert pk < 1, f"{spec['id']}: clips (peak {20 * np.log10(pk):.1f} dBFS)"
        with wave.open(str(p), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(4); w.setframerate(SR); w.writeframes((x * 2147483647).astype(np.int32).tobytes())
        print(f"{up.relative_to(root)}: {spec['id']} -> {p.relative_to(root)} ({len(x) / SR:.2f} s, peak {20 * np.log10(pk + 1e-12):.1f} dBFS)")
