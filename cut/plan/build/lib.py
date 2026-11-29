"""Shared helpers for the r3 unit builders (authoring aid; the unit JSON they write is the record).

Builders read the measured voice timing (plan/beats.json) and the film placement (plan/timeline.json),
so a new take re-times every shot tied to it. Times passed to a unit are unit-relative.
"""
import json
from pathlib import Path
from PIL import ImageFont

CUT = Path(__file__).resolve().parents[2]
BEATS = json.loads((CUT / 'plan/beats.json').read_text())['clips']
TL = json.loads((CUT / 'plan/timeline.json').read_text())['clips']
VIDEO = json.loads((CUT / 'video.json').read_text())
W, H = VIDEO['frame']
HERO = VIDEO['character']['hero']   # the recurring character's look (STANDARDS I13, PLAN §1 character)
def hero_dot(zoom=1.0, screen=False):   # a hero dot's look: core and glow in effective units (I13). screen=True holds that size whatever the camera does (a world-space hero under a push)
    if screen: return {'role': 'hero', 'screenSize': True, 'radius': HERO['core'], 'fill': HERO['color'], 'halo': {'radius': HERO['glow'], 'color': HERO['color'], 'alpha': HERO['glowAlpha']}}
    return {'role': 'hero', 'radius': round(HERO['core'] / zoom, 3), 'fill': HERO['color'], 'halo': {'radius': round(HERO['glow'] / zoom, 3), 'color': HERO['color'], 'alpha': HERO['glowAlpha']}}
def hero_swarm():         # a swarm hero's look: the compiler draws its core at size/2 + 0.3 u (I13)
    return {'size': round(2 * (HERO['core'] - 0.3), 3), 'coreColor': HERO['color'], 'haloColor': HERO['color'], 'haloRadius': HERO['glow'], 'glowAlpha': HERO['glowAlpha'], 'blend': HERO['blend']}
FONT_FILES = {tok: CUT / f for tok, f in VIDEO['fonts'].items()}
R3 = lambda x: round(x, 3)


class Unit:
    """A unit placed at film time `start`; converts film times to unit times."""
    def __init__(self, uid, start, end):
        self.id, self.start, self.end = uid, start, end
    def t(self, film):  # film seconds -> unit seconds
        return R3(film - self.start)
    @property
    def duration(self): return R3(self.end - self.start)


def speech(cid):   # film [start, end] of a clip's voiced span
    c = TL[cid]; return c['speechStart'], c['speechEnd']

def word(cid, w, nth=1):  # film time of the nth occurrence of a word in a clip
    k = 0
    for x in BEATS[cid]['words']:
        if x['word'].strip('.,:;?!').lower() == w.lower():
            k += 1
            if k == nth: return R3(TL[cid]['at'] + x['t'])
    raise KeyError(f'{w} not in {cid}')

def words(cid):  # [(word, film time)]
    return [(x['word'], R3(TL[cid]['at'] + x['t'])) for x in BEATS[cid]['words']]

def clip(unit, cid, bus, base='../../', **kw):
    """Audio clip from the timeline. `at` is the film time of clip-local 0 (= the clip's 'from')."""
    b = BEATS[cid]; c = {'id': cid, 'asset': base + b['asset'] if not b['asset'].startswith('../') else b['asset'],
                         'at': unit.t(TL[cid]['at']), 'gain_dB': 0, 'bus': bus}
    if b.get('from') is not None: c['from'] = b['from']
    if b.get('to') is not None: c['to'] = b['to']
    c.update(kw); return c

def text_width(font_tok, size, s):
    f = ImageFont.truetype(str(FONT_FILES[font_tok]), 200)
    return f.getlength(s) * size / 200

def depth_project(world_at, world_size, d, cam, rest=(W / 2, H / 2)):
    """Screen box of a depth-d world box under camera cam = (x, y, zoom) (same math as the compiler)."""
    z = 1 + (cam[2] - 1) / d; cx = rest[0] + (cam[0] - rest[0]) / d; cy = rest[1] + (cam[1] - rest[1]) / d
    return [R3((world_at[0] - cx) * z + W / 2), R3((world_at[1] - cy) * z + H / 2)], [R3(world_size[0] * z), R3(world_size[1] * z)]

