"""Arrow factory spec logic (pure python: runs inside Blender and in plain python for tests).

Spec (JSON) — one file = one continuous shot (any length):
{
  "factory": 1, "name": "u9-ride-r7", "who": "u9ride-r7", "prio": "hadi-gate|beat-fix|asset",
  "out": "/abs/dir",                         # frames -> <out>/<name>-f0000.png ; anchors -> <out>/<name>.proj.jsonl
  "render": {"res": [960, 540], "samples": 16, "denoise": true, "transparent": true, "fps": 15,
             "glow": {"mix": 0.0, "size": 8, "thr": 0.5}, "profile": "fast", "light": 1.0},
  "frames": [0, 300] | {"start":0,"end":300,"step":2} | {"list":[0,5,17]} | [0,5,17,40],  # 2 items = inclusive range
  "camera": {"interp": "smooth|linear", "keys": [{"f": 0, "eye": [...], "target": [...], "up": [0,0,1], "lens": 35}, ...]},
  "objects": [ {"id": "...", "kind": "arrow|arrows|joiners|grid|glow|dashes|card", ...primitive fields...,
                "alpha": 1, "halo": {"near": 40, "far": 160},
                "reveal": {"anchor": [x,y,z], "near": 60, "far": 160, "mode": "alpha|grow"},
                "keys": [{"f": 0, "alpha": 0}, {"f": 20, "alpha": 1}, {"f": 30, "grow": 1}] } ],
  "proj": {"tag-boat": [x,y,z]}                # named 3D points projected per frame for 2D tag layers
}
"""
import json, math, hashlib, os

PRIO = {'hadi-gate': 3, 'beat-fix': 2, 'asset': 1}
KINDS = {'arrow', 'arrows', 'joiners', 'grid', 'glow', 'dashes', 'card'}

def frame_list(fr):
    if isinstance(fr, dict):
        if 'list' in fr: return list(fr['list'])
        return list(range(fr['start'], fr['end'] + 1, fr.get('step', 1)))
    if len(fr) == 2: return list(range(fr[0], fr[1] + 1))
    if len(fr) == 3 and fr[2] > 0 and fr[1] >= fr[0] and (fr[1] - fr[0]) >= fr[2]: return list(range(fr[0], fr[1] + 1, fr[2]))
    return list(fr)

def validate(spec):
    err = []
    for k in ('name', 'out', 'camera', 'objects', 'frames'):
        if k not in spec: err.append('missing ' + k)
    if err: return err
    if spec.get('prio', 'asset') not in PRIO: err.append('bad prio')
    r = spec.get('render', {})
    if r.get('samples', 16) > 64: err.append('samples > 64 (house limit)')
    keys = spec['camera'].get('keys', [])
    if not keys: err.append('camera.keys empty')
    if [k['f'] for k in keys] != sorted(k['f'] for k in keys): err.append('camera keys not in frame order')
    ids = set()
    for o in spec['objects']:
        if o.get('kind') not in KINDS: err.append('object %s: kind %r' % (o.get('id'), o.get('kind')))
        if o.get('id') in ids: err.append('duplicate id ' + str(o.get('id')))
        ids.add(o.get('id'))
        rv = o.get('reveal')
        if rv and not (rv.get('far', 0) > rv.get('near', 0) >= 0): err.append('object %s: reveal needs far > near >= 0' % o.get('id'))
        h = o.get('halo')
        if h and not (h.get('far', 0) > h.get('near', 0) >= 0): err.append('object %s: halo needs far > near >= 0' % o.get('id'))
    return err

def _lerp(a, b, t): return [x + (y - x) * t for x, y in zip(a, b)]

def _smooth(t): return t * t * (3 - 2 * t)

def _catmull(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return [0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3)
            for a, b, c, d in zip(p0, p1, p2, p3)]

def camera_at(cam, f):
    """Camera key at frame f. 'smooth' = Catmull-Rom through the eye/target keys (C1-continuous: no velocity jump at a
    key, so a long ride never stutters at a key); 'linear' = straight segments."""
    K = cam['keys']
    if f <= K[0]['f']: return dict(K[0])
    if f >= K[-1]['f']: return dict(K[-1])
    i = max(j for j in range(len(K) - 1) if K[j]['f'] <= f)
    a, b = K[i], K[i + 1]; t = (f - a['f']) / float(b['f'] - a['f'])
    out = {}
    if all(a.get(k) == b.get(k) for k in ('eye', 'target', 'up', 'lens', 'roll')):
        return dict(a)                     # held key pair = camera stands still (no spline wobble)
    if cam.get('interp', 'smooth') == 'linear':
        for k in ('eye', 'target', 'up'):
            if k in a: out[k] = _lerp(a[k], b.get(k, a[k]), t)
    else:
        p = K[i - 1] if i > 0 else a; q = K[i + 2] if i + 2 < len(K) else b
        for k in ('eye', 'target'):
            out[k] = _catmull(p.get(k, a[k]), a[k], b[k], q.get(k, b[k]), t)
        if 'up' in a: out['up'] = _lerp(a['up'], b.get('up', a['up']), _smooth(t))
    out['lens'] = a.get('lens', 50) + (b.get('lens', a.get('lens', 50)) - a.get('lens', 50)) * t
    if 'roll' in a or 'roll' in b: out['roll'] = a.get('roll', 0) + (b.get('roll', 0) - a.get('roll', 0)) * t
    return out

