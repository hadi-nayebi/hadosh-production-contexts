#!/usr/bin/env python3
"""Generic scene tidier for muse-scene/2 files (a JSON-writing tool; it never touches pixels).

  python tidy_scene.py IN.json OUT.json [--names names.json]

What it does, exactly (all transforms are algebraically equivalent to the original):
  1. Folds pass-through wrapper groups into their single child:
     - time-only wrappers (time window intersected into the child)
     - translate / stretch wrappers (x, y, stretchX, stretchY): folded into the child's own
       x / y / stretch using  W*C = T(tw + S(oc + c) - oc) * S * M_c  (oc = child origin px)
     - opacity wrappers when the child has no opacity of its own
  2. Merges consecutive per-beat copies of the same part (same asset, box, style, structure,
     adjacent time windows) into one node whose tracks run across the whole timeline
     (a "hold" key at each boundary keeps the jump exact).
  3. Simplifies dense frame-sampled linear key lists (Ramer-Douglas-Peucker, tolerance
     0.02 px / 0.0005 for unit values) and rounds times to 4 dp, values to 4 dp.
  4. Renames parts to readable ids (strip beat prefixes / wrapper words), optional names map.
Verify with a render comparison afterwards (PSNR); this tool does not guarantee pixels.
"""
import json, sys, copy, math, re, argparse

MOTION = ['x', 'y', 'angle', 'scale', 'stretchX', 'stretchY', 'turn', 'pitch']
DEFAULT = {'opacity': 1, 'brightness': 1, 'blur': 0, 'scale': 1, 'stretchX': 1, 'stretchY': 1, 'angle': 0, 'turn': 0, 'pitch': 0}
FPS = 30
CUES = {}
SHARED = {}


def res(v):
    while isinstance(v, dict) and 'use' in v:
        v = SHARED[v['use']]
    return v


def tv(v):
    if isinstance(v, (int, float)):
        return v
    name, off = (v if isinstance(v, list) else [v, 0])
    return tv(CUES[name]) + off


def is_keys(v):
    return isinstance(v, list)


def ease(mode, u):
    u = max(0.0, min(1.0, u))
    if mode == 'linear':
        return u
    if mode == 'hold':
        return 1.0 if u >= 1 else 0.0
    return u * u * (3 - 2 * u)


def sample(track, t, fb=0.0):
    if track is None:
        return fb
    if not is_keys(track):
        return track
    if t <= tv(track[0][0]):
        return track[0][1]
    for i in range(1, len(track)):
        t1, v1 = tv(track[i][0]), track[i][1]
        m = track[i][2] if len(track[i]) > 2 else None
        t0, v0 = tv(track[i - 1][0]), track[i - 1][1]
        if t <= t1:
            if t1 == t0:
                return v1
            return v0 + (v1 - v0) * ease(m or 'smooth', (t - t0) / (t1 - t0))
    return track[-1][1]


def all_linear(tr):
    return (not is_keys(tr)) or all((len(k) > 2 and k[2] in ('linear', 'hold')) for k in tr[1:])


def combine(fn, tracks, span):
    """Combine several tracks with fn(values) -> value. Exact when all constant; key-union
    when all keyed tracks are linear; else resampled at frame rate (linear)."""
    keyed = [t for t in tracks if is_keys(t)]
    if not keyed:
        return fn([t for t in tracks])
    if len(keyed) == 1 and all(not is_keys(t) or t is keyed[0] for t in tracks):
        # affine-in-one-track: apply per key (exact if fn is affine in that track)
        out = []
        for k in keyed[0]:
            vals = [k[1] if t is keyed[0] else t for t in tracks]
            out.append([k[0], fn(vals)] + list(k[2:]))
        return out
    if all(all_linear(t) for t in keyed) and not any(len(k) > 2 and k[2] == 'hold' for t in keyed for k in t[1:]):
        times = sorted(set(k[0] for t in keyed for k in t))
    else:
        a, b = span
        a = max(a, min(t[0][0] for t in keyed)); b = min(b, max(t[-1][0] for t in keyed))
        n = max(1, int(math.ceil((b - a) * FPS)))
        times = [a + (b - a) * i / n for i in range(n + 1)]
    return [[t, fn([sample(tr, t) for tr in tracks]), 'linear'] for t in times]


def node_xy(n, k):
    box = n.get('box')
    i = 0 if k == 'x' else 1
    base = box[i] if box else 0
    return n.get('tracks', {}).get(k, base)


