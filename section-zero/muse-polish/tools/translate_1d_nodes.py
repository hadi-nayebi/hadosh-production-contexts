#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): rewrite the few ChatGPT 1D player features
that player v2 does not have into plain muse-scene/2 JSON. Reads/writes JSON only - no pixels.

  python translate_1d_nodes.py IN.json OUT.json

  tagLoop                 -> generic "cord" node (from = eye, to = peg; tracks length/catch/bow)
  glazeSweep track        -> generic "sweep" track (same band shape, player default)
  stationTransfer+transfer-> an x track (x += sourceInset + (target.x - source.x + targetInset - sourceInset) * transfer)
  jawTravel*jawOpening    -> an x track (keys of the jawOpening track scaled by jawTravel)
  opposedLight (degrees)  -> an opacity track sampled every 1/60 s: (1 - cos(angle)) / 2
  stationIndex+stationProgress -> an x track (offset between station x positions, sampled every 1/60 s);
                          a node that already has x gets a parent group '<id>-index' carrying the offset
The 1D semantics were read from ChatGPT's 1D index.html as data (makeTagLoop, buildNode).
"""
import json, math, sys

src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
cues, shared = d['cues'], d['tracks']
ids = {}


def index(n):
    if 'id' in n:
        ids[n['id']] = n
    for c in n.get('children', []):
        index(c)


index(d['root'])


def tv(v):
    if isinstance(v, (int, float)):
        return v
    n, o = (v if isinstance(v, list) else [v, 0])
    return (tv(n) if isinstance(n, list) else tv(cues[n])) + o


def keys(v):
    if isinstance(v, dict) and 'use' in v:
        return keys(shared[v['use']])
    return v


def sample(k, t):
    """player v2 sample(): ease names the segment arriving at a key; default smoothstep"""
    if isinstance(k, (int, float)):
        return k
    if t <= tv(k[0][0]):
        return k[0][1]
    for (a, va, *_), (b, vb, *m) in zip(k, k[1:]):
        ta, tb = tv(a), tv(b)
        if t <= tb:
            u = 0 if tb == ta else max(0, min(1, (t - ta) / (tb - ta)))
            mode = m[0] if m else 'smooth'
            e = u if mode == 'linear' else (1.0 if u >= 1 else 0.0) if mode == 'hold' else u * u * (3 - 2 * u)
            return va + (vb - va) * e
    return k[-1][1]


def scaled(k, a, b):
    """keys -> a + b * value, ease kept"""
    return [[t, round(a + b * v, 4)] + rest for t, v, *rest in k]


log = []


def station_x(n):
    """stationIndex + stationProgress -> x offset keys (1D buildNode: offset = stops[floor(p)] lerp stops[ceil(p)];
    stops = station.box.x (+ relativeTo.box.x) - base.box.x; before `engage` the progress is `parkAt`).
    Exact where a key segment stays inside one stop interval; otherwise sampled every 1/60 s, linear."""
    si = n.pop('stationIndex')
    base = ids[si['base']]['box'][0]
    stops = []
    for ref in si['stations']:
        sid = ref if isinstance(ref, str) else ref['id']
        rel = ids[ref['relativeTo']]['box'][0] if isinstance(ref, dict) and 'relativeTo' in ref else 0
        stops.append(ids[sid]['box'][0] + rel - base)
    k = keys(n.setdefault('tracks', {}).pop('stationProgress', 0))
    if isinstance(k, (int, float)):
        k = [[0, k]]
    eng = tv(si['engage']) if 'engage' in si else None
    park = si.get('parkAt', 0)

    def off(p):
        p = max(0, min(len(stops) - 1, p))
        a, b = math.floor(p), math.ceil(p)
        return stops[a] + (stops[b] - stops[a]) * (p - a)

    def prog(t):
        return park if eng is not None and t < eng else sample(k, t)

    out = []
    t0, t1 = tv(k[0][0]), tv(k[-1][0])
    if eng is not None:
        t0 = min(t0, eng - 1 / 60)
        t1 = max(t1, eng)
    f = math.floor(t0 * 60)
    while f / 60 <= t1 + 1 / 60:
        t = f / 60
        out.append([round(t, 4), round(off(prog(t)), 3), 'linear'])
        f += 1
    out = [q for i, q in enumerate(out) if i in (0, len(out) - 1) or not (out[i - 1][1] == q[1] == out[i + 1][1])]
    return out, stops


def wrap_station_nodes(n):
    """a node with both its own x track and a stationIndex gets a parent group carrying the station offset"""
    kids = []
    for c in n.get('children', []):
        wrap_station_nodes(c)
        if 'stationIndex' in c and 'x' in c.get('tracks', {}):
            xk, stops = station_x(c)
            kids.append({'id': c['id'] + '-index', 'type': 'group', 'box': [0, 0, 1, 1], 'time': c['time'],
                         'tracks': {'x': xk}, 'children': [c]})
            log.append('stationIndex->x on wrapper %s-index (stops %s)' % (c['id'], stops))
        else:
            kids.append(c)
    if 'children' in n:
        n['children'] = kids


wrap_station_nodes(d['root'])


def walk(n):
    tr = n.get('tracks', {})
    if 'stationIndex' in n:
        xk, stops = station_x(n)
        bx = n.get('box', [0, 0])[0]
        tr['x'] = [[t, round(bx + v, 3), e] for t, v, e in xk]
        log.append('stationIndex->x %s (stops %s)' % (n['id'], stops))
    if n.get('type') == 'tagLoop':
        n['type'] = 'cord'
        n['from'], n['to'] = n.pop('eye'), n.pop('peg')
        n.pop('refs', None)
        st = []
        for s in n['strokes']:
            q = {'color': s['stroke'], 'width': s['stroke-width']}
            if 'opacity' in s:
                q['opacity'] = s['opacity']
            if 'stroke-dasharray' in s:
                q['dash'] = s['stroke-dasharray']
            if 'transform' in s:
                dx, dy = s['transform'].replace('translate(', '').rstrip(')').split()
                q['dx'], q['dy'] = float(dx), float(dy)
            st.append(q)
        n['strokes'] = st
        tr['length'] = tr.pop('freeLength')
        log.append('cord ' + n['id'])
    if 'glazeSweep' in tr:
        tr['sweep'] = tr.pop('glazeSweep')
        log.append('sweep ' + n['id'])
    if 'stationTransfer' in n:
        s = n.pop('stationTransfer')
        a, b = ids[s['from']]['box'][0], ids[s['to']]['box'][0]
        si, ti = s.get('sourceInset', 0), s.get('targetInset', 0)
        r0, r1 = si, b - a + ti - si
        T = keys(tr.pop('transfer'))
        xk = keys(tr.get('x', [[T[0][0], 0]]))
        assert isinstance(xk, list) and tv(xk[-1][0]) <= tv(T[0][0]), n['id']
        last = xk[-1][1]
        tr['x'] = scaled(xk, r0, 1) + scaled(T, last + r0, r1)
        log.append('transfer->x %s (%g + %g*transfer)' % (n['id'], r0, r1))
    if 'jawTravel' in n:
        j = n.pop('jawTravel')
        assert 'x' not in tr, n['id']
        tr['x'] = scaled(keys(tr.pop('jawOpening')), 0, j)
        log.append('jaw->x %s (%g)' % (n['id'], j))
    if 'opposedLight' in tr:
        k = keys(tr.pop('opposedLight'))
        assert 'opacity' not in tr, n['id']
        t0, t1 = tv(k[0][0]), tv(k[-1][0])
        ok = []
        f = math.floor(t0 * 60)
        while f / 60 <= t1 + 1 / 60:
            t = f / 60
            ok.append([round(t, 4), round((1 - math.cos(math.radians(sample(k, t)))) / 2, 4), 'linear'])
            f += 1
        ok = [q for i, q in enumerate(ok) if i in (0, len(ok) - 1) or not (ok[i - 1][1] == q[1] == ok[i + 1][1])]
        tr['opacity'] = ok
        log.append('opposedLight->opacity %s (%d keys)' % (n['id'], len(ok)))
    if tr:
        n['tracks'] = tr
    for c in n.get('children', []):
        walk(c)


walk(d['root'])
d['provenance'] = d.get('provenance', '') + ' | 1D-only features rewritten as generic JSON by tools/translate_1d_nodes.py'
json.dump(d, open(out, 'w'), indent=1)
print('\n'.join(log))