def reveal_value(rv, eye):
    """Distance-driven reveal: 0 while the camera is farther than `far` from the anchor, 1 inside `near`,
    smoothstep between (Hadi 05:14: 'at a certain distance then it reveals the other assets')."""
    d = math.dist(rv['anchor'], eye)
    if d >= rv['far']: return 0.0
    if d <= rv['near']: return 1.0
    return _smooth((rv['far'] - d) / (rv['far'] - rv['near']))

def keyed(o, f, prop, default):
    ks = [k for k in o.get('keys', []) if prop in k]
    if not ks: return default
    if f <= ks[0]['f']: return ks[0][prop]
    if f >= ks[-1]['f']: return ks[-1][prop]
    for a, b in zip(ks, ks[1:]):
        if a['f'] <= f <= b['f']:
            return a[prop] + (b[prop] - a[prop]) * _smooth((f - a['f']) / float(b['f'] - a['f']))
    return default

def object_state(o, f, eye):
    """Per-frame state of one object: alpha, grow, swing, move after keys and distance reveal.
    swing 0..1 lerps each arrow's pts toward its pts2 (regroup: same object, new direction).
    move is a keyed [x,y,z] location offset (copy slides, machine exits)."""
    alpha = keyed(o, f, 'alpha', o.get('alpha', 1.0)); grow = keyed(o, f, 'grow', o.get('grow', 1.0))
    swing = keyed(o, f, 'swing', o.get('swing', 0.0))
    mks = [k for k in o.get('keys', []) if 'move' in k]
    if not mks:
        move = list(o.get('move', [0, 0, 0]))
    elif f <= mks[0]['f']:
        move = list(mks[0]['move'])
    elif f >= mks[-1]['f']:
        move = list(mks[-1]['move'])
    else:
        move = list(mks[-1]['move'])
        for a, b in zip(mks, mks[1:]):
            if a['f'] <= f <= b['f']:
                move = _lerp(a['move'], b['move'], _smooth((f - a['f']) / float(b['f'] - a['f']))); break
    rv = o.get('reveal')
    if rv:
        r = reveal_value(rv, eye)
        if rv.get('mode', 'alpha') == 'grow': grow *= r
        else: alpha *= r
    return {'alpha': round(alpha, 4), 'grow': round(grow, 4), 'swing': round(swing, 4),
            'move': [round(v, 4) for v in move]}

def static_hash(spec, code_hash):
    s = {k: spec[k] for k in ('render', 'objects') if k in spec}
    return hashlib.sha256((code_hash + json.dumps(s, sort_keys=True)).encode()).hexdigest()

def frame_key(static, cam, states):
    """Cache key of one frame: identical camera + object states + scene/code => identical pixels."""
    c = {k: [round(x, 5) for x in v] if isinstance(v, list) else round(v, 5) for k, v in cam.items()}
    return hashlib.sha256((static + json.dumps([c, states], sort_keys=True)).encode()).hexdigest()[:32]

def code_hash(paths):
    h = hashlib.sha256()
    for p in paths: h.update(open(p, 'rb').read())
    return h.hexdigest()[:16]

def should_yield(queue_dir, my_prio, held_since, now, quantum_s=1200, min_hold_s=120):
    """Between frames: give the slot back if a strictly higher-priority ticket waits (after the min hold), or we
    have held the slot past one quantum (default 20 min) while ANY same-priority ticket waits, however fresh.
    The quantum is on OUR hold, not the waiter's wait: the old rule also required the waiter to have waited
    20 min, so a fresh same-priority ticket behind a long holder waited a full extra 20 min and the holder's
    total hold was unbounded (planted case 2026-12-20: held 60 min + waiter 1 min -> no yield). Now a factory
    ticket holds at most quantum + one frame while same/higher-priority work waits. Lower-priority waiters
    never trigger a yield (priority order unchanged)."""
    import glob
    if os.environ.get('FACTORY_NO_YIELD') == '1' or now - held_since < min_hold_s:
        return None                        # amortise one Blender start + scene build over >= 2 min of frames
    # Aging (blender_lock 2026-12-20): a slot granted by aging is not handed straight back to the top priority.
    aged = os.environ.get('BLENDER_AGED') == '1' or os.path.exists(
        os.path.join(os.path.dirname(queue_dir), 'blender.aged', '%d.json' % os.getppid()))
    for f in glob.glob(os.path.join(queue_dir, '*.json')):
        try: t = json.load(open(f))
        except Exception: continue
        try: os.kill(t.get('pid', -1), 0)
        except ProcessLookupError: continue
        except PermissionError: pass
        p = PRIO.get(t.get('prio'), 1)
        if aged and p > PRIO[my_prio]: p = PRIO[my_prio]   # slot came from aging: only the quantum rule applies
        if p > PRIO[my_prio]: return 'higher-priority ticket %s waiting' % t.get('who')
        if p == PRIO[my_prio] and now - held_since > quantum_s:
            return 'quantum held %ds, same-priority ticket %s waiting %ds' % (
                now - held_since, t.get('who'), now - t.get('t', now))
    return None
