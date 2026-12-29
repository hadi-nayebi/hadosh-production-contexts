"""Staged kit addition (U3-KIT-STAGING, Dec 25 2026) -- FIX-PATTERNS P5c.

Arrows keep a fixed world size over their life; perspective alone makes
near heads bigger and far heads smaller (Hadi Dec 24 15:18 world-space rule:
"No screen anchoring or camera-derived placement, size or rotation").
Readability is MEASURED (head px vs kit MIN_HEAD_PX), never forced per frame.

Method source: section_zero_standards world-space rule; FIX-PATTERNS P5c;
kit/arrows.py names the camera-derived functions this refuses
(perspective_factor, view_fit_head_length, MIN_SHAFT_PX floors, bake_base_cap).

Plain Python. Merge into kit after the Unit 2 render frees kit/.
"""
import ast
import math
import os
import re
import sys

_KIT = os.path.dirname(os.path.abspath(__file__))
if os.path.isdir(_KIT) and _KIT not in sys.path:
    sys.path.append(_KIT)
import arrows as _KA                       # noqa: E402  kit grammar, read-only (stable_overlap_factors)
from arrow_seat import parse_overlap, overlap_timing, expected_head, TOL_RATIO  # noqa: E402  ONE declared overlap {factor, mode, source, timing}

CAMERA_NAMES = frozenset({'perspective_factor', 'view_fit_head_length', 'MIN_SHAFT_PX',
                          'bake_base_cap', 'world_to_camera_view', 'scene.camera',
                          'camera', 'radial'})
SCALE_PATH = re.compile(r'^(scale|delta_scale)$')
TOL_DIM = 1e-6


def camera_refs(source):
    """Names/attributes in placement/sizing source that read the camera.
    Fails closed: unparseable source raises SyntaxError (never 'no refs')."""
    tree = ast.parse(source)
    hits = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in CAMERA_NAMES:
            hits.add(node.id)
        elif isinstance(node, ast.Attribute) and node.attr in CAMERA_NAMES:
            hits.add(node.attr)
        elif isinstance(node, ast.alias) and node.name.split('.')[-1] in CAMERA_NAMES:
            hits.add(node.name)
    return sorted(hits)


SPAN_KINDS = ('entrance', 'exit', 'overlap')
DOT_MAX = 0.05     # entrance starts as a dot: kit draw_on 0.03, v6 1e-5 (standards: grow from ~3% dot)
TOL_MONO = 1e-9
OVL_REL = 1e-3     # overlap episode dims vs kit-grammar expectation (float32 keys sit far inside this)
KEY_FIELDS = (('scale', 'scale_keys'), ('delta_scale', 'delta_scale_keys'))


def _span_ok(sp, life):
    """A declared size span: {kind, first, last} inside life. entrance must start
    at life first, exit must end at life last, overlap carries world_overlap True."""
    if not isinstance(sp, dict) or sp.get('kind') not in SPAN_KINDS:
        return False
    if not all(isinstance(sp.get(k), int) and not isinstance(sp.get(k), bool) for k in ('first', 'last')):
        return False
    if not life[0] <= sp['first'] <= sp['last'] <= life[1]:
        return False
    if sp['kind'] == 'entrance' and sp['first'] != life[0]:
        return False
    if sp['kind'] == 'exit' and sp['last'] != life[1]:
        return False
    if sp['kind'] == 'overlap' and sp.get('world_overlap') is not True:
        return False
    return True


def _spans(rec, n, life, bad):
    """Declared spans: rec['size_spans'] (entrance/exit/overlap); the round-1/2
    field overlap_episodes [{first,last,world_overlap}] still reads as kind overlap."""
    out = []
    raw = rec.get('size_spans', [])
    eps = rec.get('overlap_episodes', [])
    if not isinstance(raw, list) or not isinstance(eps, list):
        bad.append('%s: size_spans/overlap_episodes malformed (list required)' % n)
        return out
    for ep in eps:
        raw = raw + [dict(ep, kind='overlap') if isinstance(ep, dict) else ep]
    for sp in raw:
        if _span_ok(sp, life):
            out.append(sp)
        else:
            bad.append('%s: size span %s not a declared entrance (starts at life first) / exit (ends at '
                       'life last) / world overlap inside life' % (n, _lab(sp)))
    srt = sorted(out, key=lambda s_: s_['first'])
    for p_, q_ in zip(srt, srt[1:]):
        if q_['first'] <= p_['last']:
            bad.append('%s: size spans %s f%d-f%d and %s f%d-f%d overlap in time'
                       % (n, p_['kind'], p_['first'], p_['last'], q_['kind'], q_['first'], q_['last']))
    ks = [s['kind'] for s in out]
    for k in ('entrance', 'exit'):
        if ks.count(k) > 1:
            bad.append('%s: %d %s spans (one per life)' % (n, ks.count(k), k))
    return out


