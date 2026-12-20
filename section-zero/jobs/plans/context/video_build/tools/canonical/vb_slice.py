"""Gate-side scene slice for G6 capture (W11, 2026-12-19). Video-agnostic: knows only muse-scene/2 structure.

The player builds every node of the whole film at load and decodes every image it names; a whole-film
capture of 3 frames therefore needs GBs of decoded images and OOMs Chromium. This writes a SLICED copy of
the include-joined scene (NOT sequence-resolved, so the player derives every time itself exactly as for the
real root) next to the root (same dir -> relative asset srcs resolve), in which:
  * timing / beats / words / audio / music / cues / signals / variants are untouched (frame numbers and
    anchors identical);
  * a picture subtree is dropped only if (a) its visible span, resolved exactly as the player does
    (cues, @beat anchors via scene_sequence.resolve_anchors, ancestor clocks mapped piecewise-linearly),
    is certainly outside the capture window [first frame - pad, last frame + pad], (b) it carries an
    image-type asset (image/sequence/atlas/views/video/mask/plane/sprite prims), and (c) no node id inside
    it is named anywhere else in the scene (cords, leaders, follow, anchors stay intact);
  * a kept sequence's frames list keeps only frames that can be shown inside the window (exact rule:
    frames inside the window plus the last frame at/before each window start, or the original first);
  * asset entries no string in the sliced scene names any more are dropped.
Any span it cannot resolve with certainty is KEPT (conservative). Root legacy picture: the window is
mapped film time -> source time through sequence._beats (contentTime), per beat.
"""
import copy, json, os, sys

INF = float('inf')
IMG_TYPES = {'image', 'sequence', 'atlas', 'views', 'video'}


class Unknown(Exception):
    pass


def _time(v, cues, seen=()):
    if isinstance(v, bool):
        raise Unknown(v)
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        name, off = v, 0.0
    elif isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and isinstance(v[1], (int, float)):
        name, off = v[0], float(v[1])
    else:
        raise Unknown(v)
    if name not in cues or name in seen:
        raise Unknown(v)
    return _time(cues[name], cues, seen + (name,)) + off


def _map_clock(m, t):          # twin of player.js mapClock
    if not m:
        return t
    if t <= m[0][0]:
        return m[0][1] + (t - m[0][0])
    for i in range(1, len(m)):
        a, b = m[i - 1]; c, d = m[i]
        if t <= c:
            return b + (t - a) * (d - b) / (c - a)
    a, b = m[-1]
    return b + (t - a)


def _map_iv(m, a, b):
    """image of [a,b] under a piecewise-linear clock (exact: endpoints + breakpoints inside)."""
    pts = [a, b] + [c for c, _ in (m or []) if a < c < b]
    vals = [_map_clock(m, p) for p in pts]
    return (min(vals), max(vals))


def _has_image(n):
    if isinstance(n, list):
        return any(_has_image(x) for x in n)
    if not isinstance(n, dict):
        return False
    if n.get('type') in IMG_TYPES or n.get('mask') or n.get('asset') or n.get('atlas') or n.get('frames') or n.get('views'):
        return True
    return any(_has_image(v) for k, v in n.items() if k not in ('time', 'tracks', 'clock'))


def _has_type(n, t):
    if isinstance(n, list):
        return any(_has_type(x, t) for x in n)
    if isinstance(n, dict):
        return n.get('type') == t or any(_has_type(v, t) for v in n.values())
    return False


def _ids(n, out):
    if isinstance(n, list):
        for x in n: _ids(x, out)
    elif isinstance(n, dict):
        if isinstance(n.get('id'), str) and n['id']:
            out.add(n['id'])
        for k, v in n.items():
            _ids(v, out)
    return out


def _strings(v, out, skip_id_key=True):
    """every string value (dict values / list items), not keys; 'id' fields of dicts excluded."""
    if isinstance(v, list):
        for x in v: _strings(x, out, skip_id_key)
    elif isinstance(v, dict):
        for k, x in v.items():
            if skip_id_key and k == 'id' and isinstance(x, str):
                continue
            _strings(x, out, skip_id_key)
    elif isinstance(v, str):
        out[v] = out.get(v, 0) + 1
    return out


def _strip_prose(v):
    if isinstance(v, list):
        return [_strip_prose(x) for x in v]
    if isinstance(v, dict):
        return {k: _strip_prose(x) for k, x in v.items() if k not in ('why', 'note', 'notes', 'clock_why', '_readme')}
    return v


