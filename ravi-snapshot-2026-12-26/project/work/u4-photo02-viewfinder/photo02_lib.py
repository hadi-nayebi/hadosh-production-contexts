"""U4-PHOTO02-VIEWFINDER shared census/judge. Reads spec dicts only; never writes live spec."""
import copy, json, os, sys
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import sparse_keys as S

FAMILY = ['B040', 'Tag | 02', '02 | enamel', 'Ink | 02',
          'Viewfinder corner', 'Viewfinder corner.001',
          'Viewfinder corner.002', 'Viewfinder corner.003']
CORNERS = FAMILY[4:]
WINDOW = [692, 701]
FRAMES = 1962

class Refused(Exception):
    pass

def J(path):
    if not isinstance(path, str) or not path or not os.path.exists(path):
        raise Refused('missing input: %r' % (path,))
    try:
        with open(path) as fh:
            return json.load(fh)
    except ValueError as e:
        raise Refused('malformed JSON %s: %s' % (path, e))

def load_spec(specdir):
    names = ['u4-hide-render.json', 'layout.json', 'anim.json', 'photo.json', 'sound.json']
    out = {}
    for n in names:
        d = J(os.path.join(specdir, n))
        if not isinstance(d, dict):
            raise Refused('%s: container is not an object' % n)
        out[n] = d
    return out

def descendants(layout, root):
    objs = layout.get('objects')
    if not isinstance(objs, dict):
        raise Refused('layout.json objects: missing or not an object')
    seen, frontier = [], [root]
    while frontier:
        nxt = []
        for parent in frontier:
            for name, o in objs.items():
                if isinstance(o, dict) and o.get('parent') == parent and name not in seen:
                    seen.append(name); nxt.append(name)
        frontier = nxt
    return seen

def channel(anim, owner, path, index):
    chans = anim.get('channels')
    if not isinstance(chans, list):
        raise Refused('anim.json channels: missing or not a list')
    hits = [c for c in chans if isinstance(c, dict) and c.get('owner') == owner
            and c.get('path') == path and c.get('index') == index]
    if len(hits) != 1:
        raise Refused('channel %s %s[%s]: found %d, want 1' % (owner, path, index, len(hits)))
    return hits[0]

