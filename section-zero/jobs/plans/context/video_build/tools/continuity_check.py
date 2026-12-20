#!/usr/bin/env python3
"""Object-continuity check (G8 of vb_gate). Generic: no video names in code; objects come from a config file.

Rulings it enforces (Hadi 2026-12-20, RULINGS.md):
  R-CONTINUITY      the same object stays ONE asset across beats/scenes/units (one Blender source, same local centre).
  R-ARROWS-BLENDER  every arrow asset is a Blender object; a 2D arrow image never stands in for it.
  R-NO-DESTROY      an existing source is never replaced by a different one for the same object.

Config (JSON, default $OBJECTS_CONFIG or hidden_files/assets_line/OBJECTS.json):
  {"objects": [{"id": "...", "kind": "blender", "units": ["U5"],
                "source": "<path to .blend / scene script + object name>" | null,
                "source_sha256": "<64 hex>" | null,
                "stand_ins": ["asset ids that DEPICT the object without being renders of its source"],
                "stand_in_patterns": ["regex on asset id"]}],
   "arrow_exempt": {"<asset id>": "<reason + Hadi ref>"}}
Asset definitions (fragment/root `assets`) that are renders of an object carry
  "object": "<object id>", "source_sha256": "<sha of that object's source>", "kind": "blender"|"3d"|"scene-render".

Checks for a beat B with previous beat P (film order):
  C1 stand-in    B uses an asset listed/pattern-matched as a stand-in of an object -> FAIL (render it from the source).
  C2 one source  every asset of B and P tagged with object X has source_sha256 == X.source_sha256; X with no
                 registered source -> FAIL. Two different source shas for X across P->B -> FAIL (replacement).
  C4 vector arrow  a node drawn as a 2D vector path (type path/svg/line/...) whose id names an arrow -> FAIL
                 (R-ARROWS-BLENDER), unless its id is in arrow_exempt / arrow_exempt_patterns with a reason.
  Objects may also list node_patterns (regex on vector node ids that depict the object -> C1) and
  enforce: "warn" (findings reported with a WARN prefix, beat still passes) for objects whose single source is
  not frozen yet and that are not arrows. Visibility: continuity_scan.py / vb_gate use Visibility(), which
  attributes beat, scene, unit and legacy-picture nodes to every beat they are on screen in.
  C5 pinned     objects may pin members (asset ids) to members_src_prefix; a member id that now resolves to a file
                 outside that prefix is a replaced asset -> FAIL (R-NO-DESTROY).
  C3 arrow kind  an asset whose id names an arrow (arrow/fan/cluster/bundle/vector token) and is not a tagged
                 Blender/3D render of a registered object -> FAIL, unless listed in arrow_exempt with a reason.
"""
import json, os, re, sys

ARROW_RE = re.compile(r'(^|[-_.])(arrow|arrows|fan|cluster|bundle|vector|vectors)([-_.]|$)', re.I)
RENDER_KINDS = {'blender', '3d', 'scene-render', '3d-scene-render'}
DEFAULT_CFG = os.path.expanduser(
    '~/workspace/goals/section-zero-polish-through-language-space/hidden_files/assets_line/OBJECTS.json')


def load_cfg(path=None):
    path = path or os.environ.get('OBJECTS_CONFIG') or DEFAULT_CFG
    if not os.path.exists(path):
        return {'objects': [], 'arrow_exempt': {}}
    return json.load(open(path))


def used_assets(beat):
    if isinstance((beat or {}).get('_used'), (set, frozenset)):
        return set(beat['_used'])
    used = set()

    def walk(nodes):
        for n in nodes or []:
            if not isinstance(n, dict):
                continue
            for k in ('asset', 'mask'):
                if isinstance(n.get(k), str):
                    used.add(n[k])
            for f in n.get('frames') or []:
                if isinstance(f, list) and len(f) > 1 and isinstance(f[1], str):
                    used.add(f[1])
            for v in n.get('views') or []:
                if isinstance(v, list) and v and isinstance(v[0], str):
                    used.add(v[0])
            walk(n.get('children'))
    walk(((beat or {}).get('visual') or {}).get('nodes'))
    return used


