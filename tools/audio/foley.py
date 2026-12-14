#!/usr/bin/env python3
"""Generate the film's foley into assets/audio/sfx/ (numpy only, deterministic seeds).

Every sound is modelled on the physical event it accompanies on screen:
  tile_*      a wooden word tile set down on a desk: modal partials (inharmonic, fast decay)
              plus a short contact click and a low body thump.
  paper_*     a card tile laid on paper: softer, lower modes, more friction noise.
  block_*     a heavier block stacked on a tower: low wooden knock.
  flap_*      split-flap boards: one hard plastic click per flipping cell, rippling
              left to right at the board's own charStagger, on the board's own step times.
  type_l19    typewriter strikes at the typewriter node's own cps (30), quieter on spaces.
  counter_*   mechanical counter: one tick per value change, at the exact times the
              counter's own track crosses each step.
  whoosh_*    air past a fast-moving object: noise band-passed by a moving band (STFT),
              centre and level following the move's speed.
  cascade_m2  the month cube assembling: hundreds of small tile taps, density following
              the build's stagger.
  score_tail  the score's last chord (source 148.0-148.9 of keys + pad) sustained by
              overlap-added grains, so the end card is not silent.

Event times are taken from units/*/unit.json and cues.json so the sound matches the picture;
re-run after any retime:  python3 tools/audio/foley.py
"""
import json, os, subprocess, wave
import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'assets', 'audio', 'sfx')


def write(name, x):
    x = np.asarray(x, np.float64)
    pk = np.max(np.abs(x)) or 1.0
    x = x / pk * 0.89
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())
    return name


def env(n, a, d):
    """attack a (s) then exponential decay with time constant d (s)."""
    t = np.arange(n) / SR
    e = np.exp(-np.maximum(t - a, 0) / d)
    if a > 0:
        e = np.where(t < a, t / a, e)
    return e


def hp(x, hz):
    a = np.exp(-2 * np.pi * hz / SR); y = np.zeros_like(x); p = 0.0; px = 0.0
    for i, v in enumerate(x):
        p = a * (p + v - px); px = v; y[i] = p
    return y


def lp(x, hz):
    a = 1 - np.exp(-2 * np.pi * hz / SR); y = np.zeros_like(x); p = 0.0
    for i, v in enumerate(x):
        p += a * (v - p); y[i] = p
    return y


def modal(rng, modes, n, click_hz=3000, click_ms=2.0, body=None):
    """sum of decaying sinusoids (freq, decay s, amp) + contact click + optional body thump."""
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f, d, a in modes:
        f *= 1 + rng.normal(0, 0.015)
        x += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * env(n, 0.0004, d)
    c = rng.normal(0, 1, n) * env(n, 0.0002, click_ms / 1000)
    m = int(.012 * SR)  # the click is only the first few ms
    x[:m] += 0.9 * lp(lp(hp(c[:m], click_hz * .5), click_hz * 1.6), click_hz * 1.6)
    if body:
        f, d, a = body
        x += a * np.sin(2 * np.pi * f * t) * env(n, 0.001, d)
    return x


def tile(rng):
    return modal(rng, [(1650, .045, 1), (3900, .03, .55), (6100, .02, .35), (8800, .012, .2)],
                 int(.18 * SR), body=(180, .04, .7))


def paper(rng):
    n = int(.16 * SR)
    x = modal(rng, [(900, .03, .5), (2100, .02, .3), (3600, .012, .2)], n, click_hz=1500, click_ms=6, body=(140, .05, .6))
    fr = hp(rng.normal(0, 1, n), 2500) * env(n, .004, .025) * .5  # paper friction as it settles
    return x + fr


def block(rng):
    return modal(rng, [(220, .09, 1), (610, .06, .6), (1180, .035, .35), (2300, .02, .2)],
                 int(.3 * SR), click_hz=1200, click_ms=3, body=(95, .08, .9))


def flap_click(rng):
    n = int(.05 * SR)
    x = modal(rng, [(2500, .012, .6), (3400, .009, .45), (5200, .006, .3)], n, click_hz=4000, click_ms=1.2)
    x[int(.007 * SR):] += 0.35 * modal(rng, [(2900, .006, .5)], n - int(.007 * SR), click_hz=4000, click_ms=.8)  # flap lands on the stop
    return x