def plain(v):
    return isinstance(v, (int, float)) or (isinstance(v, list) and all(isinstance(k[0], (int, float)) and isinstance(k[1], (int, float)) for k in v))


def can_fold(w, c):
    if not all(plain(v) for v in w.get('tracks', {}).values()):
        return False
    if any(k in w.get('tracks', {}) for k in ('x', 'y', 'stretchX', 'stretchY')) and not all(plain(c.get('tracks', {}).get(k, 0)) for k in ('x', 'y', 'stretchX', 'stretchY')):
        return False
    if w.get('type', 'group') != 'group' or len(w.get('children', [])) != 1:
        return False
    if any(k in w for k in ('clock', 'style', 'motionPath', 'frames', 'asset')):
        return False
    tr = w.get('tracks', {})
    allowed = {'x', 'y', 'stretchX', 'stretchY', 'opacity'}
    if set(tr) - allowed:
        return False
    if 'opacity' in tr and 'opacity' in c.get('tracks', {}):
        return False
    S_keyed = any(is_keys(tr.get(k)) for k in ('stretchX', 'stretchY'))
    has_S = any(k in tr for k in ('stretchX', 'stretchY'))
    if has_S:
        sx, sy = tr.get('stretchX', 1), tr.get('stretchY', 1)
        uniform = (not S_keyed) and abs(sx - sy) < 1e-12
        ctr = c.get('tracks', {})
        if not uniform and any(k in ctr for k in ('angle', 'turn', 'pitch')):
            return False
        if 'motionPath' in c and (S_keyed or abs(sx - 1) > 1e-12 or abs(sy - 1) > 1e-12):
            return False
    if c.get('clock') and any(is_keys(v) for v in tr.values()):
        return False
    box = w.get('box')
    if box and has_S and (w.get('origin') or [0, 0]) != [0, 0]:
        return False
    return True


def fold(w, c):
    c = copy.deepcopy(c)
    wtr = w.get('tracks', {})
    ctr = c.setdefault('tracks', {})
    span = (-1e9, 1e9)
    if 'time' in w:
        wt = w['time']
        if 'time' in c:
            ct = c['time']
            c['time'] = [wt[0] if tv(wt[0]) >= tv(ct[0]) else ct[0], wt[1] if tv(wt[1]) <= tv(ct[1]) else ct[1]]
        else:
            c['time'] = list(wt)
        span = tuple(tv(x) for x in c['time'])
    elif 'time' in c:
        span = tuple(tv(x) for x in c['time'])
    moves_w = any(k in wtr for k in ('x', 'y', 'stretchX', 'stretchY')) or (w.get('box') and (w['box'][0] or w['box'][1]))
    if moves_w:
        box = c.get('box')
        org = c.get('origin') or [0, 0]
        W_, H_ = (box[2], box[3]) if box else (1280, 720)
        oc = (org[0] * W_, org[1] * H_)
        for i, k in enumerate(('x', 'y')):
            sk = 'stretchX' if k == 'x' else 'stretchY'
            tw = node_xy(w, k)
            S = wtr.get(sk, 1)
            cv = node_xy(c, k)
            ctr[k] = combine(lambda v, o=oc[i]: v[0] + v[1] * (o + v[2]) - o, [tw, S, cv], span)
            if sk in wtr:
                ctr[sk] = combine(lambda v: v[0] * v[1], [S, ctr.get(sk, 1)], span)
    if 'opacity' in wtr:
        ctr['opacity'] = wtr['opacity']
    if not ctr:
        del c['tracks']
    return c


def fold_all(n):
    n['children'] = [fold_all(ch) for ch in n.get('children', [])]
    if not n['children']:
        del n['children']
    while n.get('type', 'group') == 'group' and len(n.get('children', [])) == 1 and can_fold(n, n['children'][0]):
        keep_id = n['children'][0].get('id')
        n = fold(n, n['children'][0])
        n['id'] = keep_id
    return n


# ---------- merging per-beat copies ----------
STRUCT_IGNORE = {'id', 'time', 'tracks', 'frames', 'children', 'type', 'asset'}


def as_seq(n):
    if n.get('type') == 'image':
        n = dict(n); n['type'] = 'sequence'; n['frames'] = [[-1e9, n.pop('asset')]]
    return n