def _stand_in_of(aid, objects):
    """Object a used asset id (or 'node:<id>' vector node) stands in for, else None."""
    for o in objects:
        if aid.startswith('node:'):
            nid = aid[5:]
            for p in o.get('node_patterns') or []:
                if re.search(p, nid):
                    return o['id']
            continue
        if aid in (o.get('stand_ins') or []):
            return o['id']
        for p in o.get('stand_in_patterns') or []:
            if re.search(p, aid):
                return o['id']
    return None


def _exempt(aid, cfg):
    ex = cfg.get('arrow_exempt') or {}
    if aid in ex or (aid.startswith('node:') and aid[5:] in ex):
        return True
    return any(re.search(p, aid[5:] if aid.startswith('node:') else aid) for p in (cfg.get('arrow_exempt_patterns') or {}))


def check(beat, prev, assets, cfg):
    """Return (ok, findings list of str). Findings for objects with enforce=warn start with 'WARN' and do not fail."""
    objects = cfg.get('objects') or []
    byid = {o['id']: o for o in objects}
    warn = {o['id'] for o in objects if str(o.get('enforce', 'block')).lower() == 'warn'}
    cur, before = used_assets(beat), used_assets(prev)
    bid = (beat or {}).get('id')
    pid = (prev or {}).get('id')
    out = []

    def add(obj, msg):
        out.append(('WARN ' if obj in warn else '') + msg)
    # C1 stand-ins (2D images or vector-drawn nodes depicting a registered object) in this beat
    for aid in sorted(cur):
        o = _stand_in_of(aid, objects)
        if o:
            add(o, f'C1 {bid}: {aid} is a 2D stand-in for object {o}; render that view from its single source')
    # C2 one source per object across prev -> this beat
    shas = {}
    for which, ids in ((pid, before), (bid, cur)):
        for aid in ids:
            if aid.startswith('node:'):
                continue
            ad = assets.get(aid) or {}
            ob = ad.get('object')
            if not ob:
                continue
            o = byid.get(ob)
            if o is None:
                out.append(f'C2 {which}: {aid} tags unknown object {ob}')
                continue
            if not o.get('source_sha256'):
                add(ob, f'C2 {which}: object {ob} has no registered single source (source_sha256 null)')
                continue
            sh = ad.get('source_sha256')
            shas.setdefault(ob, set()).add(sh)
            if sh != o['source_sha256']:
                add(ob, f'C2 {which}: {aid} renders object {ob} from source {str(sh)[:12]} != registered {o["source_sha256"][:12]} (replacement)')
    for ob, ss in shas.items():
        if len(ss) > 1:
            add(ob, f'C2 {pid}->{bid}: object {ob} switches source across the seam {sorted(str(x)[:12] for x in ss)}')
    # C5 pinned recurring asset replaced (R-NO-DESTROY): a registered member id must keep resolving to its pinned source dir
    for o in objects:
        mem = o.get('members')
        if not mem:
            continue
        pre = o.get('members_src_prefix') or ''
        ms = o.setdefault('_mset', set(mem))
        for aid in sorted(cur & ms):
            src = str((assets.get(aid) or {}).get('src') or '')
            if pre and src and not src.startswith(pre):
                out.append(f'C5 {bid}: {aid} (object {o["id"]}) now resolves to {src}, outside its pinned source {pre} (replacement, R-NO-DESTROY)')
    # C3 arrow-named image asset that is not a Blender render of a registered object
    # C4 arrow drawn as a 2D vector path (R-ARROWS-BLENDER: arrows are Blender objects)
    vec4 = []
    for aid in sorted(cur):
        if _exempt(aid, cfg) or _stand_in_of(aid, objects):
            continue
        if aid.startswith('node:'):
            if ARROW_RE.search(aid[5:]):
                vec4.append(aid[5:])
            continue
        if not ARROW_RE.search(aid):
            continue
        ad = assets.get(aid) or {}
        ob = ad.get('object')
        if ob in byid and str(ad.get('kind', '')).lower() in RENDER_KINDS and ad.get('source_sha256'):
            continue
        out.append(f'C3 {bid}: arrow asset {aid} is not a Blender render of a registered object (R-ARROWS-BLENDER)')
    if vec4:
        out.append(f'C4 {bid}: {len(vec4)} arrow(s) drawn as 2D vector paths, not a Blender object (R-ARROWS-BLENDER): '
                   + ', '.join(vec4[:6]) + (' ...' if len(vec4) > 6 else ''))
    out = list(dict.fromkeys(out))
    return (not [x for x in out if not x.startswith('WARN ')]), out