def depth_unproject(screen_at, screen_size, d, cam, rest=(W / 2, H / 2)):
    """World box at depth d that appears at the given screen box under camera cam."""
    z = 1 + (cam[2] - 1) / d; cx = rest[0] + (cam[0] - rest[0]) / d; cy = rest[1] + (cam[1] - rest[1]) / d
    return [R3((screen_at[0] - W / 2) / z + cx), R3((screen_at[1] - H / 2) / z + cy)], [R3(screen_size[0] / z), R3(screen_size[1] / z)]

def write(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=1) + '\n')

def chalk_text(id_, text, strokes, size, at, t0, cps=9.0, brush=None, tier='T1', time_end=None, tip=None, zoom=1.0):
    """Handwritten text as chalk `path` nodes (STANDARDS L4): each glyph's pen strokes from tools/strokes.py,
    scaled to `size` (u, font size), drawn one after another at `cps` characters per second, in writing order.
    `strokes` is the loaded strokes JSON. Returns (nodes, end_time). Chalk writing obeys the text tiers: `size`
    must meet the tier's minimum (checked here, since paths aren't measured as text by the audit)."""
    mins = {k: v['min'] for k, v in VIDEO['standards']['text'].items()}
    # `zoom`: the camera zoom while the text is on screen (world-space chalk); the tier applies to size x zoom
    assert size * zoom >= mins[tier] - 1e-6, f'{id_}: chalk text {size} u x zoom {zoom} below {tier} minimum {mins[tier]} u'
    # The whole text takes len(text) / cps seconds, lifts included, so `cps` is the rate the viewer sees (the
    # narration sets it: PLAN 4.1 writes "predict the next word" between "one" and "another", 2.3 s). Pen-up time
    # (stroke lifts and letter gaps) is IN_AIR of the total, shared equally; pen-down time is shared by stroke length.
    # IN_AIR 0.25: handwriting kinematics measure "in-air" (pen-up) time as a sizeable share of writing time
    # (Rosenblum, Parush & Weiss 2003); 25% is this cut's working value, to be checked by eye at review.
    G = strokes['glyphs']; seglen = lambda s: sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 for a, b in zip(s, s[1:]))
    glyphs = [G.get(ch) or {'adv': 0.3, 'strokes': []} for ch in text]
    n_str = sum(len(g['strokes']) for g in glyphs); L_all = sum(seglen(s) for g in glyphs for s in g['strokes']) or 1
    IN_AIR = 0.25; total = len(text) / cps; pen = total * (1 - IN_AIR); lift = total * IN_AIR / (n_str + len(text))
    x, t, nodes, k = at[0], t0, [], 0
    for g in glyphs:
        for s in g['strokes']:
            dt = pen * seglen(s) / L_all
            pts = [[R3(x + px * size), R3(at[1] + py * size)] for px, py in s]
            n = {'id': f'{id_}-s{k}', 'type': 'path', 'space': 'world', 'time': [R3(t), time_end or R3(t + 600)], 'points': pts,
                 'draw': [[R3(t), 0], [R3(t + dt), 1, 'linear']], 'brush': brush or {'width': 4.2, 'color': 'chalk', 'roughness': 0.35, 'grain': 0.55, 'substrokes': 3, 'seed': 4402 + k},
                 'strokeRole': 'primary', 'tier': tier, 'textOf': id_, 'textSize': R3(size)}   # measured as one readable text (T1-T6)
            if tip: n['tip'] = tip
            nodes.append(n); t += dt + lift; k += 1   # pen lifts between strokes
        x += g['adv'] * size; t += lift
    return nodes, R3(t)

def img_src(unit_dir, id_):
    """The image asset entry for an id, at whatever extension it was delivered with (opaque plates may be .jpg;
    see tools/intake.py). unit_dir is the unit's folder, e.g. 'units/02-work'."""
    from pathlib import Path
    d = Path(__file__).resolve().parents[2] / unit_dir / 'assets/img'
    hits = sorted(d.glob(f'{id_}.*'))
    assert hits, f'no image file for {id_} in {d}'
    return {'src': f'assets/img/{hits[0].name}', 'kind': 'image'}