class Slicer:
    def __init__(self, cues, referenced, shared=None, all_types=False):
        self.all_types = all_types
        self.cues = cues; self.referenced = referenced; self.shared = shared or {}
        self.dropped = 0; self.kept_unknown = 0; self.frames_dropped = 0; self.stills_aliased = 0

    def node(self, raw, res, ivs):
        """raw: node to keep/prune (mutated); res: same node with anchors resolved (numbers);
        ivs: list of [a,b] intervals in the node's PARENT time, or None = unknown (keep everything).
        returns False if the node should be dropped."""
        child_ivs = None
        if ivs is not None:
            try:
                span = [_time(x, self.cues) for x in res['time']] if res.get('time') is not None else [-INF, INF]
                clock = [[_time(a, self.cues), float(b)] for a, b in res['clock']] if res.get('clock') else None
                hit = [(max(a, span[0]), min(b, span[1])) for a, b in ivs if span[0] <= b and span[1] > a]
                if not hit:
                    if (_has_image(raw) or (self.all_types and not _has_type(raw, 'space3d'))) and not (_ids(raw, set()) & self.referenced):
                        self.dropped += 1
                        return False
                child_ivs = [_map_iv(clock, a, b) for a, b in hit]
            except (Unknown, KeyError, TypeError, ValueError, ZeroDivisionError):
                child_ivs = None; self.kept_unknown += 1
        if child_ivs is not None and raw.get('type') == 'sequence' and isinstance(raw.get('frames'), list):
            try:
                ft = [_time(f[0], self.cues) for f in res['frames']]
                keep = set()
                for a, b in child_ivs:
                    for i, t in enumerate(ft):
                        if a <= t <= b: keep.add(i)
                    before = [i for i, t in enumerate(ft) if t <= a]
                    keep.add(before[-1] if before else 0)
                if len(keep) < len(ft):
                    self.frames_dropped += len(ft) - len(keep)
                    raw['frames'] = [f for i, f in enumerate(raw['frames']) if i in keep]
            except (Unknown, KeyError, TypeError, ValueError, IndexError):
                pass
        if child_ivs is not None and raw.get('type') == 'views' and isinstance(raw.get('views'), list) and len(raw['views']) > 1:
            self.views(raw, res, child_ivs)
        kids, rkids = raw.get('children'), res.get('children')
        if isinstance(kids, list) and isinstance(rkids, list) and len(kids) == len(rkids):
            raw['children'] = [k for k, r in zip(kids, rkids) if self.node(k, r, child_ivs)]
        return True

    def track(self, v, shared, depth=0):
        """player Scene.track twin, restricted to forms whose value range is certain; else Unknown."""
        if isinstance(v, bool):
            raise Unknown(v)
        if isinstance(v, (int, float)):
            return float(v)
        if isinstance(v, dict):
            if 'use' in v and depth < 8:
                if v['use'] not in shared: raise Unknown(v)
                return self.track(shared[v['use']], shared, depth + 1)
            if 'keys' in v and v.get('interp') in (None, 'log'):
                return self.track(v['keys'], shared, depth + 1)
            raise Unknown(v)            # base/add signals, spline: range not certain
        if isinstance(v, list) and v:
            if all(isinstance(k, dict) and 'at' in k and 'value' in k for k in v):
                return [(_time(k['at'], self.cues), float(k['value']), 'hold' if k.get('hold') else k.get('ease')) for k in v]
            if all(isinstance(k, list) and len(k) >= 2 for k in v):
                out = []
                for k in v:
                    mode = k[2] if len(k) > 2 else None
                    if isinstance(mode, list) and not (mode[0] == 'bezier' and 0 <= mode[2] <= 1 and 0 <= mode[4] <= 1):
                        raise Unknown(mode)   # overshooting ease
                    out.append((_time(k[0], self.cues), float(k[1]), mode))
                return out
        raise Unknown(v)

    def value_range(self, tr, a, b):
        """[min,max] of a keyed track over [a,b] (every bounded ease stays between neighbouring keys)."""
        if isinstance(tr, float):
            return tr, tr
        ts = [k[0] for k in tr]
        idx = [i for i, t in enumerate(ts) if a <= t <= b]
        before = [i for i, t in enumerate(ts) if t < a]; after = [i for i, t in enumerate(ts) if t > b]
        if before: idx.append(before[-1])
        if after: idx.append(after[0])
        if not idx: idx = [0]
        vals = [tr[i][1] for i in idx]
        return min(vals), max(vals)

    def views(self, raw, res, ivs):
        try:
            if 'pose' not in (res.get('tracks') or {}):
                lo = hi = 0.0
            else:
                tr = self.track(res['tracks']['pose'], self.shared)
                rr = [self.value_range(tr, a, b) for a, b in ivs]
                if not rr: return
                lo, hi = min(r[0] for r in rr), max(r[1] for r in rr)
        except (Unknown, KeyError, TypeError, ValueError, IndexError):
            self.kept_unknown += 1; return
        n = len(raw['views'])
        k0 = max(0, int(lo // 1) - 1); k1 = min(n - 1, int(-(-hi // 1)) + 1)     # floor-1 .. ceil+1 (round/blend/warp safe)
        if k0 == 0 and k1 == n - 1: return
        for i, v in enumerate(raw['views']):
            if i < k0 or i > k1:
                j = k0 if i < k0 else k1
                if isinstance(v, list) and v and v[0] != raw['views'][j][0]:
                    v[0] = raw['views'][j][0]; self.stills_aliased += 1   # never shown: same decoded image as a kept still

    def nodes(self, raw_list, res_list, ivs):
        if not isinstance(raw_list, list) or not isinstance(res_list, list) or len(raw_list) != len(res_list):
            return raw_list
        return [k for k, r in zip(raw_list, res_list) if self.node(k, r, ivs)]


def slice_scene(root_path, frames, pad_s=1.0, capture_dir=None, all_types=None):
    """returns (sliced spec dict, stats). frames: list of frame numbers that will be rendered."""
    sys.path.insert(0, capture_dir or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(root_path))), 'capture'))
    import scene_include, scene_sequence
    raw = scene_include.resolve(json.load(open(root_path)), root_path)       # include-joined, NOT sequence-resolved
    if not raw.get('sequence'):
        raise ValueError('slice needs a beat-sequence scene')
    rs = scene_sequence.resolve(copy.deepcopy(raw))
    fps = rs.get('fps', 30)
    F0 = min(frames) / fps - pad_s; F1 = max(frames) / fps + pad_s
    index = {b['id']: b for b in rs['beats']}
    cues = raw.get('cues') or {}
    assets_before = len(raw.get('assets') or {})
    # ids named anywhere (cords from/to, leaders, follow views, anchors...) are never pruned
    # runtime-read places only: picture trees, layer nodes, top-level spaces/warps/cameras/tracks/signals/variants,
    # plus visual.layers/camera declarations of containers that are on screen in the window (space3d reads them as
    # _visual). Declarations of off-window containers and prose keys (why/note) never pin a node.
    def on(c):
        return c.get('start') is not None and c['start'] <= F1 and c['end'] > F0
    ref_src = [raw.get(k) for k in ('root', 'variants', 'spaces', 'warps', 'cameras', 'tracks', 'signals', 'cues')]
    for coll in ('units', 'scenes', 'beats'):
        for c, r in zip(raw.get(coll) or [], rs.get(coll) or []):
            vis = c.get('visual') or {}
            ref_src.append(vis.get('nodes'))
            if on(r): ref_src.append({k: v for k, v in vis.items() if k != 'nodes'})
    referenced = set(_strings(_strip_prose(ref_src), {}))
    if all_types is None:
        all_types = os.environ.get('VB_SLICE_ALL_TYPES', '0') == '1'
    sl = Slicer(cues, referenced, raw.get('tracks') or {}, all_types)
    # root legacy picture: film window -> source-time intervals (contentTime per beat)
    src_ivs = []
    for e in rs['sequence']['_beats']:
        S, d, s = e['S'], e['dur'], e.get('src')
        if not s or S > F1 or S + d < F0:
            continue
        a = s[0] + min(max(F0 - S, 0.0), s[1] - s[0]); b = s[0] + min(max(F1 - S, 0.0), s[1] - s[0])
        src_ivs.append((a, b))
    if raw.get('root'):
        if not sl.node(raw['root'], copy.deepcopy(raw['root']), src_ivs):
            raw['root'] = {'id': raw['root'].get('id', 'root'), 'type': 'group', 'children': []}
    # unit / scene / beat layers (container-local clocks; drawn only inside [S, S+dur))
    def layer(container, S, E, zero):
        vis = container.get('visual') or {}
        ns = vis.get('nodes')
        if not ns:
            return
        res = scene_sequence.resolve_anchors(copy.deepcopy(ns), index, zero)
        ivs = [(max(F0, S) - zero, min(F1, E) - zero)] if (S <= F1 and E > F0) else []
        vis['nodes'] = sl.nodes(ns, res, ivs)
    rb = {b['id']: b for b in rs['beats']}
    for u, ru in zip(raw.get('units') or [], rs.get('units') or []):
        if ru.get('start') is not None: layer(u, ru['start'], ru['end'], ru['start'])
    for sc, rsc in zip(raw.get('scenes') or [], rs.get('scenes') or []):
        if rsc.get('start') is not None: layer(sc, rsc['start'], rsc['end'], rsc['start'])
    for b in raw.get('beats') or []:
        r = rb[b['id']]; layer(b, r['start'], r['end'], r['start'])
    # drop asset entries nothing names any more
    names = _strings({k: v for k, v in raw.items() if k != 'assets'}, {}, skip_id_key=False)
    raw['assets'] = {k: v for k, v in (raw.get('assets') or {}).items() if k in names}
    stats = {'window_s': [round(F0, 3), round(F1, 3)], 'nodes_dropped': sl.dropped, 'frames_dropped': sl.frames_dropped, 'views_stills_aliased': sl.stills_aliased,
             'kept_unresolved': sl.kept_unknown, 'assets': [assets_before, len(raw['assets'])]}
    return raw, stats


def write_slice(root_path, beat, frames, pad_s=1.0):
    spec, stats = slice_scene(root_path, frames, pad_s)
    out = os.path.join(os.path.dirname(os.path.abspath(root_path)), f'.vbgate-slice-{beat}-{os.getpid()}.json')  # per-process: two gate runs of one beat must not unlink each other's slice (L1 2026-12-19)
    tmp = out + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(spec, f, separators=(',', ':'))
    os.replace(tmp, out)
    return out, stats


if __name__ == '__main__':      # python vb_slice.py ROOT BEAT f1,f2,f3  -> writes the slice, prints stats
    p, st = write_slice(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')])
    print(p, json.dumps(st))