def same_struct(a, b):
    for n, o in ((a, b), (b, a)):
        for k, v in n.get('tracks', {}).items():
            if isinstance(v, dict) and 'use' in v:
                continue
            if not (plain(v) or (isinstance(v, list) and all(isinstance(q[1], (int, float)) for q in v))):
                return False
    a, b = as_seq(a), as_seq(b)
    if a.get('type', 'group') != b.get('type', 'group') or a.get('asset') != b.get('asset'):
        return False
    if {k: v for k, v in a.items() if k not in STRUCT_IGNORE} != {k: v for k, v in b.items() if k not in STRUCT_IGNORE}:
        return False
    if set(a.get('tracks', {})) != set(b.get('tracks', {})):
        # allow differing motion/opacity sets only when no style filter is involved
        diff = set(a.get('tracks', {})) ^ set(b.get('tracks', {}))
        soft = set(MOTION) | {'opacity'}
        if not (a.get('style') or {}).get('filter'):
            soft |= {'blur', 'brightness'}
        if diff - soft:
            return False
    if ('frames' in a) != ('frames' in b):
        return False
    pairs, ua, ub = align(a.get('children', []), b.get('children', []))
    return all(same_struct(x, y) for x, y in pairs)


def align(ca, cb):
    """Match children by readable base name, keeping order (LCS). Returns pairs, unmatched A, unmatched B."""
    na, nb = [base_name(x.get('id')) for x in ca], [base_name(x.get('id')) for x in cb]
    L = [[0] * (len(nb) + 1) for _ in range(len(na) + 1)]
    for i in range(len(na) - 1, -1, -1):
        for j in range(len(nb) - 1, -1, -1):
            L[i][j] = L[i + 1][j + 1] + 1 if na[i] == nb[j] else max(L[i + 1][j], L[i][j + 1])
    i = j = 0; seq = []
    while i < len(na) and j < len(nb):
        if na[i] == nb[j]:
            seq.append(('p', ca[i], cb[j])); i += 1; j += 1
        elif L[i + 1][j] >= L[i][j + 1]:
            seq.append(('a', ca[i], None)); i += 1
        else:
            seq.append(('b', None, cb[j])); j += 1
    seq += [('a', x, None) for x in ca[i:]] + [('b', None, y) for y in cb[j:]]
    return [(x, y) for k, x, y in seq if k == 'p'], [x for k, x, y in seq if k == 'a'], [y for k, x, y in seq if k == 'b']


def track_default(n, k):
    if k in ('x', 'y'):
        return node_xy(n, k)
    return DEFAULT.get(k, 0)


def last_t(tr):
    return tv(tr[-1][0]) if is_keys(tr) else -1e9


def first_t(tr):
    return tv(tr[0][0]) if is_keys(tr) else 1e9


def merge_track(a, b, tb):
    if a == b and (not is_keys(a) or isinstance(a, dict)):
        return a
    a, b = res(a), res(b)
    ka = a if is_keys(a) else [[tb - 1e-4, a]]
    kb = b if is_keys(b) else [[tb, b]]
    if last_t(ka) > tb + 1e-9:
        # A keeps animating past the boundary: cut it at tb (value sampled there)
        ka = [k for k in ka if tv(k[0]) < tb] + [[tb, sample(ka, tb), 'linear']]
    if tv(kb[0][0]) < tb - 1e-9:
        v = sample(kb, tb)
        kb = [[tb, v]] + [k for k in kb if tv(k[0]) > tb]
    head = [list(k) for k in ka]
    return head + [[tb, kb[0][1], 'hold']] + [list(k) for k in kb[1:]] if kb[0][0] == tb else \
        head + [[tb, kb[0][1], 'hold']] + [list(k) for k in kb]


def clip_time(n, a, b):
    n = copy.deepcopy(n)
    if 'time' in n:
        t0, t1 = n['time']
        n['time'] = [t0 if tv(t0) >= a else a, t1 if tv(t1) <= b else b]
    else:
        n['time'] = [a, b]
    return n