def wav_level(path, window=0.4, lo=None):
    """(duration s, loudest short-term level dBFS): RMS over `window` s after a 100 Hz high-pass, the same
    approximation of short-term loudness tools/audioqa.py uses. Builders set effect gains from measured levels
    rather than by ear (explainer-audio-mix §1). `lo`: measure the clip as played through a clip `filter`
    {lo} (tools/mix.py's 24 dB/octave high-pass), so the gain is set on what is heard."""
    import wave, numpy as np
    from pathlib import Path
    p = Path(__file__).resolve().parents[2] / path if not str(path).startswith('/') else Path(path)
    with wave.open(str(p)) as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes(); raw = w.readframes(n)
    x = np.frombuffer(raw, dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float64) / {2: 32768, 4: 2147483648}[sw]
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    if lo:
        X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / sr); x = np.fft.irfft(X / (1 + (lo / np.maximum(f, 1)) ** 4), len(x))
    a = np.exp(-2 * np.pi * 100 / sr); y = np.empty_like(x); prev_x = prev_y = 0.0
    for i, v in enumerate(x): prev_y = a * (prev_y + v - prev_x); prev_x = v; y[i] = prev_y
    L = max(1, int(window * sr)); c = np.concatenate([[0], np.cumsum(y * y)])
    ms = (c[L:] - c[:-L]) / L if len(y) > L else np.array([np.mean(y * y)])
    return len(x) / sr, float(10 * np.log10(ms.max() + 1e-12))

# The score (music-r3, Codex) was composed against the timeline where L01's speech started at 9.76 s: its sections
# (swell into L01, stop at 80.2 s, ...) sit at those film times. Every clip after the cold open moves together, so
# the score is placed with one offset: music time = film time - MUSIC_SHIFT.
MUSIC_ASSET, MUSIC_COMPOSED_L01 = 'assets/audio/music-r3.wav', 9.76
MUSIC_SHIFT = R3(TL['L01']['speechStart'] - MUSIC_COMPOSED_L01)

def music_clip(unit, gain_dB, base='../../', **kw):
    """The score's span under a unit, aligned to the film (MUSIC_SHIFT). The level comes from audioqa's
    measurement against the unit's voice clips (A4: 22 dB under speech)."""
    start = max(unit.start, MUSIC_SHIFT)
    c = {'id': 'music', 'asset': base + MUSIC_ASSET, 'at': unit.t(start), 'from': R3(start - MUSIC_SHIFT), 'to': R3(unit.end - MUSIC_SHIFT),
         'gain_dB': gain_dB, 'bus': 'music'}
    c.update(kw); return c

MUSIC_KEYS_STEM = 'assets/audio/music-r3-keys.wav'   # the score's keys stem: its attacks mark the downbeats (A9)

def music_downbeat(t_src, window=0.35):
    """The score's downbeat nearest source time t_src (s): the steepest rise of the keys stem's envelope (2 ms
    hop, 8 ms smoothing) within +-window. Measured, so a splice lands on the attack, not on a guessed grid (A9)."""
    import wave, numpy as np
    with wave.open(str(CUT / MUSIC_KEYS_STEM)) as w:
        sr = w.getframerate(); a = max(0, int((t_src - window - 0.1) * sr)); w.setpos(a); n = int((2 * window + 0.2) * sr)
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768
    hop = int(sr * 0.002); e = np.sqrt(np.convolve(x ** 2, np.ones(4 * hop) / (4 * hop), 'same')[::hop]); de = np.diff(e)
    lo, hi = int(0.1 * sr / hop), int((2 * window + 0.1) * sr / hop)
    return R3(a / sr + (lo + int(np.argmax(de[lo:hi]))) * hop / sr)

