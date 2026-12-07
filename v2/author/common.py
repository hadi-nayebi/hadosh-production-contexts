"""v2 authoring helpers. Cue times come from voice/words_v2.json (scratch now, measured takes later)."""
import json
W = json.load(open('/home/claude/q3d/voice/words_v2.json'))
def at(line, word, nth=1, off=0.0):
    k = 0
    for w, t in W[line]:
        if w.lower().strip('.,:;?!“”"').startswith(word.lower()):
            k += 1
            if k == nth: return round(t + off, 3)
    raise KeyError(f'{line}:{word}')
def start(line, off=0.0): return round(W[line][0][1] + off, 3)
def end(line, off=0.0): return round(W[line + '_end'] + off, 3)
def k(t, v, e='inOut'): return [round(t, 3), v, e]
class Frame:
    """a miniature authored in its own units, placed on the bench at origin p with uniform scale s"""
    def __init__(self, p, s): self.p, self.s = p, s
    def w(self, v): return [round(self.p[i] + self.s * v[i], 5) for i in range(3)]
TILE = {"face": "#f2a740", "ink": "#3b1c05", "font": "700 84px Inter Display", "glow": "#ff8a1e", "edge": "#d9801c", "tint": "#ffffff",
        "depth": 0.24, "bevel": 0.08, "roughness": 0.22, "env": 1.6}
CARD = {"paper": "#e6d8bd", "ink": "#141210", "family": "Inter Display", "weight": 600}

import math
def cam_at(pos, tgt, t):
    """camera position and target at time t from key lists (linear interpolation is enough for placement)"""
    def ev(keys):
        ks = sorted(keys, key=lambda x: x[0])
        if t <= ks[0][0]: return ks[0][1]
        for a, b in zip(ks, ks[1:]):
            if a[0] <= t <= b[0]:
                u = (t - a[0]) / max(1e-6, b[0] - a[0]); return [a[1][i] + (b[1][i] - a[1][i]) * u for i in range(3)]
        return ks[-1][1]
    return ev(pos), ev(tgt)

def place(pos, tgt, t, sx, sy, d, fov=30, aspect=16 / 9, floor=0.0):
    """a point at screen position (sx, sy in -1..1) and distance d along the camera's view at time t;
    returns world position, yaw (deg) facing the camera, and the pole length down to the floor"""
    P, T = cam_at(pos, tgt, t)
    f = [T[i] - P[i] for i in range(3)]; n = math.sqrt(sum(v * v for v in f)); f = [v / n for v in f]
    r = [-f[2], 0, f[0]]; rn = math.sqrt(r[0] ** 2 + r[2] ** 2); r = [r[0] / rn, 0, r[2] / rn]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    th = math.tan(math.radians(fov / 2))
    w = [P[i] + d * (f[i] + sx * th * aspect * r[i] + sy * th * u[i]) for i in range(3)]
    yaw = math.degrees(math.atan2(P[0] - w[0], P[2] - w[2]))
    return [round(v, 4) for v in w], round(yaw, 2), round(max(0.0, w[1] - floor), 4)

def pcard(id_, text, pos, tgt, show, hide, sx=0.0, sy=-0.42, d=0.5, rel=0.045, floor=0.0, at_t=None, **kw):
    """a printed card on a wooden pole, placed where the camera will see it (screen sx, sy at distance d),
    facing the camera; text line height = rel * d (0.045 d is about 8% of frame height at 30 degrees)"""
    # place where the camera is for most of the card's life, and keep it inside title-safe width
    if at_t is None: at_t = (show + hide) / 2 if hide else show + 0.8
    sx = max(-0.32, min(0.32, sx))
    w, yaw, _ = place(pos, tgt, at_t, sx, sy, d)
    h = rel * d; nl = text.count('\n') + 1; Hc = h * (nl + 0.72)
    p = [w[0], round(w[1] - Hc / 2, 4), w[2]]; pole = round(max(0.0, p[1] - floor), 4)
    tr = {"p.show": [k(0, 0), k(show - 0.05, 0), k(show + 0.45, 1, 'linear')] + ([k(hide, 1), k(hide + 0.35, 0, 'linear')] if hide else [])}
    o = {"id": id_, "type": "card", "text": text, "height": round(h, 4), "p": p, "r": [0, yaw, 0], "pole": pole, "stand": False, **CARD, **kw, "tracks": tr}
    return o
