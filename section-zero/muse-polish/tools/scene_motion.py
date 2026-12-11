#!/usr/bin/env python3
"""
Annotation honoured: a node with "deliberateCut": "<why>" may switch its opacity in one frame (e.g. a
photo flash); the POP check skips it. Nothing else is exempt.
Generic motion evaluator + smoothness checks for muse-scene/2 files (a TOOL, not part of the player).

It re-implements the player's sampling rules (player.js: sample(), mapClock(), cues, shared tracks,
base+add signals, motionPath segment form) so a scene's motion can be inspected on the frame grid
without a browser. Nothing here knows about any particular film.

  python3 scene_motion.py SCENE.json [--from S] [--to S] [--verbose]

Checks (each reported with node path, frame and scene time):
  STOP-START   a motion channel (x, y, scale, angle, stretchX/Y, turn, pitch, pathProgress folded into
               x/y, and the combined x/y vector) slows to (near) zero for a short time between two moves in
               the SAME direction: e.g. per-axis "smooth" eases at in-between keys, or a parent clock
               hold/skip inside a move. A rest longer than --max-dwell (default 0.2 s) is a deliberate pause.
  KINK         x and y of the same node: one axis stops in the middle of a move while the other axis keeps
               travelling (per-axis intermediate keys that do not coincide).
  BACKSTEP     a channel reverses for 1-2 frames by a small amount inside a move in one direction (jitter).
  JUMP         a channel changes by far more in one frame than in the frames around it (a skip), while
               moving (clock skips).
  POP          an opacity track goes from <=0.1 to >=0.9 (or back) within one frame.
  GRADE-STEP   the stage grade changes by a visible amount within one frame (hold keys = splice steps).
"""
import json, math, sys, argparse, re, os

EASE = {'linear': lambda v: v, 'hold': lambda v: 1.0 if v >= 1 else 0.0, 'smooth': lambda v: v * v * (3 - 2 * v)}
MOTION = ['x', 'y', 'angle', 'scale', 'stretchX', 'stretchY', 'turn', 'pitch']
TRAVEL = {'xy': 1.5, 'x': 1.5, 'y': 1.5, 'scale': 0.01, 'angle': 0.5, 'stretchX': 0.01, 'stretchY': 0.01,
          'turn': 1.0, 'pitch': 1.0}
FLOOR = {'xy': 0.12, 'x': 0.12, 'y': 0.12, 'scale': 0.0008, 'angle': 0.04, 'stretchX': 0.0008,
         'stretchY': 0.0008, 'turn': 0.08, 'pitch': 0.08}


def _spline_m(K):
    # monotone cubic Hermite tangents (Fritsch-Butland), slope 0 at first/last key - same as player.js splineSample
    n = len(K); d = [(K[i + 1][1] - K[i][1]) / (K[i + 1][0] - K[i][0]) for i in range(n - 1)]; m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0: continue
        h0, h1 = K[i][0] - K[i - 1][0], K[i + 1][0] - K[i][0]; w1, w2 = 2 * h1 + h0, h1 + 2 * h0
        m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    return m


def sample_spline(K, t):
    if t <= K[0][0]: return K[0][1]
    if t >= K[-1][0]: return K[-1][1]
    if isinstance(K[0][1], list):
        return [sample_spline([[k[0], k[1][c]] for k in K], t) for c in range(len(K[0][1]))]
    m = _spline_m(K); i = 1
    while t > K[i][0]: i += 1
    t0, t1 = K[i - 1][0], K[i][0]; h = t1 - t0; u = (t - t0) / h
    return ((2 * u**3 - 3 * u**2 + 1) * K[i - 1][1] + (u**3 - 2 * u**2 + u) * h * m[i - 1]
            + (-2 * u**3 + 3 * u**2) * K[i][1] + (u**3 - u**2) * h * m[i])


def is_track(x):
    # a keyed track: [[t, v, ease], ...] or {"keys": [...], "interp": "spline"|"log"}
    if isinstance(x, dict): x = x.get('keys')
    return isinstance(x, list) and len(x) >= 2 and isinstance(x[0], list)


