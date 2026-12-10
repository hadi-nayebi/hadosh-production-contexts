#!/usr/bin/env python3
"""Final round (Beats 001-035): motion and defect fixes, all as JSON edits.

  python3 tools/final_round_fixes.py            # base -> final
  base : system/scenes/section-zero-b001-035.json        (batch-7 record, never edited)
  final: system/scenes/section-zero-b001-035.final.json  (written by this script only)

Every change below is a plain edit of the scene JSON (keys, eases, layer order, grade keys, node
grades, opacity keys, signals, cues). Nothing is a pixel patch. Each fix function documents what it
changes, where (JSON path), and why; the list is mirrored in section-zero-b001-035.final.NOTES.md.

Conventions used by the fixes (documented once here):
  * "C1 resample": where a move was made of several eased keys (every key a stop) or of noisy
    per-frame measurements, the move is replaced by ONE continuous curve (monotone cubic through the
    original key points, or a smooth fit of the measurements, with zero speed only at the true start
    and end of the move) and written back as per-frame keys with "linear" segments. Same start, same
    end, same duration; the frame grid shows a single continuous move.
  * "path move": the 'anything' setting-tool exit (Hadi's example) uses the player's motionPath
    segment form: one cubic-Bezier path through the original points and ONE pathProgress track with a
    single smooth ease (no stops between points). x/y hold the start point; the path adds the offset.
  * Times inside clocked subtrees are local (node) times; helpers convert scene <-> local times.
"""
import os, json, math, copy, pathlib, sys, bisect

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCENES = ROOT / 'system' / 'scenes'
BASE = SCENES / 'section-zero-b001-035.json'
FINAL = SCENES / 'section-zero-b001-035.final.json'
FPS = 30
sys.path.insert(0, str(ROOT / 'tools'))
from scene_motion import sample, map_clock  # same sampling rules as player.js

LOG = []


def log(fix, path, what, why):
    LOG.append({'fix': fix, 'path': path, 'what': what, 'why': why})


# ---------------------------------------------------------------- tree helpers
def find(n, nid, parent=None):
    if n.get('id') == nid: return n, parent
    for c in n.get('children', []):
        r = find(c, nid, n)
        if r: return r
    return None


def node(s, nid):
    r = find(s['root'], nid)
    if not r: raise KeyError(nid)
    return r[0]


def parent_of(s, nid):
    return find(s['root'], nid)[1]


def chain_to(s, nid):
    """list of nodes from root to nid"""
    def rec(n, acc):
        acc = acc + [n]
        if n.get('id') == nid: return acc
        for c in n.get('children', []):
            r = rec(c, acc)
            if r: return r
    return rec(s['root'], [])


def tval(s, v, seen=()):
    if isinstance(v, (int, float)): return float(v)
    name, off = (v[0], v[1] if len(v) > 1 else 0) if isinstance(v, list) else (v, 0)
    return tval(s, s['cues'][name], seen + (name,)) + off


def clocks_for(s, nid, include_self=True):
    ch = chain_to(s, nid)
    if not include_self: ch = ch[:-1]
    return [[(tval(s, a), b) for a, b in n['clock']] for n in ch if n.get('clock')]


def to_local(s, nid, T, include_self=True):
    t = T
    for m in clocks_for(s, nid, include_self): t = map_clock(m, t)
    return t


def to_scene(s, nid, t_local, include_self=True, lo=0.0, hi=240.0):
    """invert the (monotone) clock chain by bisection"""
    a, b = lo, hi
    for _ in range(60):
        m = (a + b) / 2
        if to_local(s, nid, m, include_self) < t_local: a = m
        else: b = m
    return (a + b) / 2


def resolved(s, keys):
    return [[tval(s, k[0]), k[1]] + ([k[2]] if len(k) > 2 else []) for k in keys]


def r6(x): return round(x, 6)


# ---------------------------------------------------------------- curve helpers
def pchip(xs, ys):
    """monotone cubic (Fritsch-Carlson) through points; returns f(x) and df(x). End slopes 0."""
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0: m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(x):
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = bisect.bisect_right(xs, x) - 1; i = min(i, n - 2)
        t = (x - xs[i]) / h[i]
        h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t; h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f


def frame_times_local(s, nid, T0, T1, include_self=True):
    f0, f1 = int(math.ceil(T0 * FPS - 1e-6)), int(math.floor(T1 * FPS + 1e-6))
    return [(f, to_local(s, nid, f / FPS, include_self)) for f in range(f0, f1 + 1)]


def splice(track, t0, t1, newkeys):
    """replace keys with t0 < t <= t1 (local) by newkeys (already local, sorted)."""
    before = [k for k in track if k[0] <= t0 + 1e-9]
    after = [k for k in track if k[0] > t1 + 1e-9]
    return before + newkeys + after


def c1_resample(s, nid, chans, t0, t1, mode='through', ends=('rest', 'rest'), log_fix=None, why=''):
    """Replace the move of `chans` on node nid between local times t0..t1 by one continuous curve.
    mode 'through': monotone cubic through the existing key values at the existing key times (all
    channels' key times are merged so the axes share their in-between points).
    Written back as per-frame linear keys (frame grid of the scene)."""
    n = node(s, nid)
    T0, T1 = to_scene(s, nid, t0, False), to_scene(s, nid, t1, False)
    for ch in chans:
        tr = n['tracks'][ch]
        rk = resolved(s, tr)
        ks = [k for k in rk if t0 - 1e-9 <= k[0] <= t1 + 1e-9]
        xs = [t0] + [k[0] for k in ks if t0 + 1e-6 < k[0] < t1 - 1e-6] + [t1]
        ys = [sample(rk, x, 0) for x in xs]
        f = pchip(xs, ys)
        new = [[r6(t), r6(f(t)), 'linear'] for fr, t in frame_times_local(s, nid, T0, T1, False) if t0 + 1e-6 < t < t1 - 1e-6]
        new.append([r6(t1), r6(ys[-1]), 'linear'])
        n['tracks'][ch] = splice(rk, t0, t1, new)
    if log_fix: log(log_fix, nid + '.tracks.' + '/'.join(chans), f'C1 resample local {t0:.3f}-{t1:.3f} (scene {T0:.3f}-{T1:.3f})', why)