def _lab(v):
    if isinstance(v, int) and not isinstance(v, bool) and abs(v) > 10 ** 6:
        return 'int(%d bits)' % v.bit_length()
    r = repr(v)
    return r if len(r) <= 60 else r[:57] + '...'


def _dims(d):
    if not isinstance(d, (list, tuple)) or len(d) != 3:
        return None
    out = []
    for c in d:
        if isinstance(c, bool) or not isinstance(c, (int, float)) or (isinstance(c, int) and abs(c) > 10 ** 6):
            return None   # huge ints refused before float()
        c = float(c)
        if not math.isfinite(c) or c <= 0:
            return None
        out.append(c)
    return tuple(out)


def _keys(rec, field, n, bad):
    """Dump key evidence {frame: [x, y, z]} (key values of one scale channel). Returns
    sorted [(frame, vec)] or None (named) when missing/malformed."""
    kv = rec.get(field)
    if not isinstance(kv, dict) or not kv:
        bad.append('%s: %s missing or empty (dump scale-key evidence binds the declared spans)' % (n, field))
        return None
    out = []
    for f, v in kv.items():
        if isinstance(f, bool) or not isinstance(f, int) or abs(f) > 10 ** 6:
            bad.append('%s: %s frame %s not an int frame' % (n, field, _lab(f))); return None
        if not isinstance(v, (list, tuple)) or len(v) != 3 or any(
                isinstance(c, bool) or not isinstance(c, (int, float)) or (isinstance(c, int) and abs(c) > 10 ** 6)
                or not math.isfinite(float(c)) for c in v):
            bad.append('%s: %s f%d value %s malformed' % (n, field, f, _lab(v))); return None
        out.append((f, tuple(float(c) for c in v)))
    return sorted(out)


def _chg_lo(sp):
    """First frame a key may change on inside a span: an exit's first frame is already below
    settled (change ON first); entrance/overlap hold their first-frame value (dot / k=1)."""
    return sp['first'] if sp['kind'] == 'exit' else sp['first'] + 1


def _bind_keys(rec, spans, life, n, bad, good=None):
    """Spans bound to the dump's scale-key frame range. A key that CHANGES value (vs the key
    before it) must sit inside a declared span (an entrance may land its settled key on
    last+1, kit draw_on / v6 shape; an exit changes from its first frame). Tight: an overlap span's changing keys run exactly
    first+1 .. last (kit dense episode: k=1 on first and last); an entrance starts on a key
    (the dot) and its last changing key is last or last+1."""
    fc = rec.get('fcurves') if isinstance(rec.get('fcurves'), list) else []
    paths = {p.strip() for p in fc if isinstance(p, str)}
    for path, field in KEY_FIELDS:
        if path not in paths and not (path == 'scale' and spans):
            if rec.get(field) is not None:
                bad.append('%s: %s given but %s not animated' % (n, field, path))
            continue
        ks = _keys(rec, field, n, bad)
        if ks is None:
            continue
        frames = {f for f, _ in ks}
        if path == 'scale' and good:
            # content-bound: world dims = mesh dims x scale (parent fixed), so dims/key is ONE
            # constant per axis on every key frame in life -- key values are the same object's.
            base = None
            for f, v in ks:
                if f not in good:
                    continue
                if any(abs(c) < 1e-12 for c in v):
                    bad.append('%s: %s f%d zero scale key' % (n, field, f)); break
                r = [g / c for g, c in zip(good[f], v)]
                if base is None:
                    base = (f, r)
                elif any(abs(a / b - 1.0) > OVL_REL for a, b in zip(r, base[1])):
                    bad.append('%s: %s f%d value disagrees with the evaluated dims (dims/key differs from f%d)'
                               % (n, field, f, base[0])); break
        chg = [f1 for (f0, a), (f1, b) in zip(ks, ks[1:]) if max(abs(x - y) for x, y in zip(a, b)) > TOL_MONO]
        for f in chg:
            if not any(_chg_lo(sp) <= f <= sp['last'] + (1 if sp['kind'] == 'entrance' else 0) for sp in spans):
                bad.append('%s: %s key change f%d outside every declared span (undeclared size animation)'
                           % (n, field, f))
        for sp in spans:
            k = sp['kind']
            hi = sp['last'] + (1 if k == 'entrance' else 0)
            inside = [f for f in chg if sp['first'] < f <= hi]
            if k == 'overlap' and (not inside or inside[0] != sp['first'] + 1 or inside[-1] != sp['last']):
                bad.append('%s: overlap span f%d-f%d not bound to its %s key range (changes %s)'
                           % (n, sp['first'], sp['last'], field,
                              '%d-%d' % (inside[0], inside[-1]) if inside else 'none'))
            if k == 'entrance' and (sp['first'] not in frames or not inside or inside[-1] < sp['last']):
                bad.append('%s: entrance f%d-f%d not bound to its %s keys (dot key on first, last change on '
                           'last or last+1)' % (n, sp['first'], sp['last'], field))