def key(rng, soft=False):
    n = int(.12 * SR)
    x = modal(rng, [(2200, .025, .5), (3100, .015, .3)], n, click_hz=2500, click_ms=2.5, body=(120, .03, 1.0))
    return x * (.45 if soft else 1)


def place(events, maker, rng, total=None, gains=None):
    """events: list of times (s, relative). Returns buffer starting at time 0."""
    events = list(events)
    last = max(events) + .4
    n = int((total or last) * SR)
    buf = np.zeros(n)
    for i, t in enumerate(events):
        s = maker(rng)
        g = gains[i] if gains else 1.0
        i0 = int(t * SR)
        m = min(len(s), n - i0)
        if m > 0:
            buf[i0:i0 + m] += g * s[:m]
    return buf


def whoosh(rng, dur, peak_at, f0, f1, f2, width_oct=0.9):
    """band-passed noise; the band centre glides f0 -> f1 (at peak) -> f2; level peaks at peak_at (0..1)."""
    n = int(dur * SR); N = 2048; H = 256
    noise = rng.normal(0, 1, n + N)
    out = np.zeros(n + N); win = np.hanning(N); norm = np.zeros(n + N)
    freqs = np.fft.rfftfreq(N, 1 / SR); lf = np.log2(np.maximum(freqs, 1))
    for s in range(0, n, H):
        u = s / n
        if u < peak_at:
            fc = f0 * (f1 / f0) ** (u / peak_at)
        else:
            fc = f1 * (f2 / f1) ** ((u - peak_at) / (1 - peak_at))
        mask = np.exp(-0.5 * ((lf - np.log2(fc)) / (width_oct / 2)) ** 2)
        seg = np.fft.irfft(np.fft.rfft(noise[s:s + N] * win) * mask)
        out[s:s + N] += seg * win; norm[s:s + N] += win ** 2
    out = out[:n] / np.maximum(norm[:n], 1e-3)
    t = np.arange(n) / n
    a = np.where(t < peak_at, (t / peak_at) ** 2.2, ((1 - t) / (1 - peak_at)) ** 1.6)
    return out * a


def inoutquint(u):
    u = np.clip(u, 0, 1)
    return np.where(u < .5, 16 * u ** 5, 1 - (-2 * u + 2) ** 5 / 2)


def crossings(t0, t1, v0, v1, ease, log=False, steps=None, offset=0.5):
    """times where an eased value track crosses each step boundary."""
    ts = np.linspace(t0, t1, 20000)
    u = ease((ts - t0) / (t1 - t0))
    if log:
        v = np.log10(v0) + (np.log10(v1) - np.log10(v0)) * u
    else:
        v = v0 + (v1 - v0) * u
    q = np.floor(v / steps + offset)  # the display rounds, so a tick lands half a step in
    return list(ts[1:][np.diff(q) != 0])