# ---- full visibility: which assets can a beat show? (beat + scene + unit + legacy picture tree) ----
INF = float('inf')
_SKIP_KEYS = {'children', 'id', 'why', 'note', 'type', 'time', 'tracks', 'style', 'box', 'path', 'layer', 'role'}


def _node_assets(n, assets):
    """Asset ids referenced by one node's own fields (children excluded)."""
    out = set()

    def grab(v):
        if isinstance(v, str):
            if v in assets:
                out.add(v)
        elif isinstance(v, list):
            for x in v:
                grab(x)
        elif isinstance(v, dict):
            for x in v.values():
                grab(x)
    for k, v in n.items():
        if k not in _SKIP_KEYS:
            grab(v)
    return out


def _win(n, lo, hi, base):
    t = n.get('time')
    if isinstance(t, list) and len(t) == 2 and all(isinstance(x, (int, float)) for x in t):
        lo, hi = max(lo, base + t[0]), min(hi, base + t[1])
    # an opacity track that ends at 0 hides the node after its last visible key (held-forever legacy groups)
    op = (n.get('tracks') or {}).get('opacity')
    if isinstance(op, list) and op:
        keys = [(base + float(k[0]), float(k[1])) for k in op
                if isinstance(k, list) and len(k) > 1 and isinstance(k[0], (int, float)) and isinstance(k[1], (int, float))]
        if keys and keys[0][0] >= lo - 1e-6 and keys[-1][0] <= hi + 1e-6:
            vis = [i for i, (_, v) in enumerate(keys) if v > 0.01]
            if not vis:
                return lo, lo
            first, last = vis[0], vis[-1]
            a = keys[first - 1][0] if first > 0 else lo
            b = keys[last + 1][0] if last + 1 < len(keys) else hi
            lo, hi = max(lo, a), min(hi, b)
    return lo, hi


VECTOR_TYPES = {'path', 'svg', 'poly', 'polygon', 'polyline', 'line', 'shape', 'cone3d'}


def _walk_timed(nodes, lo, hi, base, assets, out, vec=None):
    """Collect (asset, a, b) for nodes, times = base + node time, clipped to parent window.
    vec (optional list) collects ('node:<id>', a, b) for vector-drawn nodes (2D paths) - they depict objects too."""
    for n in nodes or []:
        if not isinstance(n, dict):
            continue
        a, b = _win(n, lo, hi, base)
        if b <= a:
            continue
        for aid in _node_assets(n, assets):
            out.append((aid, a, b))
        if vec is not None and str(n.get('type', '')).lower() in VECTOR_TYPES and n.get('id'):
            vec.append(('node:' + str(n['id']), a, b))
        _walk_timed(n.get('children'), a, b, base, assets, out, vec)


def _full_frame(n):
    b = n.get('box')
    return isinstance(b, list) and len(b) == 4 and b[0] <= 0 and b[1] <= 0 and b[2] >= 1280 and b[3] >= 720


def _opaque(n):
    op = ((n.get('tracks') or {}).get('opacity'))
    if isinstance(op, list) and op:
        try:
            if max(float(k[1]) for k in op if isinstance(k, list) and len(k) > 1) < 0.95:
                return False
        except (TypeError, ValueError):
            return False
    o = n.get('opacity', (n.get('style') or {}).get('opacity', 1))
    return not isinstance(o, (int, float)) or o >= 0.95