def sample(track, t, fallback):
    if track is None: return fallback
    if isinstance(track, (int, float)): return float(track)
    if isinstance(track, dict):
        if track.get('interp') == 'spline': return sample_spline(track['keys'], t) if track.get('keys') else fallback
        track = track.get('keys')   # interp "log" sampled linearly here: close enough for motion checks
    if not track: return fallback
    if t <= track[0][0]: return track[0][1]
    for i in range(1, len(track)):
        t1, v1 = track[i][0], track[i][1]
        mode = track[i][2] if len(track[i]) > 2 and track[i][2] else 'smooth'
        t0, v0 = track[i - 1][0], track[i - 1][1]
        if t <= t1:
            u = 0.0 if t1 == t0 else max(0.0, min(1.0, (t - t0) / (t1 - t0)))
            return v0 + (v1 - v0) * EASE.get(mode, EASE['smooth'])(u)
    return track[-1][1]


def map_clock(m, t):
    if not m: return t
    if t <= m[0][0]: return m[0][1] + (t - m[0][0])
    for i in range(1, len(m)):
        a, b = m[i - 1]; c, d = m[i]
        if t <= c: return b + (t - a) * (d - b) / (c - a) if c != a else d
    a, b = m[-1]
    return b + (t - a)


class Scene:
    def __init__(self, spec):
        self.spec = spec; self.cues = spec.get('cues', {}); self.shared = spec.get('tracks', {})
        self.fps = spec.get('fps', 30)

    def time(self, v, seen=()):
        if isinstance(v, (int, float)): return float(v)
        name, off = (v[0], v[1] if len(v) > 1 else 0) if isinstance(v, list) else (v, 0)
        if name not in self.cues or name in seen: raise KeyError('unresolved cue ' + str(name))
        return self.time(self.cues[name], seen + (name,)) + off

    def track(self, v):
        if isinstance(v, dict) and 'use' in v: return self.track(self.shared[v['use']])
        if isinstance(v, dict) and 'base' in v: return self.track(v['base'])  # signals ignored (deliberate procedural motion)
        if isinstance(v, dict) and 'keys' in v: return {'interp': v.get('interp'), 'keys': self.track(v['keys'])}
        if not isinstance(v, list): return v
        return [[self.time(k[0]), k[1]] + ([k[2]] if len(k) > 2 else []) for k in v]

    def nodes(self, n=None, path='', clocks=(), vis=None):
        """yield (path, node, resolved tracks, parent clock chain, own clock chain, visible frames)."""
        n = n or self.spec['root']
        if vis is None: vis = list(range(int(round(self.spec['duration'] * self.fps))))
        p = path + '/' + str(n.get('id'))
        sp = n.get('time')
        if sp:  # the player tests a node's span on its parent's local time
            s0, s1 = self.time(sp[0]), self.time(sp[1])
            vis = [f for f in vis if s0 <= local_time(clocks, f / self.fps) < s1]
        ck = clocks + ((tuple((self.time(a), b) for a, b in n['clock']),) if n.get('clock') else ())
        tr = {k: self.track(v) for k, v in (n.get('tracks') or {}).items()}
        yield p, n, tr, clocks, ck, vis
        if vis:
            for c in n.get('children', []):
                yield from self.nodes(c, p, ck, vis)


def seg_path(segs, p):
    p = max(0.0, min(1.0, p)); st = [0.0, 0.0]; lim = 0.0
    for s in segs:
        if p <= s['end']:
            q = (p - lim) / (s['end'] - lim) if s['end'] > lim else 1.0; u = 1 - q
            return [u ** 3 * st[k] + 3 * u * u * q * s['c1'][k] + 3 * u * q * q * s['c2'][k] + q ** 3 * s['to'][k] for k in (0, 1)]
        st = s['to']; lim = s['end']
    return list(st)


def local_time(chain, T):
    t = T
    for m in chain: t = map_clock(m, t)
    return t


def channels(scene, n, tr, ck_self, frames):
    """values per frame for each motion channel of node n (x/y include motionPath offsets)."""
    box = n.get('box') or [0, 0] + list(scene.spec['size'])
    out = {}
    ts = [local_time(ck_self, f / scene.fps) for f in frames]
    has_mp = bool(n.get('motionPath')) and isinstance(n.get('motionPath'), list)
    for k in MOTION:
        if k in tr and is_track(tr[k]):
            out[k] = [sample(tr[k], t, 0) for t in ts]
    if has_mp and isinstance(tr.get('pathProgress'), list):
        pts = [seg_path(n['motionPath'], sample(tr['pathProgress'], t, 0)) for t in ts]
        for i, k in enumerate(('x', 'y')):
            base = out.get(k) or [sample(tr.get(k), t, box[i]) for t in ts]
            out[k] = [b + q[i] for b, q in zip(base, pts)]
    return out


def runs(fr):
    out = []; cur = []
    for f in fr:
        if cur and f != cur[-1] + 1: out.append(cur); cur = []
        cur.append(f)
    if cur: out.append(cur)
    return out


