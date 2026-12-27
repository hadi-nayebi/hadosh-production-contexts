"""U4-C1-STORY-FIX: SPEED pill entrance + early right-angle removal (fill + proof on a spec copy).

REV-U4-GEN-C1 must-fix 2/3. Live unit4-build/spec/ is read-only here; the fill is
applied only to work/u4-c1-story-fix/spec-copy by the proof. Application to the live
spec happens with the C1 re-draft after C2 (owner named in the fill).
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
U4 = os.path.join(PROJ, 'unit4-build')
SPEC = os.path.join(U4, 'spec')
FILL = os.path.join(U4, 'spec-rows-C1-story-fill.json')
sys.path.insert(0, os.path.join(PROJ, 'work', 'u4-c1-rows-a'))
sys.path.insert(0, os.path.join(PROJ, 'work', 'u4-kit-grid-axes'))

FRAMES = 1962
CHUNKS = {'C1': (1, 680), 'C2': (681, 1298), 'C3': (1299, 1962)}
# Pill family by membership: B036 | Speed heading subtree (layout descendants).
PILL = ['B036 | Speed heading', 'B036 | Brass keyline', 'Tag | SPEED',
        'Ink | SPEED', 'SPEED | enamel']
# SO-6 early right-angle family: dropped from layout/anim/hide, still asset members.
RA_EARLY = ['B047 | Right angle', 'Right angle', 'Right angle.001']
RA_C3 = ['B047 | Right angle.001', 'Right angle.002', 'Right angle.003']


class Refused(Exception):
    pass


def J(p):
    with open(p) as fh:
        return json.load(fh)


def word_frame():
    """B037 'speed.' frame from the locked word list re-anchored to take onsets
    (rows_a_lib.word_frames, the ROWS-A/NE-1 source). Never typed."""
    import rows_a_lib as R
    wf = R.word_frames(beats=('B037',))
    return R.word(wf, 'B037', 'speed'), wf['B037']['take_start']


def descendants(layout, root):
    kids = {}
    for n, o in layout['objects'].items():
        kids.setdefault(o.get('parent'), []).append(n)
    out, stack = [], [root]
    while stack:
        n = stack.pop()
        out.append(n)
        stack.extend(kids.get(n, []))
    return sorted(out)


def build_fill(spec_dir=SPEC):
    hide = J(os.path.join(spec_dir, 'u4-hide-render.json'))
    anim = J(os.path.join(spec_dir, 'anim.json'))
    layout = J(os.path.join(spec_dir, 'layout.json'))
    assets = J(os.path.join(spec_dir, 'assets.json'))
    wf, take = word_frame()

    fam = descendants(layout, 'B036 | Speed heading')
    if fam != sorted(PILL):
        raise Refused('pill family %r != declared %r' % (fam, sorted(PILL)))
    entries, declared = [], {'presence': {}, 'scale': {}}
    for n in PILL:
        was = hide['objects'].get(n, {}).get('runs')
        if was is None:
            raise Refused('pill member %s has no hide runs' % n)
        value = [[wf, was[0][1]]] if len(was) == 1 else None
        if value is None:
            raise Refused('pill member %s runs %r not a single run' % (n, was))
        entries.append({'row': 'REV-U4-GEN-C1-2', 'target': 'spec/u4-hide-render.json',
                        'op': 'replace_runs', 'match': {'object': n},
                        'was': was, 'value': value,
                        'why': 'SPEED pill first drawn on B037 spoken word speed (f%d); exit kept' % wf})
        declared['presence'][n] = [was[0][0], wf - 1]
    # Entrance grow: heading scale keys, entrance pair shifted so presence start
    # (grow-start key + 1, the as-built relation 83->84) lands on the word frame.
    for idx in (0, 1, 2):
        hit = [c for c in anim['channels']
               if (c.get('owner'), c.get('path'), c.get('index')) == ('B036 | Speed heading', 'scale', idx)]
        if len(hit) != 1:
            raise Refused('heading scale[%d] channels %d' % (idx, len(hit)))
        ch = copy.deepcopy(hit[0])
        keys = ch['keys']
        if len(keys) != 4:
            raise Refused('heading scale[%d] %d keys, expected entrance pair + exit pair' % (idx, len(keys)))
        shift = (wf - 1) - keys[0]['co'][0]
        new = copy.deepcopy(ch)
        for k in new['keys'][:2]:
            for part in ('co', 'hl', 'hr'):
                k[part][0] += shift
        if new['keys'][2:] != keys[2:]:
            raise Refused('exit keys moved on scale[%d]' % idx)
        entries.append({'row': 'REV-U4-GEN-C1-2', 'target': 'spec/anim.json',
                        'op': 'replace_channel',
                        'select': {'owner': 'B036 | Speed heading', 'path': 'scale', 'index': idx},
                        'was_keys': [k['co'] for k in keys], 'value': new,
                        'why': 'entrance grow shifted %+d f: grow-start key f%g (scale ~0, not drawn), '
                               'first drawn f%d = word frame, full f%g; exit keys f%g/f%g unchanged'
                               % (shift, new['keys'][0]['co'][0], wf, new['keys'][1]['co'][0],
                                  keys[2]['co'][0], keys[3]['co'][0])})
        declared['scale']['B036 | Speed heading scale[%d]' % idx] = [int(keys[0]['co'][0]) + 1,
                                                                     int(new['keys'][1]['co'][0]) - 1]
    # Early right angle: asset members with no layout/anim/hide row -> drawn every
    # frame. Operative fix is always_hidden (keyed hide_render); members list is a
    # census of the linked collection, not an instantiation filter (kit/build_unit
    # L2_assets links the whole collection), so it stays truthful.
    members, animated = set(), set()
    for v in assets['groups'].values():
        members |= set(v.get('members', []))
        animated |= set(v.get('animated', []))
    for n in RA_EARLY:
        if n not in members:
            raise Refused('%s not an asset member; census changed' % n)
        if n in layout['objects'] or n in hide['objects'] or n in hide['always_visible'] \
                or n in hide['always_hidden']:
            raise Refused('%s already declared in layout/hide; re-derive the fix' % n)
    entries.append({'row': 'REV-U4-GEN-C1-3', 'target': 'spec/u4-hide-render.json',
                    'op': 'add_always_hidden', 'match': {'objects': RA_EARLY},
                    'was': [], 'value': RA_EARLY,
                    'why': 'SO-6: early right-angle marks removed from GEN, no mark added at B047; '
                           'the C3 mark is the separate B047 | Right angle.001 family (runs '
                           '1748-1815, unchanged). These three leaked via asset membership with '
                           'no hide row, so they drew every frame at scale 1.'})
    for n in RA_EARLY:
        declared['presence'][n] = [1, FRAMES]
    return wf, take, entries, declared


def sibling_census(spec_dir=SPEC):
    """SIZE/HISTORY/SPEED pill + tag entrances per chunk vs their spoken words."""
    import rows_a_lib as R
    hide = J(os.path.join(spec_dir, 'u4-hide-render.json'))['objects']
    wf = {}
    for b in ('B037', 'B043', 'B045'):
        wf.update({b: R.word_frames(beats=(b,))[b]})
    words = {('B037', 'speed'): R.word(wf, 'B037', 'speed'),
             ('B043', 'size'): R.word(wf, 'B043', 'size'),
             ('B043', 'history'): R.word(wf, 'B043', 'history'),
             ('B043', 'speed'): R.word(wf, 'B043', 'speed'),
             ('B045', 'size'): R.word(wf, 'B045', 'size'),
             ('B045', 'history'): R.word(wf, 'B045', 'history'),
             ('B045', 'speed'): R.word(wf, 'B045', 'speed')}
    rows = []
    for n in sorted(hide):
        if n.startswith(('Tag |', 'Indicator |')) or n.endswith('| enamel') or \
                n.startswith(('Ink | SIZE', 'Ink | SPEED', 'Ink | HISTORY',
                              'Ink | EARLIER', 'Ink | RECENT')) or \
                n in ('B045 | SIZE', 'B045 | HISTORY', 'B045 | SPEED', 'B036 | Speed heading'):
            rows.append((n, hide[n]['runs']))
    return words, rows


def apply_fill(spec, fill):
    """Pure applier over {filename: dict}; refuses by name on any was mismatch."""
    spec = copy.deepcopy(spec)
    for e in fill['entries']:
        fn = os.path.basename(e['target'])
        if fn not in spec:
            raise Refused('target %s not in spec copy' % e['target'])
        if e['op'] == 'replace_runs':
            n = e['match']['object']
            cur = spec[fn]['objects'].get(n, {}).get('runs')
            if cur != e['was']:
                raise Refused('%s runs %r != was %r' % (n, cur, e['was']))
            spec[fn]['objects'][n]['runs'] = copy.deepcopy(e['value'])
        elif e['op'] == 'replace_channel':
            s = e['select']
            hit = [c for c in spec[fn]['channels']
                   if (c.get('owner'), c.get('path'), c.get('index')) == (s['owner'], s['path'], s['index'])]
            if len(hit) != 1:
                raise Refused('channel %r hits %d' % (s, len(hit)))
            if [k['co'] for k in hit[0]['keys']] != e['was_keys']:
                raise Refused('channel %r keys != was_keys' % (s,))
            spec[fn]['channels'][spec[fn]['channels'].index(hit[0])] = copy.deepcopy(e['value'])
        elif e['op'] == 'add_always_hidden':
            cur = spec[fn]['always_hidden']
            for n in e['value']:
                if n in cur or n in spec[fn]['objects'] or n in spec[fn]['always_visible']:
                    raise Refused('%s already declared in hide layer' % n)
            spec[fn]['always_hidden'] = cur + list(e['value'])
        else:
            raise Refused('unknown op %r' % e['op'])
    return spec