def smooth_fit(s, nid, chans, t0, t1, log_fix=None, why='', keep_points=None):
    """noisy per-frame data -> least-squares smooth curve: a minimum-jerk-like quintic blend between the
    values at t0 and t1 plus a low-order correction fitted to the data (keeps start/end exact, zero speed
    at both ends). keep_points: extra local times the curve must pass through (falls back to pchip)."""
    n = node(s, nid)
    T0, T1 = to_scene(s, nid, t0, False), to_scene(s, nid, t1, False)
    for ch in chans:
        rk = resolved(s, n['tracks'][ch])
        v0, v1 = sample(rk, t0, 0), sample(rk, t1, 0)
        fts = frame_times_local(s, nid, T0, T1, False)
        data = [(t, sample(rk, t, 0)) for _, t in fts]
        # basis: q(u) = v0 + (v1-v0)*mj(u) + sum c_k * u^2 (1-u)^2 * P_k(u)   (k=0..2)
        def mj(u): return u ** 3 * (10 - 15 * u + 6 * u * u)
        import numpy as np
        U = np.array([(t - t0) / (t1 - t0) for t, _ in data]); Y = np.array([y for _, y in data])
        base = v0 + (v1 - v0) * np.array([mj(u) for u in U])
        B = np.stack([U ** 2 * (1 - U) ** 2 * (U - 0.5) ** k for k in range(3)], 1)
        c, *_ = np.linalg.lstsq(B, Y - base, rcond=None)
        def q(t):
            u = (t - t0) / (t1 - t0)
            return v0 + (v1 - v0) * mj(u) + sum(c[k] * u ** 2 * (1 - u) ** 2 * (u - 0.5) ** k for k in range(3))
        new = [[r6(t), r6(q(t)), 'linear'] for _, t in fts if t0 + 1e-6 < t < t1 - 1e-6] + [[r6(t1), r6(v1), 'linear']]
        n['tracks'][ch] = splice(rk, t0, t1, new)
    if log_fix: log(log_fix, nid + '.tracks.' + '/'.join(chans), f'smooth fit local {t0:.3f}-{t1:.3f} (scene {T0:.3f}-{T1:.3f})', why)


CUR = {'s': None}
MOTION_CH = ['x', 'y', 'angle', 'scale', 'stretchX', 'stretchY', 'turn', 'pitch']
REST = 0.2  # s: a key-to-key stretch with no change at least this long is a deliberate rest


def _base(n, ch):
    """the key list of a track (plain keys or the base of a base+add track); None for shared/constant"""
    v = n['tracks'].get(ch)
    if isinstance(v, dict) and 'use' in v and CUR.get('s') is not None:
        sh = CUR['s']['tracks']; name = v['use']
        if isinstance(sh.get(name), list): return sh[name], (lambda new: sh.__setitem__(name, new))
        return None, None
    if isinstance(v, dict) and 'base' in v and isinstance(v['base'], list): return v['base'], (lambda new: v.__setitem__('base', new))
    if isinstance(v, list): return v, (lambda new: n['tracks'].__setitem__(ch, new))
    return None, None


def move_window(keys, t, rest=REST):
    """local time window of the move containing t: bounded by rests (no change for >= rest s) or track ends"""
    ks = sorted(keys, key=lambda k: k[0])
    i = max([j for j, k in enumerate(ks) if k[0] <= t] or [0])
    a = i
    while a > 0 and not (abs(ks[a][1] - ks[a - 1][1]) < 1e-9 and ks[a][0] - ks[a - 1][0] >= rest - 1e-6): a -= 1
    b = min(i + 1, len(ks) - 1)
    while b < len(ks) - 1 and not (abs(ks[b + 1][1] - ks[b][1]) < 1e-9 and ks[b + 1][0] - ks[b][0] >= rest - 1e-6): b += 1
    return ks[a][0], ks[b][0]


def fit_curve(ts, ys, t0, t1, y0, y1):
    """smooth curve through (t0,y0),(t1,y1), zero speed at both ends, least-squares on (ts,ys); order
    raised until rms < 0.35 (units of the channel) or order 7. Returns callable."""
    import numpy as np
    U = np.array([(t - t0) / (t1 - t0) for t in ts]); Y = np.array(ys)
    mj = lambda u: u ** 3 * (10 - 15 * u + 6 * u * u)
    base = y0 + (y1 - y0) * mj(U)
    best = None
    for order in range(0, 8):
        B = np.stack([U ** 2 * (1 - U) ** 2 * (U - 0.5) ** k for k in range(order)], 1) if order else np.zeros((len(U), 0))
        c = np.linalg.lstsq(B, Y - base, rcond=None)[0] if order else np.zeros(0)
        res = Y - base - (B @ c if order else 0)
        rms = float(np.sqrt(np.mean(res ** 2)))
        scale = max(1e-9, float(np.ptp(Y)))
        best = (order, c)
        if rms < max(0.35, 0.004 * scale) * (1 if abs(y1 - y0) > 0.05 else 0.02): break
    order, c = best
    return lambda t: float(y0 + (y1 - y0) * mj((t - t0) / (t1 - t0)) + sum(c[k] * ((t - t0) / (t1 - t0)) ** 2 * (1 - (t - t0) / (t1 - t0)) ** 2 * ((t - t0) / (t1 - t0) - 0.5) ** k for k in range(order)))


