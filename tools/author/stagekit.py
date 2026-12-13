"""Helpers shared by the stage-based units (U3, U4): camera sampling, text printed on objects in a
plate (authored in stage space, checked in screen space), plate images, token flocks, and the
rack-focus transition used inside the desk room."""
import math
from common import *

def quad_c(q): return [sum(p[0] for p in q)/4, sum(p[1] for p in q)/4]
def bbox(q): xs = [p[0] for p in q]; ys = [p[1] for p in q]; return [min(xs), min(ys), max(xs), max(ys)]

def cam_at(keys, t):
    """Piecewise-linear read of an authored camera track (holds are flat); used for QA placement."""
    if t <= keys[0][0]: return keys[0][1]
    for (ta, a, *_), (tb, b, *_) in zip(keys, keys[1:]):
        if ta <= t <= tb: f = (t-ta)/(tb-ta or 1); return [a[i]+(b[i]-a[i])*f for i in range(3)]
    return keys[-1][1]

def to_screen(p, cam): return [(p[0]-960-cam[0])*cam[2]+960, (p[1]-540-cam[1])*cam[2]+540]

def stext(words, stage_at, size, color='#1E1A16', family=SANS, weight=500, align='center', fade=None, tier='primary',
          note='', shadow=False, card=None, cam=(0, 0, 1), until=None, on=None, group=None):
    """Text printed on an object in a plate. Authored in stage space; size, title-safe and fit inside
    the object's face (`card`, a stage-space quad, 6% margin) are checked at camera `cam`."""
    z = cam[2]; scr = to_screen(stage_at, cam)
    n = text(words, (round(scr[0], 1), round(scr[1], 1)), round(size*z), color, family, weight, align, fade=fade, tier=tier, shadow=shadow, note=note)
    n['at'] = [round(stage_at[0], 1), round(stage_at[1], 1)]; n['style']['size'] = size
    if card:
        lb = LABELS[-1]['box']; sq = [to_screen(p, cam) for p in card]
        xs = [p[0] for p in sq]; ys = [p[1] for p in sq]
        mx = 0.06*(max(xs)-min(xs)); my = 0.06*(max(ys)-min(ys))
        assert min(xs)+mx <= lb[0] and lb[2] <= max(xs)-mx and min(ys)+my <= lb[1] and lb[3] <= max(ys)-my, f'{note}: text {lb} spills off its face {[min(xs),min(ys),max(xs),max(ys)]}'
    LABELS[-1]['ref_cam'] = [round(v, 4) for v in cam]   # the camera this label's box was measured at; tools/qa/drift.py follows the real camera from there
    if until: LABELS[-1]['t'][1] = round(until, 3)
    if on: LABELS[-1]['on'] = on
    if group: LABELS[-1]['group'] = group
    return n

def baseline_for(textline, size, cy, family=SANS, weight=500):
    """Baseline that centres the ink of a line vertically on cy."""
    _, asc, desc = measure(textline, family, weight, size)
    return cy + (asc - desc)/2

def img(asset, box, depth=1.0, **kw):
    d = {'type': 'image', 'asset': asset, 'box': box, 'depth': depth}; d.update(kw); return d

TOKEN = dict(type='flock', asset='tile', streak=3, streakColor='rgba(255,160,60,0.45)', orient=0)
def flock(path, t0, t1, count, size, spread, speed, **kw):
    d = dict(TOKEN); d.update({'path': path, 'count': count, 'size': size, 'spread': spread, 'speed': speed, 'time': [t0, t1]}); d.update(kw); return d

def arc(a, b, depth, n=28, up=False):
    """A quadratic arc from a to b that sags by `depth` px (below, or above with up=True)."""
    mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2 + (-depth if up else depth)*2
    return [[round((1-u)**2*a[0]+2*(1-u)*u*mx+u*u*b[0], 1), round((1-u)**2*a[1]+2*(1-u)*u*my+u*u*b[1], 1)]
            for u in [i/n for i in range(n+1)]]

RACK = 14   # px of blur at the middle of a rack-focus change (the desk set is shot at f/1.4-2.8)
def rack_out(t, dur=0.5):
    """Tracks for the outgoing plate of a rack-focus change centred on t."""
    return {'opacity': [[t, 1], [t+dur/2, 0, 'in']], 'blur': [[t-dur/2, 0], [t+dur/2, RACK, 'in']]}
def rack_in(t, dur=0.5):
    return {'opacity': [[t-dur/2, 0], [t, 1, 'out']], 'blur': [[t-dur/2, RACK], [t+dur/2, 0, 'out']]}
def merge(*trs):
    o = {}
    for tr in trs:
        for k, v in tr.items(): o.setdefault(k, []).extend(v)
    return {k: sorted(v, key=lambda x: x[0]) for k, v in o.items()}
