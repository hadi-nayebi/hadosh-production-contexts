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

def chalk_text(id_, text, strokes, size, at, t0, cps=9.0, brush=None, tier='T1', time_end=None, tip=None):
    """Handwritten text as chalk `path` nodes (STANDARDS L4): each glyph's pen strokes from tools/strokes.py,
    scaled to `size` (u, font size), drawn one after another at `cps` characters per second, in writing order.
    `strokes` is the loaded strokes JSON. Returns (nodes, end_time). Chalk writing obeys the text tiers: `size`
    must meet the tier's minimum (checked here, since paths aren't measured as text by the audit)."""
    mins = {k: v['min'] for k, v in VIDEO['standards']['text'].items()}
    assert size >= mins[tier], f'{id_}: chalk text {size} u below {tier} minimum {mins[tier]} u'
    G, x, t, nodes, k = strokes['glyphs'], at[0], t0, [], 0
    per_char = 1.0 / cps
    for ch in text:
        g = G.get(ch) or {'adv': 0.3, 'strokes': []}
        segs = g['strokes']; total = sum(sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 for a, b in zip(s, s[1:])) for s in segs) or 1
        for s in segs:
            L = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 for a, b in zip(s, s[1:]))
            dt = max(0.05, per_char * L / total)
            pts = [[R3(x + px * size), R3(at[1] + py * size)] for px, py in s]
            n = {'id': f'{id_}-s{k}', 'type': 'path', 'space': 'world', 'time': [R3(t), time_end or R3(t + 600)], 'points': pts,
                 'draw': [[R3(t), 0], [R3(t + dt), 1, 'linear']], 'brush': brush or {'width': 4.2, 'color': 'chalk', 'roughness': 0.35, 'grain': 0.55, 'substrokes': 3, 'seed': 4402 + k},
                 'strokeRole': 'primary', '_tier': tier}
            if tip: n['tip'] = tip
            nodes.append(n); t += dt + 0.03; k += 1   # a brief lift between strokes
        x += g['adv'] * size; t += 0.02
    return nodes, R3(t)