def _tie_overlap(rec, spans, full, n, bad):
    """U3-KIT-STAGING-5: the declared factor has ONE meaning across arrow_seat and this check.
    static  -> the settled head IS standard x factor (built once, kit separate_tray_heads);
               an overlap span would apply the factor a second time -> refused.
    episode -> the settled head IS the standard head (kit head_dims from shaft_d), so the
               kit-grammar episode (_check_overlap) shrinks to standard x factor, never below;
               an episode declaration with no overlap span is refused.
    The settled size is tied to the standard head from the record's shaft_d (and length):
    sorted world dims == sorted (base, base, length) of arrow_seat.expected_head within
    TOL_RATIO. Returns False when the overlap spans must not be judged further."""
    ov = rec.get('overlap')
    ovs = [sp for sp in spans if sp['kind'] == 'overlap']
    if ov is None:
        return True          # _check_overlap names an overlap span with no declaration
    try:
        tm = overlap_timing(ov, n)
        hl, hb = expected_head(rec.get('shaft_d'), rec.get('length'), ov, n)
    except ValueError as e:
        bad.append('%s: declared overlap cannot be tied to the standard head -- %s' % (n, str(e)[:200]))
        return False
    if tm == 'static' and ovs:
        bad.append('%s: overlap.timing static (head built once at standard x factor) but %d overlap span(s) '
                   'declared -- the factor would apply twice; declare timing episode with a standard head '
                   'or drop the span' % (n, len(ovs)))
        return False
    if tm == 'episode' and not ovs:
        bad.append('%s: overlap.timing episode but no overlap span declared (declare the episode, or timing '
                   'static for a head built once at standard x factor)' % n)
    want = sorted((hb, hb, hl))
    got = sorted(full)
    if any(abs(g / w - 1.0) > TOL_RATIO for g, w in zip(got, want)):
        bad.append('%s: settled head %s vs %s head %s (kit head_dims from shaft_d%s) -- size not tied to the '
                   'standard head' % (n, '/'.join('%.4g' % x for x in got),
                                      'standard x factor' if tm == 'static' else 'standard',
                                      '/'.join('%.4g' % x for x in want), ' x declared static factor' if tm == 'static' else ''))
        return False
    return True