def merge_nodes(a, b, tb, end=1e9, start=-1e9):
    if a.get('type') != b.get('type'):
        a, b = as_seq(a), as_seq(b)
    m = copy.deepcopy(a)
    ta, tbk = a.get('tracks', {}), b.get('tracks', {})
    keys = set(ta) | set(tbk)
    if keys:
        m['tracks'] = {}
        for k in sorted(keys, key=lambda k: list(ta).index(k) if k in ta else 99):
            m['tracks'][k] = merge_track(ta.get(k, track_default(a, k)), tbk.get(k, track_default(b, k)), tb)
    if 'frames' in a:
        fa = [f for f in a['frames'] if tv(f[0]) < tb]
        fb = [list(f) for f in b['frames'] if tv(f[0]) >= tb] or []
        before = [f for f in b['frames'] if tv(f[0]) < tb]
        lead = (before[-1][1] if before else b['frames'][0][1])
        if not fb or tv(fb[0][0]) > tb:
            fb = [[tb, lead]] + fb
        m['frames'] = [list(f) for f in fa] + fb
    if 'children' in a or 'children' in b:
        ca, cb = a.get('children', []), b.get('children', [])
        pairs, ua, ub = align(ca, cb)
        out = []
        ia = {id(x): x for x in ca}
        # rebuild in a stable order: walk B's order, inserting A-only children before their B neighbour
        pa = {id(x): y for x, y in pairs}
        pb = {id(y): x for x, y in pairs}
        k = 0
        for y in cb:
            if id(y) in pb:
                x = pb[id(y)]
                while k < len(ca) and ca[k] is not x:
                    if id(ca[k]) not in pa:
                        out.append(clip_time(ca[k], start, tb))
                    k += 1
                k += 1
                xm = merge_nodes(x, y, tb, end, start)
                if 'time' in x or 'time' in y:
                    xm['time'] = [x['time'][0] if 'time' in x else start, y['time'][1] if 'time' in y else end]
                out.append(xm)
            else:
                out.append(clip_time(y, tb, end))
        while k < len(ca):
            if id(ca[k]) not in pa:
                out.append(clip_time(ca[k], start, tb))
            k += 1
        m['children'] = out
    return m


def merge_siblings(kids, groups=None):
    """Merge adjacent-in-time copies; then order the result so every original beat group's
    paint order (z-order) is preserved (topological sort, stable)."""
    out, src = [], []  # src[i] = list of original indices merged into out[i]
    for j, k in enumerate(kids):
        merged = False
        for i in range(len(out) - 1, -1, -1):
            o = out[i]
            if 'time' in o and 'time' in k and abs(tv(o['time'][1]) - tv(k['time'][0])) < 1e-6 and base_name(o['id']) == base_name(k['id']) \
                    and same_struct(o, k):
                m = merge_nodes(o, k, tv(k['time'][0]), tv(k['time'][1]), tv(o['time'][0]))
                m['time'] = [o['time'][0], k['time'][1]]
                out[i] = m; src[i].append(j)
                merged = True
                break
        if not merged:
            out.append(k); src.append([j])
    if groups is None:
        return out
    where = {j: i for i, js in enumerate(src) for j in js}
    edges = {i: set() for i in range(len(out))}
    indeg = [0] * len(out)
    for g in groups:
        for a, b in zip(g, g[1:]):
            ia, ib = where[a], where[b]
            if ia != ib and ib not in edges[ia]:
                edges[ia].add(ib); indeg[ib] += 1
    order_, ready = [], sorted(i for i in range(len(out)) if indeg[i] == 0)
    while ready:
        i = ready.pop(0); order_.append(i)
        for b in sorted(edges[i]):
            indeg[b] -= 1
            if indeg[b] == 0:
                ready.append(b); ready.sort()
    if len(order_) != len(out):
        raise SystemExit('z-order conflict while merging; leave these copies unmerged')
    return [out[i] for i in order_]


def base_name(i):
    i = i or ''
    i = re.sub(r'#\d+$', '', i)
    i = re.sub(r'^(landing|clearance|departure|restage)-', '', i)
    while re.match(r'^(landing|clearance|departure|restage)-', i):
        i = re.sub(r'^(landing|clearance|departure|restage)-', '', i)
    i = re.sub(r'^b\d+-', '', i)
    return i


# ---------- simplify / round ----------
def rdp(keys, tol):
    if len(keys) < 3:
        return keys
    # only simplify runs of linear keys
    a, b = keys[0], keys[-1]
    dmax, idx = 0, 0
    for i in range(1, len(keys) - 1):
        t0, v0, t1, v1 = a[0], a[1], b[0], b[1]
        v = v0 + (v1 - v0) * ((keys[i][0] - t0) / (t1 - t0) if t1 != t0 else 0)
        d = abs(keys[i][1] - v)
        if d > dmax:
            dmax, idx = d, i
    if dmax > tol:
        return rdp(keys[:idx + 1], tol)[:-1] + rdp(keys[idx:], tol)
    return [a, b]


def simplify(tr, tol):
    if not is_keys(tr) or len(tr) < 3 or not plain(tr):
        return tr
    out, run = [tr[0]], [tr[0]]
    for k in tr[1:]:
        m = k[2] if len(k) > 2 else 'smooth'
        if m == 'linear':
            run.append(k)
        else:
            out.extend(rdp(run, tol)[1:]) if len(run) > 1 else None
            out.append(k)
            run = [k]
    if len(run) > 1:
        out.extend(rdp(run, tol)[1:])
    return out