def _world3d(n):
    """A full-frame space3d that builds its own room (floor/wall/backdrop objects) paints over everything under it."""
    if str(n.get('type', '')).lower() != 'space3d':
        return False
    blob = json.dumps(n.get('prims') or n.get('objects') or n.get('children') or n.get('scene') or [])[:200000]
    return bool(re.search(r'"(id|asset)": "[^"]*(wall|floor|room|backdrop)', blob))


def _walk_covers(nodes, lo, hi, base, out):
    """Opaque full-frame backgrounds (style.background or a void/bg/black/backdrop image) hide the legacy picture."""
    for n in nodes or []:
        if not isinstance(n, dict):
            continue
        a, b = _win(n, lo, hi, base)
        if b <= a:
            continue
        nid = str(n.get('id', ''))
        bgish = (n.get('style') or {}).get('background') or re.search(r'void|(^|[-_])bg([-_]|$)|black|backdrop', str(n.get('asset') or nid), re.I)
        if _full_frame(n) and (bgish or _world3d(n)) and _opaque(n) and 'vignette' not in nid:
            out.append((a, b))
        _walk_covers(n.get('children'), a, b, base, out)


def _covered(iv, S, E):
    tot, cur = 0.0, S
    for a, b in sorted((max(a, S), min(b, E)) for a, b in iv if a < E and b > S):
        if b > cur:
            tot += b - max(a, cur)
            cur = b
    return tot / (E - S) if E > S else 0.0


class Visibility:
    """Index of every asset placement in a resolved spec, in film time (screen) or legacy source time."""

    def __init__(self, rspec):
        self.assets = dict(rspec.get('assets') or {})
        self.beats = rspec.get('beats') or []
        self.screen = []   # (aid, a, b) film seconds
        for L in rspec.get('_layers') or []:
            S = L.get('S', 0.0)
            _walk_timed(L.get('nodes'), S, S + L.get('dur', INF), S, self.assets, self.screen, self.screen)
        self.covers = []   # (a, b) film seconds where an opaque full-frame layer hides the legacy picture
        for L in rspec.get('_layers') or []:
            S = L.get('S', 0.0)
            _walk_covers(L.get('nodes'), S, S + L.get('dur', INF), S, self.covers)
        self.legacy = []   # (aid, a, b) root picture-tree source seconds
        root = rspec.get('root')
        if isinstance(root, dict):
            _walk_timed([root], -INF, INF, 0.0, self.assets, self.legacy, self.legacy)
        # occlusion inside the legacy tree: a later (painted-on-top) opaque full-frame node hides earlier placements
        self._lorder, self._lcov = [], []
        if isinstance(root, dict):
            self._legacy_order([root], -INF, INF, [0])
        self.src = {e['id']: e.get('src') for e in (rspec.get('sequence') or {}).get('_beats') or []}

    def _legacy_order(self, nodes, lo, hi, ctr):
        for n in nodes or []:
            if not isinstance(n, dict):
                continue
            a, b = _win(n, lo, hi, 0.0)
            if b <= a:
                continue
            ctr[0] += 1
            i = ctr[0]
            nid = str(n.get('id', ''))
            if _full_frame(n) and _opaque(n) and 'vignette' not in nid and (n.get('asset') or (n.get('style') or {}).get('background') or _world3d(n)):
                self._lcov.append((i, a, b))
            ids = list(_node_assets(n, self.assets))
            if str(n.get('type', '')).lower() in VECTOR_TYPES and n.get('id'):
                ids.append('node:' + nid)
            for aid in ids:
                self._lorder.append((aid, a, b, i))
            self._legacy_order(n.get('children'), a, b, ctr)

    def _legacy_visible(self, s, eps=0.05):
        out = set()
        for aid, a, b, i in self._lorder:
            lo, hi = max(a, s[0]), min(b, s[1])
            if hi - lo <= eps:
                continue
            if _covered([(ca, cb) for j, ca, cb in self._lcov if j > i], lo, hi) >= 0.9:
                continue
            out.add(aid)
        return out

    def beat_assets(self, beat):
        if not beat:
            return set()
        bid, S, E = beat.get('id'), beat.get('start'), beat.get('end')
        out = set()
        bn = []
        _walk_timed(((beat.get('visual') or {}).get('nodes')), 0.0, INF, 0.0, self.assets, bn, bn)
        out |= {x[0] for x in bn}
        if S is not None and E is not None:
            eps = 0.05
            out |= {aid for aid, a, b in self.screen if a < E - eps and b > S + eps}
            s = self.src.get(bid) or ((beat.get('timing') or {}).get('src'))
            bn_cover = []
            _walk_covers(((beat.get('visual') or {}).get('nodes')), S, E, S, bn_cover)
            if s and _covered(self.covers + bn_cover, S, E) < 0.9:
                out |= self._legacy_visible(s, eps)
        return out