def judge(spec, fill):
    """Return list of named problems; empty = PASS. spec = load_spec dict, fill = fill dict."""
    p = []
    if not isinstance(fill, dict) or not isinstance(fill.get('entries'), list) \
            or not isinstance(fill.get('values'), dict):
        return ['fill container: entries/values missing or wrong shape']
    decl = fill['values'].get('photo02_existing')
    if not isinstance(decl, dict):
        p.append('declaration photo02_existing missing')
        decl = {}
    if decl.get('window') != WINDOW:
        p.append('declared window %r != %r' % (decl.get('window'), WINDOW))
    if decl.get('family') != FAMILY:
        p.append('declared family %r != census family' % (decl.get('family'),))
    if not fill['entries']:
        p.append('entries empty: guard entries missing')
    # census by membership: B040 descendants + root, exactly the family
    try:
        fam = ['B040'] + descendants(spec['layout.json'], 'B040')
    except Refused as e:
        return p + [str(e)]
    if sorted(fam) != sorted(FAMILY):
        p.append('B040 descendant census %r != family %r' % (sorted(fam), sorted(FAMILY)))
    hide = spec['u4-hide-render.json'].get('objects')
    if not isinstance(hide, dict):
        return p + ['u4-hide-render.json objects: missing or not an object']
    # no extra viewfinder/counter object anywhere in hide census
    extra = [k for k in hide if (k.startswith('Viewfinder') or k in ('Tag | 02', 'Ink | 02', '02 | enamel'))
             and k not in FAMILY]
    if extra:
        p.append('extra viewfinder/counter objects %r' % extra)
    for n in FAMILY:
        runs = (hide.get(n) or {}).get('runs') if isinstance(hide.get(n), dict) else None
        if runs != [WINDOW]:
            p.append('%s runs %r != [[%d, %d]]' % (n, runs, WINDOW[0], WINDOW[1]))
    # per-frame presence over the whole unit
    for n in FAMILY:
        runs = (hide.get(n) or {}).get('runs') or []
        drawn = [f for f in range(1, FRAMES + 1)
                 if any(isinstance(r, list) and len(r) == 2 and r[0] <= f <= r[1] for r in runs)]
        if drawn != list(range(WINDOW[0], WINDOW[1] + 1)):
            p.append('%s drawn frames %s..%s count %d != window' % (
                n, drawn[0] if drawn else None, drawn[-1] if drawn else None, len(drawn)))
    # counter text/style + corner materials
    objs = spec['layout.json']['objects']
    ink = objs.get('Ink | 02') or {}
    if (ink.get('data') or {}).get('body') != '02':
        p.append('Ink | 02 body %r != 02' % ((ink.get('data') or {}).get('body'),))
    if (ink.get('data') or {}).get('font') != 'DM Mono Regular':
        p.append('Ink | 02 font %r != DM Mono Regular' % ((ink.get('data') or {}).get('font'),))
    if ink.get('parent') != 'Tag | 02' or (objs.get('Tag | 02') or {}).get('parent') != 'B040':
        p.append('counter parent chain Tag | 02 -> B040 broken')
    for n in CORNERS:
        o = objs.get(n) or {}
        if o.get('parent') != 'B040' or o.get('type') != 'CURVE':
            p.append('%s parent/type %r/%r != B040/CURVE' % (n, o.get('parent'), o.get('type')))
    if (objs.get('B040') or {}).get('parent') != 'Camera | Wide → Tray':
        p.append('B040 parent %r != camera (declared overlay grammar)' % ((objs.get('B040') or {}).get('parent'),))
    # B040 scale: tiny before window, full at flash frame through window end, tiny after
    try:
        for idx in range(3):
            keys = channel(spec['anim.json'], 'B040', 'scale', idx)['keys']
            vals = {f: S.eval_fcurve(keys, f, 'CONSTANT') for f in (691, 692, 696, 697, 701, 702)}
            if not vals[691] < 1e-3:
                p.append('B040 scale[%d] f691 %g not tiny (drawn before words)' % (idx, vals[691]))
            if not vals[692] > 1e-3:
                p.append('B040 scale[%d] f692 %g not drawn on B040 words' % (idx, vals[692]))
            for f in (696, 697, 701):
                if abs(vals[f] - 1.0) > 1e-6:
                    p.append('B040 scale[%d] f%d %g != full' % (idx, f, vals[f]))
            if not vals[702] < 1e-3:
                p.append('B040 scale[%d] f702 %g not tiny after window' % (idx, vals[702]))
    except Refused as e:
        p.append(str(e))
    # timing anchors
    if spec['photo.json'].get('capture_frame') != 697:
        p.append('photo.json capture_frame %r != 697' % (spec['photo.json'].get('capture_frame'),))
    for n, want in [('Flash', [696, 707]), ('Shutter blade', [696, 707]),
                    ('B040 | Photograph', [708, 791]), ('Photo | Full frame', [708, 791])]:
        runs = (hide.get(n) or {}).get('runs')
        if runs != [want]:
            p.append('%s runs %r != [%r]' % (n, runs, want))
    return p

def apply_fill(spec, fill):
    """Reference applier on an in-memory spec copy. Guard entries assert was, then set value.
    Refuses by name on any mismatch; returns list of changed paths (want: none)."""
    spec = copy.deepcopy(spec)
    changed = []
    if not isinstance(fill, dict) or not isinstance(fill.get('entries'), list):
        raise Refused('fill entries: missing or not a list')
    for e in fill['entries']:
        if not isinstance(e, dict):
            raise Refused('fill entry not an object: %r' % (e,))
        op, sel = e.get('op'), e.get('select')
        if op == 'replace_runs':
            name = (sel or {}).get('object')
            cur = spec['u4-hide-render.json']['objects'].get(name)
            if not isinstance(cur, dict):
                raise Refused('replace_runs %r: object missing' % (name,))
            if cur.get('runs') != e.get('was'):
                raise Refused('replace_runs %s: was %r != live %r' % (name, e.get('was'), cur.get('runs')))
            if cur['runs'] != e.get('value'):
                changed.append('u4-hide-render.json objects %s runs' % name)
            cur['runs'] = copy.deepcopy(e['value'])
        elif op == 'replace_channel':
            cur = channel(spec['anim.json'], sel['owner'], sel['path'], sel['index'])
            if [k['co'] for k in cur['keys']] != e.get('was_keys'):
                raise Refused('replace_channel %s: was_keys mismatch' % (sel,))
            if cur != e.get('value'):
                changed.append('anim.json channel %s' % (sel,))
            cur.clear(); cur.update(copy.deepcopy(e['value']))
        else:
            raise Refused('unknown op %r' % (op,))
    return spec, changed