def _check_overlap(rec, spans, good, full, life, n, bad):
    """Overlap spans judged by the kit grammar itself (kit/arrows.stable_overlap_factors,
    ramp_frames): ONE factor held = the arrow's declared overlap.factor (arrow_seat
    parse_overlap), smoothstep ease in/out over ramp_frames(c) (>= OVERLAP_RAMP_FRAMES, no
    step > OVERLAP_RAMP_MAX_STEP), back to settled. Span = whole episode incl. ramps:
    core = first+rp .. last-rp. shrink scales all three dims; thinner scales two (base)
    and keeps one (length) at settled, the same axis all episode."""
    ovs = [sp for sp in spans if sp['kind'] == 'overlap']
    if not ovs:
        return
    try:
        lf, bf = parse_overlap(rec.get('overlap'), n)
    except ValueError as e:
        bad.append('%s: overlap span needs the arrow\'s declared overlap -- %s' % (n, str(e)[:200])); return
    if rec.get('overlap') is None:
        bad.append('%s: overlap span with no declared overlap {factor, mode, source} (factor unknown)' % n); return
    c = bf
    mode = rec['overlap']['mode']
    rp = _KA.ramp_frames(c)
    need = {}
    for sp in ovs:
        a, b = sp['first'] + rp, sp['last'] - rp
        if b < a:
            bad.append('%s: overlap span f%d-f%d shorter than two kit ramps (%d f each) + a hold'
                       % (n, sp['first'], sp['last'], rp)); continue
        need.update({f: c for f in range(a, b + 1)})
    if not need:
        return
    life_f = list(range(life[0], life[1] + 1))
    kf = _KA.stable_overlap_factors({n: need}, {n: life_f}).get(n, {})
    in_ov = {f for sp in ovs for f in range(sp['first'], sp['last'] + 1)}
    for f, k in sorted(kf.items()):
        if f not in in_ov and k < 1.0 - 1e-9:
            bad.append('%s: kit grammar merges/extends the overlap past the declared spans at f%d '
                       '(declare one episode)' % (n, f)); break
    length_axis = None
    for sp in ovs:
        prev = None
        for f in range(sp['first'], sp['last'] + 1):
            if f not in good:
                continue
            k = kf.get(f, 1.0)
            r = [g / u for g, u in zip(good[f], full)]
            if mode == 'shrink':
                want = [k, k, k]
            else:
                keep = [i for i in range(3) if abs(r[i] - 1.0) <= OVL_REL]
                if k < 1.0 - OVL_REL:
                    if len(keep) != 1 or (length_axis is not None and keep[0] != length_axis):
                        bad.append('%s: f%d thinner overlap must keep exactly one (length) dim, the same axis '
                                   'all episode' % (n, f)); break
                    length_axis = keep[0]
                want = [1.0 if i == length_axis else k for i in range(3)]
            if any(abs(x - w) > OVL_REL * w for x, w in zip(r, want)):
                bad.append('%s: f%d overlap size x%s vs kit grammar x%.4f (held declared factor %.4g, '
                           'ramp %d f)' % (n, f, '/'.join('%.4f' % x for x in r), k, c, rp)); break
            if prev is not None and any(abs(x / y - 1.0) > _KA.OVERLAP_RAMP_MAX_STEP + OVL_REL
                                        for x, y in zip(good[f], prev)):
                bad.append('%s: f%d overlap step above %g per frame' % (n, f, _KA.OVERLAP_RAMP_MAX_STEP)); break
            prev = good[f]


def settled_dims(rec):
    """U3-KIT-STAGING-7: the record's settled world size (x, y, z) -- the dims every life frame
    outside the declared size spans shares (the same frames check_world_sizing judges constant) --
    or None when it cannot be derived (no life/dims, a malformed dim, no frame outside the spans,
    or two such frames differing by more than TOL_DIM). Read-only; check_world_sizing names why."""
    if not isinstance(rec, dict):
        return None
    life = rec.get('life')
    if not isinstance(life, (list, tuple)) or len(life) != 2 or \
            any(isinstance(x, bool) or not isinstance(x, int) for x in life) or life[0] > life[1]:
        return None
    dims = rec.get('dims')
    if not isinstance(dims, dict) or not dims:
        return None
    span_frames = set()
    for sp in _spans(rec, rec.get('name'), life, []):
        span_frames.update(range(sp['first'], sp['last'] + 1))
    settled = None
    for f in range(life[0], life[1] + 1):
        if f in span_frames:
            continue
        if f not in dims:
            return None
        v = _dims(dims[f])
        if v is None:
            return None
        if settled is None:
            settled = v
        elif max(abs(a - b) for a, b in zip(v, settled)) > TOL_DIM:
            return None
    return settled