def smooth_move(s, nid, chans, t0, t1, fixid, why, mode=None, sig=3.0):
    CUR['s'] = s
    """replace the move of node nid on chans in local window t0..t1 by one continuous curve (per-frame
    linear keys). mode 'through' (monotone cubic through the existing keys; axes share merged key
    times) for sparse keys, 'fit' (smooth least-squares curve, exact ends) for dense measurements."""
    n = node(s, nid)
    T0, T1 = to_scene(s, nid, t0, False), to_scene(s, nid, t1, False)
    fts = [(f, t) for f, t in frame_times_local(s, nid, T0, T1, False) if t0 + 1e-6 < t < t1 - 1e-6]
    done = []
    for ch in chans:
        keys, setter = _base(n, ch)
        if keys is None: continue
        rk = resolved(s, keys)
        inside = [k for k in rk if t0 + 1e-6 < k[0] < t1 - 1e-6]
        y0, y1 = sample(rk, t0, 0), sample(rk, t1, 0)
        if abs(y1 - y0) < 1e-12 and all(abs(k[1] - y0) < 1e-12 for k in inside): continue
        dense = len(inside) > 0.4 * max(1, len(fts))
        m = mode or ('fit' if dense else 'through')
        if m == 'through':
            xs = [t0] + [k[0] for k in inside] + [t1]
            xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 1e-6]
            f = pchip(xs, [sample(rk, x, 0) for x in xs])
        else:
            # dense measurements: Gaussian smoothing on the frame grid (sigma 3 frames), padded with the
            # rest values at both ends; a positive kernel keeps a one-way move one-way (no overshoot)
            vals = [sample(rk, t, 0) for _, t in fts]
            R = int(3 * sig)
            pad = [y0] * R + vals + [y1] * R
            w = [math.exp(-0.5 * (k / sig) ** 2) for k in range(-R, R + 1)]; W = sum(w)
            sm = [sum(w[k] * pad[i + k] for k in range(2 * R + 1)) / W for i in range(len(vals))]
            table = dict(zip([round(t, 9) for _, t in fts], sm))
            f = lambda t, table=table: table[round(t, 9)]
        new = [[r6(t), r6(f(t)), 'linear'] for _, t in fts] + [[r6(t1), r6(y1), 'linear']]
        setter(splice(rk, t0, t1, new)); done.append(f'{ch}:{m}')
    if done:
        log(fixid, f'{nid}.tracks.' + ','.join(done), f'one continuous move, local {t0:.3f}-{t1:.3f} (scene {T0:.3f}-{T1:.3f})', why)
    return done


def auto_smooth(s, fixid, kinds=('STOP-START', 'KINK', 'BACKSTEP', 'JUMP'), skip=(), rounds=6):
    """run the smoothness check and rebuild every flagged move as one continuous move (same start, end,
    duration). Repeats until no hit is left or nothing more can be changed."""
    from scene_motion import check
    CUR['s'] = s
    tries = {}
    for rnd in range(rounds):
        hits = [h for h in check(s) if h[0] in kinds and not any(k in h[1] for k in skip)]
        if not hits: return 0
        changed = 0
        seen = set()
        for kind, path, ch, f, T, msg in hits:
            nid = path.split('/')[-1]
            n = node(s, nid)
            t = to_local(s, nid, T, False)
            chans = [c for c in MOTION_CH if _base(n, c)[0] is not None and len(_base(n, c)[0]) >= 2]
            if ch == 'pathProgress': chans.append('pathProgress')
            # window: union of the move windows of every moving channel around t
            w0, w1 = t, t
            for c in chans:
                a, b = move_window(resolved(s, _base(n, c)[0]), t)
                if a < t < b or a <= t <= b: w0, w1 = min(w0, a), max(w1, b)
            key = (nid, round(w0, 3), round(w1, 3))
            if key in seen or w1 - w0 < 1.5 / FPS: continue
            seen.add(key)
            tries[key] = tries.get(key, 0) + 1
            sig = 3.0
            if smooth_move(s, nid, chans, w0, w1, fixid, f'{kind} at {T:.3f}s ({msg})', sig=sig): changed += 1
        if not changed: break
    return len([h for h in check(s) if h[0] in kinds and not any(k in h[1] for k in skip)])


# ====================================================================== fixes
FIXES = []


def fix(f):
    FIXES.append(f); return f


@fix
def f01_b009_computer(s):
    """B009: computer keys after local 37.3 were a straight-line extrapolation (scale 5.8x, angle 27 deg)
    that swung the keyboard back across the tray. New keys continue the camera push: x/y/scale keep the
    velocity of the last fitted key, plus a smooth acceleration up/right (the far desk leaving the top
    right of the frame as the camera pushes down over the tray); the roll stops smoothly over 0.3 s
    (no new roll). Also the computer is drawn UNDER the tray: the 'camera' layer is split into
    camera-room (room plate) and camera-props (tray/book passes), with computer between them."""
    c = node(s, 'computer')
    tr = c['tracks']
    t0 = 37.3
    k = {n: [kk for kk in tr[n] if kk[0] <= t0 + 1e-6] for n in ('x', 'y', 'scale', 'angle')}
    v = {n: (k[n][-1][1] - k[n][-2][1]) / (k[n][-1][0] - k[n][-2][0]) for n in k}
    end = max(kk[0] for kk in tr['x'])
    D, AX, AY = 0.3, 1600.0, -700.0
    new = {n: [] for n in k}
    t = t0
    while True:
        t = round(t + 1 / FPS, 4)
        if t > end + 1e-6: break
        u = t - t0
        uu = min(u, D)
        vals = {'x': k['x'][-1][1] + v['x'] * u + AX * u * u,
                'y': k['y'][-1][1] + v['y'] * u + AY * u * u,
                'scale': k['scale'][-1][1] + v['scale'] * u,
                'angle': k['angle'][-1][1] + v['angle'] * (uu - uu * uu / (2 * D))}
        for n in k: new[n].append([t, round(vals[n], 4), 'linear'])
    for n in k: tr[n] = k[n] + new[n]
    log('F01', 'computer.tracks.x/y/scale/angle', f'keys after local {t0} (scene 38.067) replaced: velocity continued, '
        f'+{AX:.0f}/{AY:.0f} px/s^2 exit acceleration right/up, roll eased to a stop over {D}s (angle holds ~14.9 deg)',
        'old keys were extrapolated (scale 5.8, angle 27 deg) and swung the keyboard over the tray')
    # split camera: room plate below the computer, tray/book passes above it
    film = s['root']; kids = film['children']
    cam = node(s, 'camera')
    room = [ch for ch in cam['children'] if ch['id'] == 'room-pass']
    props = [ch for ch in cam['children'] if ch['id'] != 'room-pass']
    cam_room = {'id': 'camera-room', 'type': 'group', 'time': cam['time'], 'children': room,
                'why': 'camera push, room plate only (drawn under the computer)'}
    cam_props = {'id': 'camera-props', 'type': 'group', 'time': cam['time'], 'children': props,
                 'why': 'camera push, tray and book passes (drawn over the computer so the far desk can never cross the tray)'}
    i = kids.index(cam); kids[i] = cam_room
    j = [x['id'] for x in kids].index('computer')
    kids.insert(j + 1, cam_props)
    # beats that named 'camera' now name both halves
    for b in s['beats']:
        L = (b.get('visual') or {}).get('layers', [])
        for e in list(L):
            if e['layer'] == 'camera':
                e2 = copy.deepcopy(e); e['layer'] = 'camera-room'; e2['layer'] = 'camera-props'
                e2['why'] = (e2.get('why', '') + ' (tray/book half, drawn above the computer)').strip()
                L.insert(L.index(e) + 1, e2)
    log('F01', 'root.children: camera -> camera-room + camera-props', 'camera layer split; order room, table, camera-room, title, computer, camera-props, ...',
        'the computer must pass behind the tray during the push')