def analyse_channel(name, v, frames, max_dwell_f, hits, where, fps):
    if len(v) < 5: return
    d = [v[i + 1] - v[i] for i in range(len(v) - 1)]
    a = [abs(x) for x in d]
    floor = FLOOR.get(name, 0.12); travel = TRAVEL.get(name, 1.5)
    W = 18
    n = len(d)
    i = 1
    reported = set()
    while i < n - 1:
        # candidate dip: local minimum region
        if a[i] <= a[i - 1] and a[i] <= a[i + 1]:
            j = i
            while j + 1 < n and a[j + 1] <= max(a[i], floor * 0.25) * 1.0001 + 1e-12 and a[j + 1] <= a[i] + floor * 0.25: j += 1
            dwell = j - i + 1
            lo, hi = max(0, i - W), min(n, j + 1 + W)
            before = d[lo:i]; after = d[j + 1:hi]
            if before and after:
                pb = max(before, key=abs); pa = max(after, key=abs)
                sb = sum(before); sa = sum(after)
                peak = min(abs(pb), abs(pa))
                if (peak >= floor and abs(sb) >= travel and abs(sa) >= travel and sb * sa > 0
                        and pb * pa > 0 and max(a[i:j + 1]) < 0.3 * peak and dwell <= max_dwell_f):
                    key = (i // 6)
                    if key not in reported:
                        reported.add(key)
                        hits.append(('STOP-START', where, name, frames[i], frames[i] / fps,
                                     f'speed {max(a[i:j+1]):.3g}/frame vs {peak:.3g} around it, {dwell} frame(s), same direction'))
                # backstep: dip that reverses sign briefly
                if (peak >= floor and abs(sb) >= travel and abs(sa) >= travel and sb * sa > 0 and dwell <= 2
                        and any(x * sb < 0 and abs(x) > 1e-6 * max(1, peak) and abs(x) >= 0.02 * peak for x in d[i:j + 1])):
                    hits.append(('BACKSTEP', where, name, frames[i], frames[i] / fps,
                                 f'reverses by {min(d[i:j+1], key=lambda x: x*sb):.3g} inside a move of {peak:.3g}/frame'))
            i = j + 1
        else:
            i += 1
    # jumps: one-frame step > 4x the larger neighbour while the channel is moving both sides
    for i in range(2, n - 2):
        nb = max(a[i - 2], a[i - 1], a[i + 1], a[i + 2])
        if a[i] > 4 * nb and nb >= floor and a[i] >= 4 * floor:
            hits.append(('JUMP', where, name, frames[i], frames[i] / fps, f'step {d[i]:.3g} vs neighbours <= {nb:.3g}'))


def check(spec, t_from=None, t_to=None, max_dwell=0.2, verbose=False):
    sc = Scene(spec); fps = sc.fps
    F = int(round(spec['duration'] * fps))
    f0 = int(round((t_from or 0) * fps)); f1 = min(F - 1, int(round(t_to * fps)) if t_to else F - 1)
    hits = []
    for path, n, tr, ck_parent, ck_self, vis in sc.nodes():
        motion_keys = [k for k in MOTION + ['pathProgress'] if is_track(tr.get(k))]
        op = tr.get('opacity')
        if not motion_keys and not is_track(op): continue
        fr = [f for f in vis if f0 <= f <= f1]
        if not fr: continue
        for run in runs(fr):
            if motion_keys:
                ch = channels(sc, n, tr, ck_self, run)
                for k, v in ch.items(): analyse_channel(k, v, run, int(max_dwell * fps), hits, path, fps)
                if 'x' in ch and 'y' in ch:
                    xs, ys = ch['x'], ch['y']
                    # combined vector: speed dips with direction kept (projected on the move direction)
                    sp_ = [math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(len(xs) - 1)]
                    W = 18; i = 1; md = int(max_dwell * fps)
                    while i < len(sp_) - 1:
                        if not (sp_[i] <= sp_[i - 1] and sp_[i] <= sp_[i + 1]): i += 1; continue
                        j = i
                        while j + 1 < len(sp_) - 1 and sp_[j + 1] <= sp_[i] + FLOOR['xy'] * 0.25: j += 1
                        lo2, hi2 = max(0, i - W), min(len(sp_), j + 1 + W)
                        if i - lo2 >= 2 and hi2 - j - 1 >= 2:
                            vb = (xs[i] - xs[lo2], ys[i] - ys[lo2]); va = (xs[hi2] - xs[j + 1], ys[hi2] - ys[j + 1])
                            nb, na = math.hypot(*vb), math.hypot(*va)
                            pk = min(max(sp_[lo2:i]), max(sp_[j + 1:hi2]))
                            if nb >= 1.5 and na >= 1.5 and pk >= FLOOR['xy'] and max(sp_[i:j + 1]) < 0.3 * pk and j - i + 1 <= md:
                                cos = (vb[0] * va[0] + vb[1] * va[1]) / (nb * na)
                                if cos > 0.5:
                                    hits.append(('STOP-START', path, 'xy', run[i], run[i] / fps, f'xy speed {sp_[i]:.3g} vs {pk:.3g}, {j-i+1} frame(s), direction kept (cos {cos:.2f})'))
                        i = j + 1
                    # kink: one axis nearly stops while the other is moving fast, mid-move for both
                    for ax, ot in (('x', ys), ('y', xs)):
                        v = ch[ax]; d = [v[i + 1] - v[i] for i in range(len(v) - 1)]; do = [ot[i + 1] - ot[i] for i in range(len(ot) - 1)]
                        for i in range(3, len(d) - 3):
                            if abs(d[i]) < 0.15 * max(abs(d[i - 3]), abs(d[i + 3])) and d[i - 3] * d[i + 3] > 0 \
                                    and min(abs(d[i - 3]), abs(d[i + 3])) >= FLOOR['xy'] and abs(do[i]) >= 0.5 and abs(do[i]) > 3 * abs(d[i]):
                                hits.append(('KINK', path, ax, run[i], run[i] / fps, f'{ax} stops ({d[i]:.3g}) while the other axis moves {do[i]:.3g}/frame'))
            if is_track(op) and not n.get('deliberateCut'):
                ts = [local_time(ck_self, f / fps) for f in run]
                ov = [sample(op, t, 1) for t in ts]
                for i in range(len(ov) - 1):
                    lo_, hi_ = min(ov[i], ov[i + 1]), max(ov[i], ov[i + 1])
                    if lo_ <= 0.1 and hi_ >= 0.9:
                        hits.append(('POP', path, 'opacity', run[i + 1], run[i + 1] / fps, f'{ov[i]:.2f} -> {ov[i+1]:.2f} in one frame'))
    g = spec.get('grade') or {}
    if g.get('keys'):
        gk = [[sc.time(k[0]), k[1]] + ([k[2]] if len(k) > 2 else []) for k in g['keys']]
        prev = None
        for f in range(f0, f1 + 1):
            T = f / fps
            m = [sample([[k[0], k[1][i]] + k[2:] for k in gk], T, 0) for i in range(20)]
            if prev is not None:
                dm = max(abs(m[i] - prev[i]) for i in (0, 4, 6, 9, 12, 14))
                if dm > 0.002:
                    # one-frame change that is part of a long smooth transition is fine: compare to neighbours
                    hits.append(('GRADE-STEP', '/grade', 'matrix', f, T, f'max coeff change {dm:.4f} in one frame'))
            prev = m
        # collapse consecutive small grade changes from deliberate linear transitions (<= 0.004/frame over >=8 frames)
        out = []; gs = [h for h in hits if h[0] == 'GRADE-STEP']
        for h in gs:
            nbrs = [x for x in gs if abs(x[3] - h[3]) <= 4 and x is not h]
            if len(nbrs) >= 6 and float(h[5].split()[3]) < 0.006: continue
            out.append(h)
        hits = [h for h in hits if h[0] != 'GRADE-STEP'] + out
    return hits


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('scene'); ap.add_argument('--from', dest='t0', type=float)
    ap.add_argument('--to', dest='t1', type=float); ap.add_argument('--max-dwell', type=float, default=0.2)
    ap.add_argument('--json'); ap.add_argument('--kinds')
    a = ap.parse_args()
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'system', 'capture')); import scene_include
    spec = scene_include.load(a.scene)
    hits = check(spec, a.t0, a.t1, a.max_dwell)
    if a.kinds: hits = [h for h in hits if h[0] in a.kinds.split(',')]
    hits.sort(key=lambda h: (h[3], h[1]))
    for h in hits: print(f'{h[0]:<11} f{h[3]:>5} {h[4]:8.3f}s  {h[1]} [{h[2]}]  {h[5]}')
    from collections import Counter
    print('SMOOTHNESS', dict(Counter(h[0] for h in hits)), 'total', len(hits))
    if a.json: json.dump(hits, open(a.json, 'w'), indent=0)
    sys.exit(1 if hits else 0)


if __name__ == '__main__':
    main()
