"""Shared helpers for authoring unit direction files from cues.json.
Every readable label is measured with the real font files so layout limits (title-safe, sizes,
free regions) are checked when the JSON is written, not guessed."""
import json, os
from PIL import ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FONTS = os.path.join(ROOT, 'assets', 'fonts')
W, H = 1920, 1080
SAFE = (W*0.05, H*0.05, W*0.95, H*0.95)          # title-safe 90% (SMPTE ST 2046-1)
CREAM, AMBER, MUTED = '#F4E9D8', '#FF9A3C', '#CDBFAB'
SANS, MONO = 'Plex Sans', 'Plex Mono'
FACES = {(SANS,400):'IBMPlexSans-Regular.ttf',(SANS,500):'IBMPlexSans-Medium.ttf',(SANS,600):'IBMPlexSans-SemiBold.ttf',
         (SANS,700):'IBMPlexSans-Bold.ttf',(SANS,300):'IBMPlexSans-Light.ttf',(MONO,400):'IBMPlexMono-Regular.ttf',(MONO,500):'IBMPlexMono-Medium.ttf'}
SHADOW = ['rgba(0,0,0,0.55)', 18, 2]
cues = json.load(open(os.path.join(ROOT, 'cues.json')))
LINES = {l['id']: l for l in cues['lines']}

def word(line, i):
    """onset of the i-th word of a line (0-based), or of the first word equal to i if a string"""
    ws = LINES[line]['words']
    if isinstance(i, str):
        for w in ws:
            if w['w'] == i: return w['t']
        raise KeyError(f'{line}: {i}')
    return ws[i]['t']

def wend(line, i):
    ws = LINES[line]['words']
    if isinstance(i, str):
        for w in ws:
            if w['w'] == i: return w['e']
        raise KeyError(f'{line}: {i}')
    return ws[i]['e']

_fc = {}
def measure(text, family, weight, size, tracking=0.0):
    k = (family, weight, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FONTS, FACES[(family, weight)]), size)
    f = _fc[k]
    w = f.getlength(text) + tracking*size*max(0, len(text)-1)
    l, t, r, b = f.getbbox(text, anchor='ls')      # ink extents relative to the baseline
    return w, -t, b

LABELS = []   # every readable label, for the QA layout check
KEEPOUT = []  # subject outlines that labels must not cover: {'name','poly':[[x,y]...],'t':[t0,t1]}
def text(words, at, size, color=CREAM, family=SANS, weight=500, align='left', time=None, fade=None,
         tier='primary', shadow=True, region=None, note=''):
    """words: [(text, t)]; at: baseline point. fade: (t_out, dur). Checks size tier, title-safe and region."""
    st = {'family': family, 'weight': weight, 'size': size, 'color': color, 'align': align, 'reveal': 0.45, 'rise': 0.25}
    if shadow: st['shadow'] = SHADOW
    full = ' '.join(w for w, _ in words)
    wdt, asc, desc = measure(full, family, weight, size)
    x0 = at[0] - (wdt/2 if align == 'center' else wdt if align == 'right' else 0)
    box = [x0, at[1]-asc, x0+wdt, at[1]+desc]
    mins = {'title': 80, 'primary': 63, 'secondary': 48}
    assert size >= mins[tier], f'{full}: {size}px under {tier} minimum'
    assert box[0] >= SAFE[0] and box[2] <= SAFE[2] and box[1] >= SAFE[1] and box[3] <= SAFE[3], f'{full}: outside title-safe {box}'
    if region: assert box[0] >= region[0] and box[2] <= region[2] and box[1] >= region[1] and box[3] <= region[3], f'{full}: outside region {region} {box}'
    parts = []; xx = x0; sp = measure(' ', family, weight, size)[0] if False else _fc[(family, weight, size)].getlength(' ')
    for w_, _ in words:
        ww, a_, d_ = measure(w_, family, weight, size); parts.append([round(xx, 1), round(at[1]-a_, 1), round(xx+ww, 1), round(at[1]+d_, 1)]); xx += ww + sp
    t0 = min(t for _, t in words)
    n = {'type': 'text', 'at': list(at), 'style': st, 'words': [{'text': w, 't': round(t, 3)} for w, t in words]}
    t1 = None
    if fade:
        t1 = fade[0] + fade[1]
        n['tracks'] = {'opacity': [[fade[0], 1], [t1, 0, 'in']]}
    n['time'] = [round(t0 - 0.01, 3), round(t1 if t1 else 1e4, 3)]
    LABELS.append({'text': full, 'box': [round(v, 1) for v in box], 'parts': parts, 'size': size, 'tier': tier, 't': [round(t0, 3), round(t1, 3) if t1 else None], 'note': note, 'color': color})
    return n

def shift(n, dt):
    """Inverse of the page's unit merge (engine/index.html shift): film time -> unit time."""
    if isinstance(n, list): return [shift(x, dt) for x in n]
    if not isinstance(n, dict): return n
    o = {}
    for k, v in n.items():
        if k in ('time', 'start'): o[k] = [round(x+dt, 4) for x in v] if isinstance(v, list) else round(v+dt, 4)
        elif k == 'tracks': o[k] = {tk: ([[round(key[0]+dt, 4)]+key[1:] for key in tv] if isinstance(tv, list) else tv) for tk, tv in v.items()}
        elif k == 'words': o[k] = [dict(w, t=round(w['t']+dt, 4)) for w in v]
        elif k in ('layers', 'children', 'root'): o[k] = shift(v, dt)
        else: o[k] = v
    return o

def write(unit, direction):
    """Authoring scripts use film time (cue times). The file is written in unit time, so a unit can move
    in the film by changing its start in video.json alone."""
    t0 = direction.pop('start', 0.0)
    if t0: direction['root'] = shift(direction['root'], -t0)
    direction['film_start'] = t0
    d = os.path.join(ROOT, 'units', unit); os.makedirs(d, exist_ok=True)
    json.dump(direction, open(os.path.join(d, 'direction.json'), 'w'), indent=1)
    os.makedirs(os.path.join(ROOT, 'qa'), exist_ok=True)
    json.dump({'labels': LABELS, 'keepout': KEEPOUT}, open(os.path.join(ROOT, 'qa', f'labels-{unit}.json'), 'w'), indent=1)
    print(f'wrote units/{unit}/direction.json  ({len(LABELS)} labels checked)')
