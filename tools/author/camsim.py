# Authoring aid: resolves cue references and samples the camera exactly as engine/world.js does (eased lines and the orbit-dolly),
# so camera moves can be measured before rendering: how fast the scene moves relative to its depth, how fast the view turns.
import json, re, math
ROOT = '/home/claude/q4/wt/'
def nrm(w): return re.sub(r'[^a-z0-9]', '', str(w).lower())
_C = None
def lines():
    global _C
    if _C is None: _C = {L['id']: L for L in json.load(open(ROOT + 'cues.json'))['lines']}
    return _C
def resolve(ref):
    if isinstance(ref, (int, float)): return float(ref)
    m = re.match(r'^@([A-Za-z][A-Za-z0-9]*)(?:\.([^#:+\-]+)(?:#(\d+))?)?(?::(start|end))?([+\-][\d.]+)?$', ref)
    if not m: raise ValueError(ref)
    L = lines()[m.group(1)]; off = L['place']['at'] - L['words'][0]['s']; add = float(m.group(5) or 0)
    if not m.group(2):
        return (L['place']['at'] if m.group(4) != 'end' else off + L['words'][-1]['e']) + add
    k = int(m.group(3) or 1)
    for w in L['words']:
        if nrm(w['w']) == nrm(m.group(2)):
            k -= 1
            if k == 0: return off + (w['e'] if m.group(4) == 'end' else w['s']) + add
    raise KeyError(ref)
def _glide(t, a=.25):
    V = 1/(1-a); f = lambda u: V*(u/2 - a/(2*math.pi)*math.sin(math.pi*u/a))
    return f(t) if t < a else 1 - f(1-t) if t > 1-a else V*(a/2 + t - a)
EASE = {'linear': lambda t: t, 'in': lambda t: t**3, 'out': lambda t: 1-(1-t)**3, 'inout': lambda t: 4*t**3 if t < .5 else 1-(-2*t+2)**3/2,
        'sine': lambda t: -(math.cos(math.pi*t)-1)/2, 'glide': lambda t: _glide(t), 'quint': lambda t: 1-(1-t)**5, 'inoutquint': lambda t: 16*t**5 if t < .5 else 1-(-2*t+2)**5/2,
        'hold': lambda t: 0}
def track(keys):
    k = sorted([[resolve(x[0]), x[1], x[2] if len(x) > 2 else 'inoutquint', x[3] if len(x) > 3 else None, x[4] if len(x) > 4 else None] for x in keys], key=lambda z: z[0])
    def at(t, tgt=None):
        if t <= k[0][0]: return k[0][1]
        for a, b in zip(k, k[1:]):
            if t <= b[0]:
                u = (t - a[0])/max(1e-9, b[0] - a[0]); e = EASE.get(b[2], EASE['inoutquint'])(u)
                if b[3] == 'dolly' and tgt:
                    ta, tb, tg = (b[4], b[4], b[4]) if b[4] else (tgt(a[0] + 1e-6), tgt(b[0]), tgt(t))
                    oa = [a[1][i]-ta[i] for i in range(3)]; ob = [b[1][i]-tb[i] for i in range(3)]
                    la, lb = math.hypot(*oa), math.hypot(*ob); ua = [x/la for x in oa]; ub = [x/lb for x in ob]
                    w = math.acos(max(-1, min(1, sum(ua[i]*ub[i] for i in range(3))))); d = la*(lb/la)**e
                    s0, s1 = ((1-e), e) if w < 1e-4 else (math.sin((1-e)*w)/math.sin(w), math.sin(e*w)/math.sin(w))
                    return [tg[i] + d*(s0*ua[i] + s1*ub[i]) for i in range(3)]
                return [a[1][i] + (b[1][i] - a[1][i])*e for i in range(3)]
        return k[-1][1]
    return at, [z[0] for z in k]
def camera(world):
    Tg, _ = track(world['camera']['target']); P0, ts = track(world['camera']['pos'])
    return (lambda t: P0(t, Tg)), Tg, ts
def feel(P, Tg, t0, t1, dt=1/30):
    """worst relative speed (per second, of the distance to the target) and worst turn rate (deg/s) between t0 and t1"""
    rel = turn = 0; t = t0; at = t0
    while t < t1 - 1e-9:
        p0, p1, q0, q1 = P(t), P(t+dt), Tg(t), Tg(t+dt)
        f0 = [q0[i]-p0[i] for i in range(3)]; f1 = [q1[i]-p1[i] for i in range(3)]; L0, L1 = math.hypot(*f0), math.hypot(*f1)
        r = math.dist(p0, p1)/dt/max(1.0, L0); c = sum(f0[i]*f1[i] for i in range(3))/(L0*L1)
        g = math.degrees(math.acos(max(-1, min(1, c))))/dt
        if r > rel: rel, at = r, t
        turn = max(turn, g); t += dt
    return rel, turn, at