def check_world_sizing(rec):
    """rec = {name, sizing, life:(first,last), fcurves:[data_path],
    dims: {frame: [x,y,z]} world dims every life frame,
    size_spans?: [{kind: entrance|exit|overlap, first, last, world_overlap?}]}.

    PASS = sizing 'world'; world dims CONSTANT over every life frame outside the
    declared spans (the settled size); a scale channel only when a span is
    declared. Inside a span the size is judged by its kind, never camera-free
    licence: entrance (kit draw_on grow-from-dot, a kept standard) starts at
    life first as a dot (each dim <= 5% of settled), never shrinks, and is at
    settled size on the first frame after it; exit ends at life last and never
    grows, never above settled; overlap (declared world overlap) follows the kit
    grammar exactly (kit/arrows.stable_overlap_factors: one held factor = the
    arrow's declared overlap.factor, eased >= 20 f, <= 6%/frame, back to settled;
    U3-KIT-STAGING-4). A declared overlap carries timing static|episode
    (U3-KIT-STAGING-5): static = settled head is standard x factor and no
    overlap span is allowed; episode = settled head is the standard head
    (tied via shaft_d to kit head_dims) and the episode shrinks to standard x
    factor -- one meaning, never applied twice. Spans are bound to the dump scale keys (scale_keys:
    {frame: [x,y,z]}). Camera sizing stays refused (dims change outside spans)."""
    if not isinstance(rec, dict):
        return ['arrow sizing: record not a dict']
    n = rec.get('name')
    if not isinstance(n, str) or not n.strip():
        return ['arrow sizing: name missing (identity required)']
    bad = []
    if rec.get('sizing') != 'world':
        bad.append('%s: sizing %s, must be "world"' % (n, _lab(rec.get('sizing'))))
    life = rec.get('life')
    if not isinstance(life, (list, tuple)) or len(life) != 2 or \
            any(isinstance(x, bool) or not isinstance(x, int) for x in life) or life[0] > life[1]:
        return bad + ['%s: life must be (first, last) int frames' % n]
    spans = _spans(rec, n, life, bad)
    fc = rec.get('fcurves')
    if not isinstance(fc, list) or any(not isinstance(p, str) for p in fc):
        bad.append('%s: fcurves missing or malformed' % n)
    elif any(SCALE_PATH.match(p.strip()) for p in fc) and not spans:
        bad.append('%s: animated scale channel with no declared entrance/exit/overlap span '
                   '(per-frame camera sizing)' % n)
    dims = rec.get('dims')
    if not isinstance(dims, dict) or not dims:
        return bad + ['%s: no dims (empty evidence)' % n]
    kind_of = {}
    for sp in spans:
        for f in range(sp['first'], sp['last'] + 1):
            kind_of.setdefault(f, sp['kind'])
    good = {}
    want = set(range(life[0], life[1] + 1))
    got = set()
    for f, d in dims.items():
        if isinstance(f, bool) or not isinstance(f, int):
            bad.append('%s: dims frame %s not int' % (n, _lab(f))); continue
        got.add(f)
        v = _dims(d)
        if v is None:
            bad.append('%s: f%d dims malformed/non-finite/non-positive' % (n, f)); continue
        good[f] = v
    miss = sorted(want - got)
    if miss:
        bad.append('%s: %d life frames without dims (first f%d)' % (n, len(miss), miss[0]))
    extra = sorted(got - want)
    if extra:
        bad.append('%s: dims outside life (first f%d)' % (n, extra[0]))
    settled = None
    for f in sorted(good):
        if f in kind_of or f not in want:
            continue
        if settled is None:
            settled = (f, good[f])
        elif max(abs(a - b) for a, b in zip(good[f], settled[1])) > TOL_DIM:
            bad.append('%s: world dims change f%d vs f%d (camera-derived size)' % (n, f, settled[0]))
    if spans and settled is None:
        return bad + ['%s: no settled frame outside the declared spans (size never judged constant)' % n]
    if settled is None:
        return bad
    full = settled[1]
    _bind_keys(rec, spans, life, n, bad, good)
    if _tie_overlap(rec, spans, full, n, bad):
        _check_overlap(rec, spans, good, full, life, n, bad)
    for sp in spans:
        fr = [f for f in range(sp['first'], sp['last'] + 1) if f in good]
        k = sp['kind']
        for f in fr:
            if any(a > b + TOL_DIM for a, b in zip(good[f], full)):
                bad.append('%s: f%d %s size above settled' % (n, f, k))
        for f0, f1 in zip(fr, fr[1:]):
            if k == 'entrance' and any(b < a - TOL_MONO for a, b in zip(good[f0], good[f1])):
                bad.append('%s: entrance shrinks f%d->f%d (grow only)' % (n, f0, f1))
            if k == 'exit' and any(b > a + TOL_MONO for a, b in zip(good[f0], good[f1])):
                bad.append('%s: exit grows f%d->f%d (shrink only)' % (n, f0, f1))
        if k == 'entrance' and fr:
            grow = [(a, b) for a, b in zip(good[fr[0]], full) if abs(a - b) > TOL_DIM] if fr else []
            if fr[0] != sp['first'] or not grow or any(a > DOT_MAX * b for a, b in grow):
                bad.append('%s: entrance f%d does not start as a dot (<= %g of settled on the growing dims)'
                           % (n, sp['first'], DOT_MAX))
            nxt = sp['last'] + 1
            if nxt <= life[1] and nxt not in kind_of and nxt in good and \
                    max(abs(a - b) for a, b in zip(good[nxt], full)) > TOL_DIM:
                bad.append('%s: entrance ends f%d below settled size' % (n, sp['last']))
    return bad