@fix
def f02_teaching_clock(s):
    """Teaching clock (teaching-handoff/teaching.clock): ChatGPT's 1D timeline had freezes and skips at
    its old splice points. A freeze or skip is invisible only where nothing moves. Three of them fell
    in the middle of moves (scan-ink-8 fade frozen 0.3 s; comparison-yacht jumping 0.17 s; the yacht/
    galleon exit frozen 1.48 s then skipping 1.5 s; trial pickup / era wings skipping 0.2 s). Each is
    moved to the nearest moment where the whole teaching subtree is still (measured on the frame grid),
    so props move continuously; actions shift by at most 0.5 s and stay on their narration. The holds
    at 48.33, 71.67, 120.8 s and the skips at 103.97 and 111.77 s already sit on still moments: kept."""
    t = node(s, 'teaching')
    ck = t['clock']
    def rep(old, new):
        i = [k for k, e in enumerate(ck) if abs(e[0] - old[0][0]) < 1e-3 and abs(e[1] - old[0][1]) < 1e-3]
        assert i, old
        i = i[0]
        for o in old: assert abs(ck[i + old.index(o)][0] - o[0]) < 1e-3, (ck[i:i + 3], old)
        ck[i:i + len(old)] = new
    rep([[56.1333, 55.0333], [56.4333, 55.0333]], [[56.3, 55.2], [56.6, 55.2]])
    rep([[63.9667, 62.5667]], [[63.55, 62.15], [63.5833, 62.3167]])
    rep([[79.7667, 78.3333], [81.25, 78.3333]], [[80.1, 78.6667], [81.25, 78.6667]])
    rep([[96.933333, 95.5], [96.966667, 95.7]], [[96.4333, 95.0], [96.4667, 95.2]])
    log('F02', 'teaching-handoff/teaching.clock', 'hold 56.13->56.30 s (local 55.20); skip 63.97->63.55 s (local 62.15-62.32); '
        'hold 79.77->80.10 s (local 78.67, skip at 81.25 s now over a still stretch); skip 96.93->96.43 s (local 95.0-95.2)',
        'freezes/skips that landed mid-move made props stutter; moved to still moments')


def set_opacity_fade(s, nid, T_a, T_b, v_from=1.0, v_to=0.0):
    """add/replace an opacity fade on node nid between scene times T_a..T_b (smooth ease); the
    node keeps v_from before T_a. Keys are written in the node's own (local) time."""
    n = node(s, nid)
    a, b = to_local(s, nid, T_a), to_local(s, nid, T_b)
    old = n.get('tracks', {}).get('opacity')
    keys = [k for k in resolved(s, old) if k[0] < a - 1e-6] if isinstance(old, list) else []
    keys += [[r6(a), v_from, 'linear'], [r6(b), v_to, 'smooth']]
    n.setdefault('tracks', {})['opacity'] = keys


@fix
def f03_rim_exits(s):
    """Exits over the tray rim (52.4-53.3 s: the clear key carrier with the three illustrated keys;
    76.6-77.2 s: the 'anything' setting tool; 78.6-79.6 s: withdraw-yacht / withdraw-galleon and the
    arbitrary word slip). They slid up across the tray's raised rim and off the frame, which reads as
    a glitch. Each now lifts and fades out before it reaches the inner rim (smooth opacity fade on
    the moving group, frames picked from renders where the item's top meets the inner rim)."""
    plan = [('clear-key-carrier', 1576, 1586), ('clear-key-cast-shadow', 1576, 1586),
            ('illustrated-key-canoe', 1581, 1590), ('illustrated-key-yacht', 1581, 1590), ('illustrated-key-galleon', 1581, 1590),
            ('withdraw-yacht', 2368, 2378), ('withdraw-galleon', 2370, 2380),
            ('arbitrary-word-and-slip', 2374, 2384),
            ('setting-tool', 2292, 2302), ('setting-tool-shadow', 2292, 2302)]
    for nid, fa, fb in plan:
        set_opacity_fade(s, nid, fa / FPS, fb / FPS)
        log('F03', f'{nid}.tracks.opacity', f'fade 1->0 over frames {fa}-{fb} ({fa/FPS:.3f}-{fb/FPS:.3f} s)', 'exits faded before the tray rim instead of sliding over it')


@fix
def f02b_setting_tool_path(s):
    """'anything' setting-tool exit (Hadi's example of a move broken into parts): x had keys at +0.21/
    +0.84/+1.04 s and y at +0.21/+0.60/+1.04 s, each 'smooth', so the tool stopped at every key and
    the two axes stopped at different moments. Now: ONE curved path (motionPath segment form, cubic
    Hermite through the same points at the same times) driven by ONE pathProgress track with a single
    smooth ease over the same 0.83 s; x/y hold the start point (0,0); angle one smooth move 0->14."""
    for nid in ('setting-tool', 'setting-tool-shadow'):
        n = node(s, nid)
        bx = [[74.8633, 0], [75.4933, 204], [75.6933, 370]]
        by = [[74.8633, 0], [75.2533, -118], [75.6933, -204]]
        t0, t1 = 74.8633, 75.6933
        ts = sorted({k[0] for k in bx + by})
        fx = pchip([k[0] for k in bx], [k[1] for k in bx]); fy = pchip([k[0] for k in by], [k[1] for k in by])
        # end tangents from the straight chord (the move starts/ends moving along the path; the
        # single smooth ease on pathProgress gives the zero speed at both ends)
        def vel(t, i):
            h = 1e-4
            if i == 0: return [(fx(ts[1]) - fx(ts[0])) / (ts[1] - ts[0]), (fy(ts[1]) - fy(ts[0])) / (ts[1] - ts[0])]
            if i == len(ts) - 1: return [(fx(ts[-1]) - fx(ts[-2])) / (ts[-1] - ts[-2]), (fy(ts[-1]) - fy(ts[-2])) / (ts[-1] - ts[-2])]
            return [(fx(t + h) - fx(t - h)) / (2 * h), (fy(t + h) - fy(t - h)) / (2 * h)]
        P = [[fx(t), fy(t)] for t in ts]; V = [vel(t, i) for i, t in enumerate(ts)]
        segs = []
        for i in range(len(ts) - 1):
            dt = ts[i + 1] - ts[i]
            c1 = [P[i][k] + V[i][k] * dt / 3 for k in range(2)]
            c2 = [P[i + 1][k] - V[i + 1][k] * dt / 3 for k in range(2)]
            segs.append({'end': round((ts[i + 1] - t0) / (t1 - t0), 6), 'c1': [round(v, 3) for v in c1],
                         'c2': [round(v, 3) for v in c2], 'to': [round(v, 3) for v in P[i + 1]]})
        n['motionPath'] = segs
        n['tracks']['x'] = 0; n['tracks']['y'] = 0
        n['tracks']['pathProgress'] = [[t0, 0], [t1, 1, 'smooth']]
        n['tracks']['angle'] = [[t0, 0], [t1, 14, 'smooth']]
        n['why'] = (n.get('why', '') + ' Exit: one curved path, one smooth ease (final round).').strip()
        log('F02', f'{nid}.motionPath + tracks.pathProgress/x/y/angle', 'per-axis eased keys -> one cubic path, one smooth pathProgress (same points, same 0.83 s)',
            'the exit stopped at every in-between key and the axes stopped at different moments')


