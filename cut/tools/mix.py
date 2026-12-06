#!/usr/bin/env python3
"""Mix the film's audio exactly as the JSON places it (video-agnostic).

    python3 tools/mix.py out.wav [--report] [--stems dir] [--video film.json]

Reads video.json and every unit.json: places each clip (asset, at, from, to,
fades, gain, optional band-pass) on its bus, applies each unit's ducking rules
(music under voice), bus gains and bus peak limits, and writes a 48 kHz mono
float WAV. The final loudness normalisation happens in `render.mjs mux`.
--report prints the speech-to-music separation over every voice clip.
--stems dir also writes each bus as its own WAV (after ducking and bus limits, before
loudness normalisation) plus stems.json, with the sample range of every voice and agent clip,
for tools/audioqa.py.
"""
import json, sys, wave
from pathlib import Path
import numpy as np

SR = 48000
root = Path(__file__).resolve().parent.parent


def read(path):
    with wave.open(str(path)) as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float64) / {2: 32768, 4: 2147483648}[sw]
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    if sr != SR: x = np.interp(np.arange(0, len(x) * SR / sr) * sr / SR, np.arange(len(x)), x)
    return x


def bandpass(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4) if lo else 1) * (1 / (1 + (f / hi) ** 4) if hi else 1)   # lo or hi may be omitted (0/None)
    return np.fft.irfft(X, len(x))


def rms_db(x, win=0.05):
    n = int(win * SR); k = np.ones(n) / n
    return 10 * np.log10(np.convolve(x * x, k, 'same') + 1e-12)


def smooth_gate(g, attack, release):
    out = np.empty_like(g); a = 1 - np.exp(-1 / (attack * SR)); r = 1 - np.exp(-1 / (release * SR)); y = 0.0
    for i, v in enumerate(g):
        y += (v - y) * (a if v > y else r); out[i] = y
    return out


# Sample positions are rounded, not truncated (2026-12-06): with int(), a score split into butted clips at unit joins
# (from = the previous clip's to, at = the unit start) landed one sample apart where the float sum of unit durations
# fell just under a sample, leaving a one-sample hole (77.49 s) or a doubled sample (84.61 s): a click in the music stem.
def main():
    out_path = sys.argv[1]; report = '--report' in sys.argv
    # --video name.json mixes another film file in this folder (for example a review list of some units), as render.mjs does
    # unit src paths are relative to the film file's own folder, as the compiler resolves them (VBASE)
    vfile = root / (sys.argv[sys.argv.index('--video') + 1] if '--video' in sys.argv else 'video.json'); vdir = vfile.parent
    video = json.loads(vfile.read_text())
    units, start = [], 0.0
    for ref in video['units']:
        u = json.loads((vdir / ref['src']).read_text()); u['_base'] = (vdir / ref['src']).resolve().parent; u['_start'] = start; start += u['duration']; units.append(u)
    N = int(start * SR) + SR
    buses = {b: np.zeros(N) for b in video['audioBus'] if b != 'master'}
    cache, voice_windows = {}, []
    pending = []
    for u in units:
        unit_bus = {b: np.zeros(N) for b in buses}
        for c in u['audio']:
            p = (u['_base'] / c['asset']).resolve()
            if p not in cache: cache[p] = read(p)
            x = cache[p]; a = round(c.get('from', 0) * SR); b = round(c['to'] * SR) if 'to' in c else len(x); x = x[a:b].copy()
            if 'filter' in c: x = bandpass(x, c['filter'].get('lo'), c['filter'].get('hi'))
            fi, fo = int(c.get('fadeIn', 0) * SR), int(c.get('fadeOut', 0) * SR)
            if fi: x[:fi] *= np.linspace(0, 1, fi)
            if fo: x[-fo:] *= np.linspace(1, 0, fo)
            x *= 10 ** ((c['gain_dB'] + video['audioBus'][c['bus']].get('gain_dB', 0)) / 20)
            if c.get('gainTrack'):   # [[t, dB], ...] in clip seconds from `at`, added to gain_dB, linear in dB between keys, held outside them
                k = np.array(c['gainTrack'], float); x *= 10 ** (np.interp(np.arange(len(x)) / SR, k[:, 0], k[:, 1]) / 20)
            i = round((u['_start'] + c['at']) * SR); j = min(N, i + len(x)); unit_bus[c['bus']][i:j] += x[:j - i]
            if c.get('voiceWindows'):   # a rendered source holding several voices (a radio): its speech spans, by id, for audioqa
                for vid, a0, a1 in c['voiceWindows']: voice_windows.append((int((u['_start'] + a0) * SR), int((u['_start'] + a1) * SR), vid, c['bus']))
            elif c['bus'] in ('voice', 'agents'): voice_windows.append((i, j, c['id'], c['bus']))
        pending.append((u, unit_bus))
    # Duck after every unit is placed: a line that runs on past its unit's end (L10 into u2-windows) must still
    # duck the next unit's music, so the gate listens to the film's whole voice bus, not the unit's own.
    whole = {b: sum(ub[b] for _, ub in pending) for b in buses}
    for u, unit_bus in pending:
        for d in u.get('duck', []):
            g = (rms_db(whole[d['under']]) > d['threshold_dB']).astype(float)
            g = smooth_gate(g, d['attack'], d['release'])
            unit_bus[d['bus']] *= 1 - g * (1 - 10 ** (d['depth_dB'] / 20))
        for b in buses: buses[b] += unit_bus[b]
    for b, x in buses.items():
        lim = video['audioBus'][b].get('limit_dBTP')
        if lim is not None:
            L = 10 ** (lim / 20); pk = np.max(np.abs(x))
            if pk > L: x[:] = np.tanh(x / L) * L
    mix = sum(buses.values())[:int(start * SR)]
    if report:
        sep = []
        for i, j, cid, _ in voice_windows:
            v = buses['voice'][i:j]; m = buses['music'][i:j]
            vd = 10 * np.log10(np.mean(v * v) + 1e-12); md = 10 * np.log10(np.mean(m * m) + 1e-12); sep.append((cid, vd - md))
        print('speech-to-music separation (dB):', ', '.join(f'{c} {s:.1f}' for c, s in sep))
        print('minimum separation: %.1f dB' % min(s for _, s in sep))
    if '--stems' in sys.argv:
        d = Path(sys.argv[sys.argv.index('--stems') + 1]); d.mkdir(parents=True, exist_ok=True)
        for b, x in buses.items():
            with wave.open(str(d / f'{b}.wav'), 'wb') as w:
                w.setnchannels(1); w.setsampwidth(4); w.setframerate(SR); w.writeframes((np.clip(x[:int(start * SR)], -1, 1) * 2147483647).astype(np.int32).tobytes())
        (d / 'stems.json').write_text(json.dumps({'sr': SR, 'duration': start, 'buses': list(buses),
            'clips': [{'id': cid, 'bus': bus, 'from': i, 'to': j} for i, j, cid, bus in voice_windows]}, indent=1))
    with wave.open(out_path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(4); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 2147483647).astype(np.int32).tobytes())
    print('wrote', out_path, f'{len(mix) / SR:.2f} s, peak {20 * np.log10(np.max(np.abs(mix)) + 1e-12):.1f} dBFS')


main()