def rnd(v, nd=4):
    if isinstance(v, float):
        r = round(v, nd)
        return int(r) if r == int(r) and abs(r) < 1e15 else r
    if isinstance(v, list):
        return [rnd(x, nd) for x in v]
    if isinstance(v, dict):
        return {k: rnd(x, nd) for k, x in v.items()}
    return v


def tidy_tracks(n):
    tr = n.get('tracks')
    if tr:
        for k, v in list(tr.items()):
            if isinstance(v, dict):
                continue
            tol = 0.02 if k in ('x', 'y', 'blur') else 0.0005 if k != 'pose' else 0.01
            v = simplify(v, tol)
            if is_keys(v) and plain(v) and all(abs(x[1] - v[0][1]) < 1e-9 for x in v if not isinstance(x[1], list)) and not isinstance(v[0][1], list):
                v = v[0][1]
            if is_keys(v) and plain(v):
                v = drop_flat(v)
            tr[k] = v
    for c in n.get('children', []):
        tidy_tracks(c)


def drop_flat(v):
    """Remove keys that change nothing: trailing repeats, and interior keys whose value equals
    both neighbours (both adjoining segments are constant, so the ease is irrelevant)."""
    v = list(v)
    while len(v) > 1 and abs(v[-1][1] - v[-2][1]) < 1e-9:
        v.pop()
    out = [v[0]]
    for i in range(1, len(v) - 1):
        if abs(v[i][1] - out[-1][1]) < 1e-9 and abs(v[i + 1][1] - v[i][1]) < 1e-9:
            continue
        out.append(v[i])
    if len(v) > 1:
        out.append(v[-1])
    return out


ORDER = ['id', 'why', 'type', 'asset', 'time', 'box', 'origin', 'clock', 'style', 'grid', 'frames', 'path', 'motionPath', 'tracks', 'children']


def order(n):
    o = {k: n[k] for k in ORDER if k in n}
    o.update({k: v for k, v in n.items() if k not in o})
    if 'children' in o:
        o['children'] = [order(c) for c in o['children']]
    return o


def rename(n, used, names):
    nid = base_name(n.get('id'))
    nid = names.get(n.get('id'), nid)
    if nid in used:
        j = 2
        while f'{nid}-{j}' in used:
            j += 1
        nid = f'{nid}-{j}'
    used.add(nid)
    n['id'] = nid
    for c in n.get('children', []):
        rename(c, used, names)


def dumps(o, ind=0):
    """JSON with one key per line for objects, short arrays inline, key lists one key per line."""
    sp = '  ' * ind
    if isinstance(o, dict):
        if not o:
            return '{}'
        items = [f'{sp}  {json.dumps(k)}: {dumps(v, ind + 1)}' for k, v in o.items()]
        return '{\n' + ',\n'.join(items) + '\n' + sp + '}'
    if isinstance(o, list):
        s = json.dumps(o, separators=(', ', ': '))
        if len(s) <= 110 and not any(isinstance(x, dict) for x in o):
            return s
        return '[\n' + ',\n'.join(sp + '  ' + dumps(x, ind + 1) for x in o) + '\n' + sp + ']'
    return json.dumps(o)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--names', help='JSON map old id -> new id (applied after folding)')
    a = ap.parse_args()
    s = json.load(open(a.inp))
    names = json.load(open(a.names)) if a.names else {}
    CUES.update(s.get('cues', {}))
    SHARED.update(s.get('tracks', {}))
    root = s['root']
    props = []
    for p in root['children']:
        p = copy.deepcopy(p)
        orig_ids = [c.get('id') for c in p.get('children', [])]
        p['children'] = [fold_all(c) for c in p.get('children', [])] if p.get('children') else []
        if not p['children']:
            del p['children']
        else:
            gmap = {}
            for j, c in enumerate(orig_ids):
                gmap.setdefault(re.sub(r'#\d+$', '', c or ''), []).append(j)
            p['children'] = merge_siblings(p['children'], list(gmap.values()))
        props.append(p)
    root['children'] = props
    tidy_tracks(root)
    used = set()
    for p in root['children']:
        used.add(p['id'])
    for p in root['children']:
        for c in p.get('children', []):
            rename(c, used, names)
    for p in root['children']:
        if p['id'] in names:
            p['id'] = names[p['id']]
    s['root'] = order(rnd(root))
    open(a.out, 'w').write(dumps(s) + '\n')


if __name__ == '__main__':
    main()