def opacity_keys_scene(s, nid):
    n = node(s, nid); op = n['tracks']['opacity']
    return resolved(s, op)


@fix
def f07_pops(s):
    """One-frame pops and glitchy hand-overs (opacity):
      D2  plane names: label-size 0.8->1, label-longer-history/label-more-recent 0.34->0 and the
          word-map names 0->1 all stepped in ONE frame at 193.75 s -> one cross-fade over the
          boats->word map cross-fade (193.733-194.7 s).
      D3  word-map names glide: per-frame keys with hard start/stop and 0.2 px zig-zag -> two keys
          per axis, smooth ease (same start/end, same 0.9 s).
      D4  capsule ghosts: kayak lingered at 13% and canoe at 2.5% until 6092 -> both reach 0 at 6066.
      D7  flash: second-frame rise 0.88 -> 0.916 -> start at the peak, then the same decay.
      generic: every opacity change of >= 0.3 within one frame (or a 'hold' step) on a highlight,
          ring, ray, chip, dot or name now takes 4 frames with a smooth ease, ending at the same
          moment (D8 ray hand-overs at 6570/6591, B019 recap plaque swap, pulse rings, size-axis
          dim, label dims at the 5724 splice, words/numbers dots). Kept as cuts: the book's
          page turns (B002, approved design) and the photo flash rise / flash glare."""
    # D2
    T0, T1 = 193.733333, 194.7
    for nid, v0, v1 in (('label-size', 0.8, 1.0), ('label-longer-history', 0.34, 0.0), ('label-more-recent', 0.33, 0.0)):
        n = node(s, nid); rk = resolved(s, n['tracks']['opacity'])
        n['tracks']['opacity'] = [k for k in rk if k[0] < T0 - 1e-4] + [[T0, v0, 'linear'], [T1, v1, 'smooth']]
    for nid in ('wordmap-label-longer-history', 'wordmap-label-more-recent'):
        n = node(s, nid)
        n['tracks']['opacity'] = [[T0, 0], [T1, 1, 'smooth']]
        for ch in ('x', 'y'):
            rk = resolved(s, n['tracks'][ch])
            n['tracks'][ch] = [[rk[0][0], rk[0][1]], [rk[-1][0], rk[-1][1], 'smooth']]
    log('F07', 'label-size/label-longer-history/label-more-recent/wordmap-label-*.tracks.opacity', 'one-frame steps at 193.75 s -> cross-fade 193.733-194.7 s', 'D2 one-frame pop')
    log('F07', 'wordmap-label-longer-history/wordmap-label-more-recent.tracks.x/y', 'per-frame glide -> two keys per axis, smooth', 'D3 hard start/stop + 0.2 px zig-zag')
    # D4
    for nid in ('capsule-kayak', 'capsule-canoe'):
        n = node(s, nid); rk = resolved(s, n['tracks']['opacity'])
        n['tracks']['opacity'] = [k for k in rk if k[0] <= 201.9667 + 1e-4] + [[202.2, 0.0, 'smooth']]
    log('F07', 'capsule-kayak/capsule-canoe.tracks.opacity', 'fade tails end at 0 by 202.2 s (frame 6066)', 'D4 ghost traces at 13% / 2.5%')
    # D7
    n = node(s, 'flash'); rk = resolved(s, n['tracks']['opacity'])
    n['tracks']['opacity'] = [rk[0], [rk[1][0], 0.916, 'linear']] + rk[3:]
    n['deliberateCut'] = 'a photo flash: the light comes on in one frame by design (smoothness POP check skips it)'
    log('F07', 'flash.tracks.opacity', 'rise straight to the 0.916 peak, then the same decay', 'D7 second-frame rise')
    # words-dot (B001): 0.99 -> 0.06 in one frame -> 3-frame smooth fade inside its 4-frame life
    n = node(s, 'words-dot'); n['tracks']['opacity'] = [[2.205, 1], [2.3439, 0, 'smooth']]
    log('F07', 'words-dot.tracks.opacity', 'one-frame drop -> smooth fade over its last frames', 'one-frame pop at 1.8 s')
    # generic widening
    KEEP = ('turning-page', 'flash', 'flash2-glare', 'words-dot', 'label-size', 'label-longer-history', 'label-more-recent',
            'wordmap-label', 'capsule-')
    W = 4 / FPS
    def walk(n):
        op = n.get('tracks', {}).get('opacity')
        if isinstance(op, list) and len(op) >= 2 and not any(n['id'].startswith(k) for k in KEEP):
            rk = resolved(s, op); changed = False
            out = [rk[0]]
            for i in range(1, len(rk)):
                a, b = out[-1], rk[i]; mode = b[2] if len(b) > 2 else 'smooth'
                dt = 0 if mode == 'hold' else b[0] - a[0]
                if abs(b[1] - a[1]) >= 0.3 and dt <= 1 / FPS + 1e-4:
                    lo = out[-2][0] + 1e-3 if len(out) >= 2 else -1e9
                    start = max(lo, b[0] - W)
                    if mode == 'hold':
                        # value a[1] held until b[0], then a jump: start the fade W before b[0]
                        if start > a[0] + 1e-6: out.append([r6(start), a[1], 'hold' if len(a) > 2 and a[2] == 'hold' else 'linear'])
                        else: out[-1] = [a[0], a[1]] + a[2:3]
                    else:
                        out[-1] = [r6(max(start, out[-2][0] + 1e-3 if len(out) >= 2 else start)), a[1]] + a[2:3]
                    out.append([b[0], b[1], 'smooth']); changed = True
                else:
                    out.append(b)
            rk = out
            if changed:
                rk = sorted(rk, key=lambda k: k[0])
                n['tracks']['opacity'] = rk
                log('F07', f'{n["id"]}.tracks.opacity', 'opacity steps of >= 0.3 within one frame -> 4-frame smooth fades ending at the same time', 'one-frame pop')
        for c in n.get('children', []): walk(c)
    walk(s['root'])