def check_sets(bid, cur, pid, before, assets, cfg):
    """check() on precomputed visible asset sets."""
    return check({'id': bid, '_used': cur}, {'id': pid, '_used': before} if pid else None, assets, cfg)


def selftest():
    sha = 'a' * 64
    cfg = {'objects': [{'id': 'obj-cluster', 'kind': 'blender', 'units': ['UX'], 'source': 'x.blend#Cluster',
                        'source_sha256': sha, 'stand_ins': ['ux-p121-plate'], 'stand_in_patterns': [r'^ux-b\d+-k\d+$']}],
           'arrow_exempt': {}}
    nodes = lambda *ids: {'visual': {'nodes': [{'type': 'image', 'asset': i} for i in ids]}}
    good = {'ux-cluster-v1': {'object': 'obj-cluster', 'source_sha256': sha, 'kind': 'blender'},
            'ux-cluster-v2': {'object': 'obj-cluster', 'source_sha256': sha, 'kind': 'blender'}}
    bad = dict(good, **{'ux-cluster-new': {'object': 'obj-cluster', 'source_sha256': 'b' * 64, 'kind': 'blender'},
                        'ux-arrow-flat': {'kind': 'image'}, 'ux-p121-plate': {}, 'ux-b051-k3': {}})
    cases = [
        ('same object same source across seam', dict(id='B2', **nodes('ux-cluster-v2')), dict(id='B1', **nodes('ux-cluster-v1')), good, True, None),
        ('PDF plate stand-in (the U5 failure)', dict(id='B2', **nodes('ux-p121-plate')), dict(id='B1', **nodes('ux-cluster-v1')), bad, False, 'C1'),
        ('keyframe crop stand-in by pattern', dict(id='B2', **nodes('ux-b051-k3')), dict(id='B1', **nodes()), bad, False, 'C1'),
        ('source replaced across the seam', dict(id='B2', **nodes('ux-cluster-new')), dict(id='B1', **nodes('ux-cluster-v1')), bad, False, 'C2'),
        ('2D arrow image', dict(id='B2', **nodes('ux-arrow-flat')), dict(id='B1', **nodes()), bad, False, 'C3'),
    ]
    fails = 0
    for name, b, p, assets, want_ok, want_code in cases:
        ok, f = check(b, p, assets, cfg)
        good_case = ok == want_ok and (want_code is None or any(x.startswith(want_code) for x in f))
        print(('PASS ' if good_case else 'FAIL ') + name + (f' -> {f[0]}' if f else ''))
        fails += not good_case
    cfg2 = dict(cfg, objects=[dict(cfg['objects'][0], source_sha256=None)])
    ok, f = check(dict(id='B2', **nodes('ux-cluster-v1')), {}, good, cfg2)
    c = (not ok) and any('no registered single source' in x for x in f)
    print(('PASS ' if c else 'FAIL ') + 'object without a registered source blocks' + (f' -> {f[0]}' if f else ''))
    fails += not c
    # --- coverage cases (2026-12-20 G8 coverage worker) ---
    cfg3 = {'objects': [dict(cfg['objects'][0]),
                        {'id': 'obj-pair', 'kind': 'blender', 'source': None, 'source_sha256': None,
                         'node_patterns': [r'^ux-b043-arrow-pair$']},
                        {'id': 'obj-boat', 'kind': 'blender', 'enforce': 'warn', 'source': None, 'source_sha256': None,
                         'stand_ins': ['ux-boat-card']}],
            'arrow_exempt': {}, 'arrow_exempt_patterns': {'^ux-ok-arrow$': 'test exemption'}}
    more = [
        ('vector arrow path (C4)', {'id': 'B2', '_used': {'node:ux-b078-arrow-boat'}}, False, 'C4'),
        ('vector node depicting a registered object (node_patterns, C1)', {'id': 'B2', '_used': {'node:ux-b043-arrow-pair'}}, False, 'C1'),
        ('warn-level object reports but passes', {'id': 'B2', '_used': {'ux-boat-card'}}, True, 'WARN C1'),
        ('exempt vector arrow passes', {'id': 'B2', '_used': {'node:ux-ok-arrow'}}, True, None),
    ]
    cfg3['objects'].append({'id': 'obj-book', 'kind': 'image', 'members': ['ux-book-01'], 'members_src_prefix': 'assets/books/'})
    more.append(('pinned member resolving outside its pinned source (C5)', {'id': 'B2', '_used': {'ux-book-01'}}, False, 'C5'))
    _assets5 = {'ux-book-01': {'src': 'assets/new-books/b.png'}}
    for name, b, want_ok, want_code in more:
        ok, f = check(b, None, _assets5, cfg3)
        good_case = ok == want_ok and (want_code is None or any(x.startswith(want_code) for x in f)) and (want_code or not f)
        print(('PASS ' if good_case else 'FAIL ') + name + (f' -> {f[0]}' if f else ''))
        fails += not good_case
    # visibility: scene-layer node attributed by film time; opacity fade ends a held legacy node; opaque bg hides legacy
    rs = {'assets': {'ux-p121-plate': {}, 'ux-old-cluster': {}},
          'beats': [{'id': 'B1', 'start': 0.0, 'end': 5.0, 'visual': {}}, {'id': 'B2', 'start': 5.0, 'end': 10.0, 'visual': {}},
                    {'id': 'B3', 'start': 10.0, 'end': 15.0, 'visual': {}}],
          '_layers': [{'scene': 'S1', 'S': 5.0, 'dur': 5.0, 'nodes': [{'id': 'n', 'type': 'image', 'asset': 'ux-p121-plate', 'time': [0, 5]}]},
                      {'scene': 'S2', 'S': 10.0, 'dur': 5.0, 'nodes': [{'id': 'bg', 'type': 'group', 'box': [0, 0, 1280, 720], 'time': [0, 5], 'style': {'background': '#000'}}]}],
          'root': {'id': 'film', 'children': [{'id': 'held', 'type': 'image', 'asset': 'ux-old-cluster', 'time': [0, 1e9],
                                               'tracks': {'opacity': [[0, 1], [3, 1], [3.5, 0]]}},
                                              {'id': 'ux-held-arrow', 'type': 'path', 'time': [0, 1e9]}]},
          'sequence': {'_beats': [{'id': 'B1', 'src': [0, 5]}, {'id': 'B2', 'src': [5, 10]}, {'id': 'B3', 'src': [10, 15]}]}}
    V = Visibility(rs)
    s1, s2, s3 = (V.beat_assets(b) for b in rs['beats'])
    vcases = [('scene-layer plate is attributed to the beat it is on screen in', 'ux-p121-plate' in s2 and 'ux-p121-plate' not in s1),
              ('opacity track ending at 0 ends a held legacy node', 'ux-old-cluster' in s1 and 'ux-old-cluster' not in s2),
              ('held legacy vector arrow seen until an opaque bg covers it', 'node:ux-held-arrow' in s2 and 'node:ux-held-arrow' not in s3)]
    for name, c in vcases:
        print(('PASS ' if c else 'FAIL ') + name)
        fails += not c
    print('SELFTEST', 'OK' if not fails else f'FAILED {fails}')
    return fails == 0


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(0 if selftest() else 1)
    print(__doc__)