def music_bar_repeat(unit, gain_dB, bar, gainTrack=None, xfade=0.02, tailFade=1.5, base='../../'):
    """The unit's score span with one whole bar played twice (A9), so everything after the repeat lands one bar
    later. bar = (d0, d1), measured source downbeats. Two clips: the first ends on the downbeat d1, the second
    re-enters at d0, crossfaded over `xfade` s ending on the attack (inside premasking). gainTrack keys are in
    unit-clip seconds and are re-based for the second clip. The tail fades over `tailFade` s where the unit ends
    before the score's own decay does."""
    d0, d1 = bar; start = max(unit.start, MUSIC_SHIFT); src0 = R3(start - MUSIC_SHIFT); at0 = unit.t(start)
    at_splice = R3(at0 + (d1 - src0))                                 # where d1 falls in unit time
    a = {'id': 'music', 'asset': base + MUSIC_ASSET, 'at': at0, 'from': src0, 'to': d1, 'fadeOut': xfade, 'gain_dB': gain_dB, 'bus': 'music', '_rule': 'A9 (splice), A4 (level)'}
    b = {'id': 'music-2', 'asset': base + MUSIC_ASSET, 'at': R3(at_splice - xfade), 'from': R3(d0 - xfade),
         'to': R3(unit.end - MUSIC_SHIFT - (d1 - d0)), 'fadeIn': xfade, 'fadeOut': tailFade, 'gain_dB': gain_dB, 'bus': 'music', '_rule': 'A9 (splice, tail), A4 (level)'}
    if gainTrack:
        a['gainTrack'] = gainTrack; b['gainTrack'] = [[R3(q - b['at']), db] for q, db in gainTrack]
    return [a, b]

def clip_level(cid):
    """Loudest short-term level (dBFS, 400 ms) of a narration clip as played: its own file, or its span of the master
    (the same measure as wav_level, so effect gains set against it compare like with like)."""
    import wave, tempfile
    b = BEATS[cid]; path = b['asset'].replace('../../', '')
    if b.get('from') is None: return wav_level(path)[1]
    with wave.open(str(CUT / path)) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth(); w.setpos(int(b['from'] * sr)); raw = w.readframes(int((b['to'] - b['from']) * sr))
    tmp = tempfile.NamedTemporaryFile(suffix='.wav', delete=False).name
    with wave.open(tmp, 'wb') as o: o.setnchannels(ch); o.setsampwidth(sw); o.setframerate(sr); o.writeframes(raw)
    return wav_level(tmp)[1]

def wav_peak(path):
    """Sample peak of a WAV in dBFS (cut-relative path)."""
    import wave, numpy as np
    from pathlib import Path
    with wave.open(str(Path(__file__).resolve().parents[2] / path)) as w:
        sw = w.getsampwidth(); x = np.frombuffer(w.readframes(w.getnframes()), dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float64) / {2: 32768, 4: 2147483648}[sw]
    return float(20 * np.log10(np.abs(x).max() + 1e-12))


def surface_margin(surface_png, place, quad, res=0.5):
    """STANDARDS I11: smallest distance (world u) from a mark's visible outline to the edge of the surface it is printed on.

    surface_png: the surface image (its alpha is the surface); place(u, v) -> world (x, y) for image fractions u, v in [0, 1],
    the surface's placement at the moment checked; quad: four world points of the mark's visible outline, in order.
    Returns a negative number if any part of the outline leaves the surface."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    A = np.asarray(Image.open(CUT / surface_png))[..., 3] > 128; H, W = A.shape
    (x0, y0), (x1, y1) = place(0, 0), place(1, 1)
    xs, ys = np.arange(min(x0, x1), max(x0, x1), res), np.arange(min(y0, y1), max(y0, y1), res); X, Y = np.meshgrid(xs, ys)
    U, V = (X - x0) / (x1 - x0) * W, (Y - y0) / (y1 - y0) * H          # place() must be axis-aligned (scale and translate)
    ok = (U >= 0) & (U < W) & (V >= 0) & (V < H); inside = np.zeros(X.shape, bool); inside[ok] = A[V[ok].astype(int), U[ok].astype(int)]
    dist = ndimage.distance_transform_edt(inside) * res
    m = float('inf')
    for i in range(4):
        (ax, ay), (bx, by) = quad[i], quad[(i + 1) % 4]
        for f in np.linspace(0, 1, 60):
            x, y = ax + (bx - ax) * f, ay + (by - ay) * f; r, c = int((y - ys[0]) / res), int((x - xs[0]) / res)
            if not (0 <= r < dist.shape[0] and 0 <= c < dist.shape[1]) or not inside[r, c]: return -1.0
            m = min(m, dist[r, c])
    return m