def score_tail(rng, dur=3.37, grain=0.42):
    raw = {}
    for s in ('keys', 'pad'):
        p = subprocess.run(['ffmpeg', '-nostats', '-loglevel', 'error', '-i', os.path.join(ROOT, 'assets/audio/score', s + '.flac'),
                            '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True)
        raw[s] = np.frombuffer(p.stdout, np.float32).astype(np.float64)
    src = raw['keys'] + raw['pad']
    a, b = int(148.0 * SR), int(148.9 * SR)
    n = int(dur * SR); g = int(grain * SR); w = np.hanning(g)
    out = np.zeros(n + g); norm = np.zeros(n + g)
    for s in range(0, n, g // 4):
        p = rng.integers(a, b - g)
        out[s:s + g] += src[p:p + g] * w; norm[s:s + g] += w
    out = out[:n] / np.maximum(norm[:n], 1e-3) * 1.0
    t = np.arange(n) / SR
    fade_in = np.clip(t / 0.35, 0, 1) ** 2
    fade_out = np.clip((dur - t) / 1.6, 0, 1) ** 1.5
    return out * fade_in * fade_out


def main():
    import sys; sys.path.insert(0, os.path.join(ROOT, 'tools', 'qa'))
    from cuetimes import place as place_cues
    P = place_cues(json.load(open(os.path.join(ROOT, 'cues.json'))))
    W = {}
    for lid, p in P.items():
        for w, s0, e0 in p['words']:
            W.setdefault(lid + '.' + w.strip('.,:“”…?!').lower(), s0)
    made = {}
    rng = lambda k: np.random.default_rng(abs(hash(k)) % 2**32 if False else sum(map(ord, k)) * 7919)

    # tiles and blocks
    made['tile_n02'] = place([0.0, 0.08], lambda r: tile(r), rng('n02'))                        # 12.07, 12.15
    made['paper_l20'] = place([0, .12, .24, 107.80 - 106.63], lambda r: paper(r), rng('l20'))   # from 106.63
    made['paper_l22'] = place([0, .08, .16, .24, .32, .40, .50], lambda r: paper(r), rng('l22'))  # from 116.10
    tw = [111.81, 112.95, 113.38, 113.76, 114.15, 114.69]
    made['block_tw'] = place([t - tw[0] for t in tw], lambda r: block(r), rng('tw'),
                             gains=[.7, .75, .8, .85, .9, 1.0])

    # split-flap ripples (l19 boards from 103.0; n30 boards from 133.7)
    def flaps(steps_a, steps_b, cells_a, cells_b, stagger, key_):
        ev, gn = [], []
        r = np.random.default_rng(len(key_) * 104729)
        for steps, cells in ((steps_a, cells_a), (steps_b, cells_b)):
            for s in steps:
                for c in range(cells):
                    if r.random() < 0.8:
                        ev.append(s + c * stagger); gn.append(r.uniform(.5, 1))
        t0 = min(ev)
        return place([e - t0 for e in ev], lambda r: flap_click(r), rng(key_), gains=gn)
    l19a = [103.0 + .2 * i for i in range(19)]; l19b = [103.1 + .2 * i for i in range(18)]
    made['flap_l19'] = flaps([s for s in l19a if s < 106.2], [s for s in l19b if s < 106.2], 18, 15, .012, 'flap_l19')  # the boards leave with the 106.2 whip
    ger, fre = W['N30.german'], W['N30.french']
    n30a = [133.7 + .15 * i for i in range(10)] + [ger - .15, fre + .75]
    n30b = [133.8 + .15 * i for i in range(10)] + [ger, fre + .9]
    made['flap_n30'] = flaps(n30a, n30b, 18, 15, .015, 'flap_n30')

    # typewriter, 27 characters at 30 cps from L19 'understand'
    text = 'I tied my boat at the dock.'
    r = np.random.default_rng(31)
    buf = np.zeros(int((len(text) / 30 + .4) * SR))
    for i, ch in enumerate(text):
        s = key(r, soft=ch == ' ') * r.uniform(.8, 1)
        i0 = int((i / 30 + r.normal(0, .004)) * SR); i0 = max(0, i0)
        buf[i0:i0 + len(s)] += s[:len(buf) - i0]
    made['type_l19'] = buf

    # counters: L01 value 1 -> 3.2e15, log, inoutquint, 2.13 -> 4.0 (display steps by ~x1.26 per tick, capped)
    tl = crossings(2.13, 4.0, 1, 3.2e15, inoutquint, log=True, steps=0.33)
    tl = [t for i, t in enumerate(tl)]
    made['counter_l01'] = place([t - 2.13 for t in tl], lambda r: flap_click(r), rng('c01'))
    # year 2026 -> 2017 between L18 'trail' and 'paper'+0.15
    ty = crossings(W['L18.trail'], W['L18.paper'] + .15, 2026, 2017, inoutquint, steps=1)
    made['counter_year'] = place([t - W['L18.trail'] for t in ty], lambda r: flap_click(r), rng('cy'))

    # whooshes: whip (0.5 s, peak where the outgoing panel is fastest) and camera push/pull
    made['whoosh_whip'] = whoosh(np.random.default_rng(7), .5, .45, 500, 2600, 900)
    made['whoosh_whip_b'] = whoosh(np.random.default_rng(8), .5, .45, 450, 2300, 800)
    made['whoosh_push'] = whoosh(np.random.default_rng(9), 1.5, .7, 250, 1400, 500, 1.1)
    made['whoosh_pull'] = whoosh(np.random.default_rng(10), 1.3, .6, 300, 1600, 350, 1.1)

    # month cube cascade: tiles land from humanity+1.6 over the 1.7 s stagger
    r = np.random.default_rng(2648)
    ev = sorted(r.beta(1.6, 2.2, 420) * 1.7)
    made['cascade_m2'] = place(ev, lambda r_: tile(r_) * r_.uniform(.15, .5), np.random.default_rng(11))


    # ---- review 4: sound for the jobs (46-74 s), the city (75-92 s) and the closing path (U4) ----
    # the search typed on the laptop: 'how far away is the moon?' at the typewriter node's own 28 cps from L09 'search'
    text = 'how far away is the moon?'
    r = np.random.default_rng(52)
    buf = np.zeros(int((len(text) / 28 + .4) * SR))
    for i, ch in enumerate(text):
        k_ = key(r, soft=ch == ' ') * r.uniform(.7, .95)
        i0 = max(0, int((i / 28 + r.normal(0, .004)) * SR)); buf[i0:i0 + len(k_)] += k_[:len(buf) - i0]
    made['type_l09'] = buf
    # the departures board: one flap per cell that changes, at the flap node's own 18 ms stagger, on both steps
    t1 = W['L13.read'] - .35
    a, b = 'Where is the station?', '\u00bfD\u00f3nde est\u00e1 la estaci\u00f3n?'
    ev, gn = [], []; r = np.random.default_rng(63)
    for i in range(max(len(a), len(b))):
        if (a[i] if i < len(a) else ' ') != ' ': ev.append(i * .018); gn.append(r.uniform(.55, 1))
        if (a[i] if i < len(a) else ' ') != (b[i] if i < len(b) else ' '): ev.append(t1 - 63.1 + i * .018); gn.append(r.uniform(.55, 1))
    made['flap_pt'] = place(ev, lambda r_: flap_click(r_), rng('flap_pt'), gains=gn)
    # physical power: an electric surge as the cold ribbons leave the stacks (mains buzz, odd harmonics, with crackle)
    r = np.random.default_rng(85); n = int(1.5 * SR); t = np.arange(n) / SR
    buzz = sum((1 / k) * np.sin(2 * np.pi * 100 * k * t + r.uniform(0, 6.28)) for k in (1, 2, 3, 5, 7, 9, 11))
    crack = np.zeros(n)
    for c in r.uniform(.05, 1.1, 40):
        i0 = int(c * SR); m = int(.004 * SR); crack[i0:i0 + m] += r.normal(0, 1, m) * np.exp(-np.arange(m) / (.0012 * SR))
    env_ = np.clip(t / .35, 0, 1) ** 1.5 * np.clip((1.5 - t) / 1.0, 0, 1) ** 1.3
    made['surge_phys'] = (hp(buzz, 80) * .6 + hp(crack, 1500) * .5) * env_
    # cognitive power: the whole city's network lighting street by street, heard as tokens landing all over the city
    r = np.random.default_rng(8917)
    ev = sorted(r.beta(1.3, 2.0, 360) * .8)
    made['cascade_cog'] = place(ev, lambda r_: tile(r_) * r_.uniform(.15, .45), np.random.default_rng(12))
    # U4: each ability cluster assembling on the path (ab0..ab4: 27..343 tokens, from 155.9 s, 0.32 s apart, 1 s + 0.35 s stagger)
    r = np.random.default_rng(1559); ev, gn = [], []
    for k_, cnt in enumerate((27, 64, 125, 216, 343)):
        m = min(cnt, 24 + 16 * k_)
        for x in r.beta(1.6, 2.2, m) * 1.35: ev.append(.32 * k_ + x); gn.append(r.uniform(.15, .45) * (.7 + .08 * k_))
    made['cascade_u4'] = place(ev, lambda r_: tile(r_), np.random.default_rng(13), gains=gn)

    made['score_tail'] = score_tail(np.random.default_rng(173))

    for k, v in made.items():
        write(k, v)
        print(f'{k:14s} {len(v)/SR:6.2f} s')
    json.dump({'counter_l01_ticks': len(tl), 'counter_year_ticks': [round(t, 3) for t in ty]},
              open(os.path.join(ROOT, 'qa', 'foley-events.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