@fix
def f07b_speedboat_slide(s):
    """D5: the speedboat's four moves (right 7007-7036, back 7052-7071, up 7072-7090, back 7101-7123)
    were measured per frame from the cut and moved in 1-2-3 px integer steps with stalls; the amber ray
    (angle, halo/core stretchX, ring/head x) copied the steps. Each move is now one smooth two-key move
    (same start/end values and frames) on every one of these tracks, so the ray follows the same curve."""
    wins = [(7007, 7036), (7052, 7071), (7072, 7090), (7101, 7123)]
    targets = [('speedboat-set', ('x', 'y')), ('ray-speedboat-amber', ('angle',)), ('ray-speedboat-amber-halo', ('stretchX',)),
               ('ray-speedboat-amber-core', ('stretchX',)), ('ray-speedboat-amber-ring', ('x',)), ('ray-speedboat-amber-head', ('x',))]
    for nid, chans in targets:
        n = node(s, nid)
        for ch in chans:
            rk = resolved(s, n['tracks'][ch])
            for fa, fb in wins:
                a, b = to_local(s, nid, fa / FPS), to_local(s, nid, fb / FPS)
                va, vb = sample(rk, a, 0), sample(rk, b, 0)
                rk = [k for k in rk if k[0] < a - 1e-6] + [[r6(a), r6(va), 'linear'], [r6(b), r6(vb), 'smooth']] + [k for k in rk if k[0] > b + 1e-6]
            # between the moves the value rests: make the segment arriving at each window start linear-hold
            n['tracks'][ch] = rk
        log('F07', f'{nid}.tracks.' + '/'.join(chans), 'four moves 7007-7036, 7052-7071, 7072-7090, 7101-7123 -> one smooth two-key move each', 'D5 1-2-3 px stepping slide')


@fix
def f08_batch5_leftovers(s):
    """Runabout: sat ~4 px low with a filled pin dot where the cut shows a ring -> the runabout-set
    group moves up 4 px (one constant y on the group) and the pin head is a stroked ring.
    Galleon size highlight (size-axis-galleon): full strength where the cut shows ~30% -> held at 0.33
    from its draw on, so the old hold step 1 -> 0.328 at 157.96 s disappears; the later dim is kept."""
    g = node(s, 'runabout-set'); g.setdefault('tracks', {})['y'] = -4
    d = node(s, 'runabout-pin-dot')
    d['path'] = {'d': d['path']['d'], 'strokes': [{'color': 'rgb(45,95,63)', 'width': 1.6}]}
    d['why'] = 'pin head on the plane: a small ring, as in the cut (final round)'
    log('F08', 'runabout-set.tracks.y = -4; runabout-pin-dot.path (fill -> stroke ring)', 'runabout 4 px up; pin head drawn as a ring', 'batch-5 leftover: 4 px low, filled dot')
    n = node(s, 'size-axis-galleon'); rk = resolved(s, n['tracks']['opacity'])
    n['tracks']['opacity'] = [[131.3333, 0.33]] + [k for k in rk if k[0] > 157.959]
    log('F08', 'size-axis-galleon.tracks.opacity', 'full strength -> 0.33 from the draw; hold step at 157.96 s removed', 'batch-5 leftover: highlight ~30% in the cut')


# ---------------------------------------------------------------- colour-matrix helpers (feColorMatrix 4x5)
def m5(g):
    import numpy as np
    M = np.eye(5); M[:4, :] = np.array(g, float).reshape(4, 5); return M


def g20(M):
    return [round(float(v), 4) for v in M[:4, :].reshape(-1)]


def stage_avg(keys, a, b):
    """time-average of the (old) stage grade over [a,b] on the frame grid"""
    import numpy as np
    acc = np.zeros(20); n = 0
    for f in range(int(math.ceil(a * FPS)), int(math.floor(b * FPS)) + 1):
        acc += np.array(sample_grade(keys, f / FPS)); n += 1
    return list(acc / max(n, 1))


def sample_grade(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for i in range(1, len(keys)):
        t1, v1 = keys[i][0], keys[i][1]; mode = keys[i][2] if len(keys[i]) > 2 else 'smooth'
        if t <= t1:
            t0, v0 = keys[i - 1][0], keys[i - 1][1]
            u = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
            e = u if mode == 'linear' else (1.0 if u >= 1 else 0.0) if mode == 'hold' else u * u * (3 - 2 * u)
            return [x0 + (x1 - x0) * e for x0, x1 in zip(v0, v1)]
    return keys[-1][1]


@fix
def f04_grade(s):
    """Stage grade (grade.keys): ChatGPT's cut changes brightness in steps at its splice points; the
    batch files copied each step as a 'hold' grade key (8.33 s seam, 121.42-121.78, 125.85, 129.55 ...
    223.7, incl. the 2-frame flicker at 190.78-190.85 and 193.73-194.03). New grade: ONE grade per
    continuous shot, changing only by smooth transitions at the camera moves:
      0-36.6 s       opening grade (the 8.33-36.6 grade, which covers most of the shot)
      36.6-38.967    smooth transition into the push (kept)
      38.967-125.867 teaching grade (kept)
      125.867-127.667 one smooth transition across the hand-off cross-fade and tilt (replaces the
                      hold step at 125.85 and the dip to the darker tilt grade)
      127.667-end    one held grade = time-average of the old keys over 127.667-238 s
    Node grades that were matched against the old steps (two-numbers, coordinate-tags, wordmap-names,
    word-map, print-photo) are re-expressed so each keeps its average old look:
      N' = inv(G_new) . avg(G_old over the node's time after 127.667) . N."""
    import numpy as np
    old = resolved(s, s['grade']['keys'])
    A_open = old[2][1]                       # the 8.3333 key (held to 36.6)
    T_teach = old[4][1]                      # 38.967 key
    G_end = stage_avg(old, 127.6667, s['duration'])
    G_end = g20(m5(G_end))
    new = [[0, A_open], [36.6, A_open, 'hold'], [38.966667, T_teach], [125.866667, T_teach, 'hold'],
           [127.666667, G_end], [s['duration'], G_end, 'hold']]
    s['grade']['keys'] = new
    s['grade']['why'] = ('one grade per continuous shot; only smooth transitions at the camera push (36.6-38.967 s) '
                         'and the hand-off/tilt (125.867-127.667 s). The cut\'s splice-point brightness steps are not copied.')
    log('F04', 'grade.keys', f'{len(old)} keys -> 6 keys (one grade per shot, two smooth transitions)', 'splice brightness steps/flickers copied from the cut')
    Gi = np.linalg.inv(m5(G_end))
    def walk(n):
        if 'grade' in n and isinstance(n['grade'], list) and n['id'] not in ('tilt-set', 'vessels'):
            tm = n.get('time') or [0, s['duration']]
            a = max(127.6667, tval(s, tm[0])); b = min(s['duration'], tval(s, tm[1]))
            if n['id'] == 'print-photo':
                a, b = 208.65, 219.2333   # print's visible span (its parent 'print' carries the time)
            if b > a:
                N2 = Gi @ m5(stage_avg(old, a, b)) @ m5(n['grade'])
                before = n['grade']; n['grade'] = g20(N2)
                log('F04', f'{n["id"]}.grade', f'node grade re-expressed for the held stage grade (avg old stage over {a:.2f}-{b:.2f} s)',
                    'keeps this element\'s look now that the stage grade has no steps')
        for c in n.get('children', []): walk(c)
    walk(s['root'])


@fix
def f06_received_counter(s):
    """B010 received counter (the '4' token sent to the yacht): its x/y/angle were measured keys with a
    small settle wobble; the per-axis 'smooth' eases stopped it at every key, and the settle shook in
    sub-pixel stalls. Each axis is now ONE monotone cubic through its original key values at the
    original key times (no stop except where the axis really turns back), written as per-frame keys."""
    base = json.load(open(BASE))
    nb = find(base['root'], 'received-counter')[0]
    n = node(s, 'received-counter')
    for ch in ('x', 'y', 'angle'):
        rk = resolved(base, nb['tracks'][ch])
        xs = [k[0] for k in rk]; ys = [k[1] for k in rk]
        f = pchip(xs, ys)
        T0, T1 = to_scene(s, 'received-counter', xs[0], False), to_scene(s, 'received-counter', xs[-1], False)
        new = [[r6(xs[0]), ys[0]]] + [[r6(t), r6(f(t)), 'linear'] for _, t in frame_times_local(s, 'received-counter', T0, T1, False) if xs[0] + 1e-6 < t < xs[-1] - 1e-6] + [[r6(xs[-1]), ys[-1], 'linear']]
        n['tracks'][ch] = new
    # the arc (motionPath + pathProgress) started from rest while the keyed x/y were still moving, so
    # the sum stalled; bake path + keys into plain x/y (evaluated on the frame grid), then smooth
    # x, y and angle as one move each (Gaussian, sigma 3 frames, exact rest values at both ends)
    from scene_motion import Scene, channels
    sc = Scene(s)
    for path, nn, tr, cp, ck, vis in sc.nodes():
        if nn is n: break
    fr = list(vis)
    ch = channels(sc, n, tr, ck, fr)
    T0, T1 = to_scene(s, 'received-counter', xs[0], False), to_scene(s, 'received-counter', 50.593333, False)
    fts = frame_times_local(s, 'received-counter', T0, T1, False)
    import math as _m
    for c in ('x', 'y', 'angle'):
        vals = dict(zip(fr, ch[c]))
        seq = [vals[f] for f, _ in fts if f in vals]
        y0, y1 = seq[0], seq[-1]
        sig = 3.0; R = 9
        pad = [y0] * R + seq + [y1] * R
        w = [_m.exp(-0.5 * (k / sig) ** 2) for k in range(-R, R + 1)]; W = sum(w)
        sm = [sum(w[k] * pad[i + k] for k in range(2 * R + 1)) / W for i in range(len(seq))]
        sm[0], sm[-1] = y0, y1
        keys = [[r6(t), r6(v), 'linear'] for (f, t), v in zip([ft for ft in fts if ft[0] in vals], sm)]
        n['tracks'][c] = keys
    n.pop('motionPath', None); n['tracks'].pop('pathProgress', None)
    log('F06', 'received-counter.tracks.x/y/angle (motionPath/pathProgress removed)',
        'arc + keyed moves baked to one smooth per-frame curve per axis (same start, end, timing)',
        'stop-start at every key; arc started from rest while the keys were still moving')


@fix
def f06b_c1_paths(s):
    """motionPath segment lists whose joints were not tangent-continuous (the speed and direction jumped
    where one Bezier hands over to the next, e.g. the received counter's arc) get C1 joints: at each
    joint the incoming and outgoing handles are set to the average velocity (with respect to
    pathProgress), scaled by each segment's share. Same points, same end fractions."""
    def walk(n):
        mp = n.get('motionPath')
        if isinstance(mp, list) and len(mp) > 1 and n['id'] not in ('setting-tool', 'setting-tool-shadow'):
            lim = 0.0; prev_to = [0.0, 0.0]; shares = []
            for sg in mp: shares.append(sg['end'] - lim); lim = sg['end']
            changed = False
            for i in range(len(mp) - 1):
                a, b = mp[i], mp[i + 1]; P = a['to']
                vin = [3 * (P[k] - a['c2'][k]) / shares[i] for k in range(2)]
                vout = [3 * (b['c1'][k] - P[k]) / shares[i + 1] for k in range(2)]
                v = [(vin[k] + vout[k]) / 2 for k in range(2)]
                a['c2'] = [round(P[k] - v[k] * shares[i] / 3, 3) for k in range(2)]
                b['c1'] = [round(P[k] + v[k] * shares[i + 1] / 3, 3) for k in range(2)]
                changed = True
            if changed: log('F06', f'{n["id"]}.motionPath', 'joints made tangent-continuous (C1)', 'speed/direction jumped at path joints')
        for c in n.get('children', []): walk(c)
    walk(s['root'])


WORD_TIMES = pathlib.Path.home() / 'workspace/section-zero/polish/scratch-final/audio/word_times.json'
# (cue name, beat, word as spoken, [node ids to pulse], amount)
PULSES = [
    ('say-numbers-b007', 'B007', 'numbers', ['b8-numbers', 'b8-numbers-shadow'], 0.14),
    ('say-four-b010', 'B010', 'four', ['received-four'], 0.16),
    ('say-numbers-b021', 'B021', 'numbers', ['tag-galleon'], 0.14),
    ('say-galleon-b024', 'B024', 'galleon', ['galleon'], 0.12),
    ('say-canoe-b032', 'B032', 'canoe', ['chip-canoe'], 0.15),
    ('say-kayak-b032', 'B032', 'kayak', ['chip-kayak'], 0.15),
    ('say-canoe-b032b', 'B032', 'canoe#2', ['chip-canoe'], 0.15),
    ('say-houseboat-b034', 'B034', 'houseboat', ['chip-houseboat', 'chip-houseboat-teal'], 0.15),
    ('say-speedboat-b034', 'B034', 'speedboat', ['chip-speedboat', 'chip-speedboat-amber'], 0.15),
]


@fix
def f09_pulses(s):
    """Emphasis (Hadi): a prop on screen swells briefly when the narration names it. Generic player
    signal type "pulse" (player.js); each pulse is one signal at a named cue = the word's onset from
    word_times.json (Vosk alignment of the clean takes; shifted back by delta_after_b007 for words after
    B007 because this file is still in the ORIGINAL timeline), added to the node's scale track
    (additive, gain 1; origin centred where the node had no scale/rotation before). Mentions left out:
    a word that lands on the prop's own entrance or bounce (B001/B002/B003 bounces already land on the
    word; B009 value/word cards and B028 kayak/runabout arrive on the word), props in motion that a
    swell would fight (B035 speedboat slide and its ring pulses, B029 yacht ring pulse) and words with
    no prop of their own on screen (B012/B016/B019 'numbers': the numerals there are part of
    larger art)."""
    w = json.load(open(WORD_TIMES)); D = w['delta_after_b007']
    def onset(beat, word):
        nth = 1
        if '#' in word: word, nth = word.split('#'); nth = int(nth)
        k = 0
        for x in w['beats'][beat]:
            if x['word'].strip('.,?!’\'').lower().startswith(word):
                k += 1
                if k == nth:
                    t = x['t']; return round(t - D if t >= 31.0 + D else t, 3)
        raise KeyError((beat, word))
    s.setdefault('signals', {})
    for cue, beat, word, nids, amt in PULSES:
        t = onset(beat, word)
        s['cues'][cue] = t
        sig = cue.replace('say-', 'pulse-')
        s['signals'][sig] = {'type': 'pulse', 'at': cue, 'amount': amt, 'attack': 0.08, 'release': 0.35,
                             'mention': f'{beat}: "{word.split("#")[0]}" (word onset, word_times.json)'}
        for nid in nids:
            n = node(s, nid); tr = n.setdefault('tracks', {})
            sc = tr.get('scale', 1)
            if 'scale' not in tr and 'angle' not in tr and not n.get('origin'): n['origin'] = [0.5, 0.5]
            if isinstance(sc, dict) and 'add' in sc: sc['add'].append({'signal': sig, 'out': 'scale', 'gain': 1})
            else: tr['scale'] = {'base': sc, 'add': [{'signal': sig, 'out': 'scale', 'gain': 1}]}
        log('F09', f'signals.{sig} + cues.{cue} + ' + ','.join(f'{x}.tracks.scale' for x in nids),
            f'pulse x{1 + amt:.2f} at {t:.3f} s ({beat} "{word.split("#")[0]}")', 'emphasis on spoken mention')
    rule = ('emphasis = pulse on spoken mention: when the narration names a prop that is on screen and '
            'not already moving or landing, it swells once (signal type "pulse", x1.12-1.18, attack ~0.08 s, '
            'release ~0.35 s) at the word onset (cue say-<word>-<beat>). A pulse never replaces an entrance and '
            'never overlaps a bounce or a move of the same prop.')
    s['story']['emphasis_rule'] = rule
    for u in s['units']:
        u.setdefault('theme_rules', {})['emphasis'] = 'pulse on spoken mention (see story.emphasis_rule)'
    log('F09', 'story.emphasis_rule + units[*].theme_rules.emphasis', 'rule added', 'Hadi: things pulse when the narration mentions them')


@fix
def f99_auto_smooth(s):
    """Every remaining move flagged by the smoothness check (stop-start at in-between keys, axes whose
    in-between keys do not coincide, 1-frame back-steps, jitter in per-frame measurements) is rebuilt as
    one continuous move: same start, end and duration (see smooth_move)."""
    left = auto_smooth(s, 'F99', skip=AUTO_SKIP)
    print('auto_smooth: hits left', left)


AUTO_SKIP = ()


def main():
    s = json.load(open(BASE))
    for f in FIXES:
        f(s)
    s['provenance'] = s.get('provenance', '') + ' | final round: tools/final_round_fixes.py (motion/defect fixes, see section-zero-b001-035.final.NOTES.md)'
    out = pathlib.Path(os.environ['MOTION_OUT']) if os.environ.get('MOTION_OUT') else FINAL   # MOTION_OUT: scratch rebuild, fixlog untouched
    out.write_text(json.dumps(s, ensure_ascii=False, indent=1))
    if out == FINAL:
        json.dump(LOG, open(SCENES / 'section-zero-b001-035.final.fixlog.json', 'w'), indent=1, ensure_ascii=False)
    print(f'wrote {FINAL.name}: {len(LOG)} logged changes')


if __name__ == '__main__':
    main()
