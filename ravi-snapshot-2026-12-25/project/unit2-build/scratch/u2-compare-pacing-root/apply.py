"""U2-COMPARE-PACING-ROOT apply: declared shifted/unshifted partition.

Run under flock on compare_gen_fix1.py.lock; this script also locks
intended-differences.json.lock and extract_spec.py.lock, re-reads each
file under its lock, asserts every anchor, then writes. Sibling edits
(SET-INSTANCE) are preserved: only anchored spans are replaced and the
JSON is edited as data.
"""
import fcntl, json, os

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
CMP = os.path.join(ROOT, 'unit2-build/compare_gen_fix1.py')
SPEC = os.path.join(ROOT, 'unit2-build/spec/intended-differences.json')
EXT = os.path.join(ROOT, 'unit2-build/extract_spec.py')

locks = []
for p in (SPEC, EXT):  # compare lock held by the flock wrapper
    fh = open(p + '.lock', 'a+')
    fcntl.flock(fh, fcntl.LOCK_EX)
    locks.append(fh)

def sub(path, pairs):
    s = open(path).read()
    for old, new in pairs:
        if s.count(new) == 1:
            continue  # already applied (new may contain old as a prefix)
        assert s.count(old) == 1, (path, old[:80], s.count(old))
        s = s.replace(old, new)
    open(path, 'w').write(s)
    print('edited', path)

sub(CMP, [
("""  PACING-P1       number-row subtree retimed -24 f: diffs allowed up to f1512;
      required: GEN first-present frame = FIX1 first-present - 24 per object.""",
 """  PACING-P1       number-row subtree retimed -24 f: diffs allowed up to f1512;
      required per declared shifted_objects: GEN first-present = FIX1
      first-present - 24; per declared unshifted_objects (the EMPTY root
      B009 | Traced baseline, present f1-1511 in both dumps) first-present
      is unchanged and present in both. shifted + unshifted must partition
      objects exactly, both non-empty, or the declaration is refused."""),

("""    p1 = diffs['PACING-P1']""",
 """    if 'PACING-P1' not in diffs:
        raise ValueError('PACING-P1 entry missing from intended-differences')
    p1 = diffs['PACING-P1']
    # Shifted vs unshifted is DECLARED, never inferred from first-present
    # frames: B009 | Traced baseline is the EMPTY root, present f1-1511 in
    # both dumps, and demanding fg = fr - 24 of it was the false required
    # fail (U2-COMPARE-CLASSIFY). Inferring "fr == frame_start means
    # unshifted" would exempt any object that happens to start at frame 1
    # and demand a shift of any later-starting root, so the partition is
    # data and must be exact, both sides non-empty.
    def _p1_names(field):
        v = p1.get(field)
        if not isinstance(v, list) or not v or \\
                not all(isinstance(n, str) and n for n in v) or \\
                len(set(v)) != len(v):
            raise ValueError('PACING-P1 %s %r is not a non-empty list of '
                             'unique names' % (field, v))
        return v
    p1_objects = _p1_names('objects')
    p1_shifted = _p1_names('shifted_objects')
    p1_unshifted = _p1_names('unshifted_objects')
    if set(p1_shifted) & set(p1_unshifted) or \\
            set(p1_shifted) | set(p1_unshifted) != set(p1_objects):
        raise ValueError('PACING-P1 shifted_objects %r + unshifted_objects '
                         '%r do not partition objects %r exactly'
                         % (p1_shifted, p1_unshifted, p1_objects))
    p1_shift = p1.get('shift_frames')
    if not isinstance(p1_shift, int) or isinstance(p1_shift, bool) \\
            or p1_shift == 0:
        raise ValueError('PACING-P1 shift_frames %r is not a non-zero '
                         'integer' % (p1_shift,))
    for name in p1_objects:
        if name not in layout:
            raise ValueError('PACING-P1 object %r not in layout '
                             '(declared-but-missing)' % name)"""),

("""                p1_objects=p1['objects'], p1_shift=p1['shift_frames'],
                p1_subtree=subtree(layout, p1['objects']),""",
 """                p1_objects=p1_objects, p1_shift=p1_shift,
                p1_shifted=p1_shifted, p1_unshifted=p1_unshifted,
                p1_subtree=subtree(layout, p1_objects),"""),

("""    for name in sets['p1_objects']:
        if name in gk and name in rk:
            eg = eff_key(G, gk, name)[0]; er = eff_key(R, rk, name)[0]
            fg = frames[np.flatnonzero(eg)[0]] if eg.any() else None
            fr = frames[np.flatnonzero(er)[0]] if er.any() else None
            require('PACING-P1', fg is not None and fr is not None
                    and fg == fr + sets['p1_shift'],
                    '%s first present GEN f%s = FIX1 f%s %+d' % (name, fg, fr,
                                                                 sets['p1_shift']))
        else:
            require('PACING-P1', False, '%s missing from a dump' % name)""",
 """    # PACING-P1 required: the -24 first-present test applies only to the
    # declared shifted objects; declared unshifted objects (the root) must
    # be present in both dumps with first-present unchanged. A hand-built
    # sets whose partition does not cover p1_objects exactly fails by name
    # here too, never silently exempts an object from the shift test.
    p1_objects = sets.get('p1_objects') or []
    p1_shifted = sets.get('p1_shifted')
    p1_unshifted = sets.get('p1_unshifted')
    p1_shift = sets.get('p1_shift')

    def _name_list(v):
        return isinstance(v, (list, tuple, set)) and bool(v) and \\
            all(isinstance(n, str) and n for n in v) and \\
            len(set(v)) == len(v)
    if p1_objects and not (
            _name_list(p1_shifted) and _name_list(p1_unshifted)
            and not set(p1_shifted) & set(p1_unshifted)
            and set(p1_shifted) | set(p1_unshifted) == set(p1_objects)
            and isinstance(p1_shift, int)
            and not isinstance(p1_shift, bool) and p1_shift != 0):
        require('PACING-P1', False,
                'shifted_objects %r + unshifted_objects %r (shift %r) do '
                'not partition objects %r exactly'
                % (p1_shifted, p1_unshifted, p1_shift, p1_objects))
    elif p1_objects:
        for name in p1_objects:
            want = p1_shift if name in set(p1_shifted) else 0
            kind = 'shifted' if want else 'unshifted root'
            if name in gk and name in rk:
                eg = eff_key(G, gk, name)[0]; er = eff_key(R, rk, name)[0]
                fg = frames[np.flatnonzero(eg)[0]] if eg.any() else None
                fr = frames[np.flatnonzero(er)[0]] if er.any() else None
                require('PACING-P1', fg is not None and fr is not None
                        and fg == fr + want,
                        '%s (%s) first present GEN f%s = FIX1 f%s %+d'
                        % (name, kind, fg, fr, want))
            else:
                require('PACING-P1', False,
                        '%s (%s) missing from a dump' % (name, kind))"""),

# selftest: declaration shapes + required enumeration, after SET-LINK shapes
("""    t('U2-SET-LINK declaration shapes: malformed fail by name, absent '
      'accepted (misses %r %r)' % (set_malformed, set_accepted),
      not set_malformed and not set_accepted)""",
 """    t('U2-SET-LINK declaration shapes: malformed fail by name, absent '
      'accepted (misses %r %r)' % (set_malformed, set_accepted),
      not set_malformed and not set_accepted)
    # PACING-P1 declaration shapes (U2-COMPARE-PACING-ROOT): the shifted /
    # unshifted partition is declared data; every malformed shape fails by
    # name, never inferred from first-present frames
    def _p1(d):
        return d['differences'][[x['id'] for x in d['differences']]
                                .index('PACING-P1')]
    pacing_bad = []
    for tag, mutate in (
            ('entry missing', lambda d: d['differences'].pop(
                [x['id'] for x in d['differences']].index('PACING-P1'))),
            ('objects missing', lambda d: _p1(d).pop('objects')),
            ('objects empty', lambda d: _p1(d).update(objects=[])),
            ('objects duplicate', lambda d: _p1(d)['objects'].append(
                _p1(d)['objects'][0])),
            ('shifted missing', lambda d: _p1(d).pop('shifted_objects')),
            ('unshifted missing', lambda d: _p1(d).pop('unshifted_objects')),
            ('shifted empty', lambda d: _p1(d).update(shifted_objects=[])),
            ('unshifted empty', lambda d: _p1(d).update(unshifted_objects=[])),
            ('root in both', lambda d: _p1(d)['shifted_objects'].append(
                _p1(d)['unshifted_objects'][0])),
            ('object in neither', lambda d: _p1(d)['shifted_objects'].pop()),
            ('extra shifted', lambda d: _p1(d)['shifted_objects'].append(
                'No such | pacing')),
            ('shifted duplicate', lambda d: _p1(d)['shifted_objects'].append(
                _p1(d)['shifted_objects'][0])),
            ('shifted string', lambda d: _p1(d).update(
                shifted_objects='Registration | 2')),
            ('unshifted int name', lambda d: _p1(d).update(
                unshifted_objects=[123])),
            ('shift zero', lambda d: _p1(d).update(shift_frames=0)),
            ('shift bool', lambda d: _p1(d).update(shift_frames=True)),
            ('shift string', lambda d: _p1(d).update(shift_frames='-24')),
            ('shift float', lambda d: _p1(d).update(shift_frames=-24.0)),
            ('object not in layout', lambda d: (
                _p1(d)['objects'].append('No such | pacing'),
                _p1(d)['shifted_objects'].append('No such | pacing')))):
        sd = os.path.join(dd, 'spec-pacing-' + tag.replace(' ', '-'))
        os.makedirs(sd)
        for fn in ('layout.json', 'fades.json', 'look.json', 'render.json'):
            os.symlink(os.path.join(spec_src, fn), os.path.join(sd, fn))
        data = _copy.deepcopy(diffs_data)
        mutate(data)
        json.dump(data, open(os.path.join(sd, 'intended-differences.json'),
                             'w'))
        try:
            intended_sets(sd)
            pacing_bad.append((tag, 'accepted'))
        except ValueError as exc:
            if 'PACING-P1' not in str(exc):
                pacing_bad.append((tag, str(exc)))
        except Exception as exc:   # unnamed crash is a miss, not a refusal
            pacing_bad.append((tag, '%s: %s' % (type(exc).__name__, exc)))
    t('PACING-P1 declaration shapes fail by name; live partition is root + '
      '5 shifted (misses %r)' % (pacing_bad,),
      not pacing_bad
      and sets['p1_unshifted'] == ['B009 | Traced baseline']
      and sets['p1_shifted'] == ['Line | Datum', 'Line | Datum.001',
                                 'Registration | 2', 'Registration | 4',
                                 'Registration | 8']
      and sets['p1_shift'] == -24)
    # PACING-P1 required enumeration: root vs shifted x first-present
    # GEN/FIX1 (None = never present), missing keys, partition shapes
    pacing_dd = os.path.join(dd, 'pacing')
    os.makedirs(pacing_dd)
    proot, preg = 'B009 | Traced baseline', 'Registration | 2'
    pcam = 'Camera | Wide \\u2192 Tray'

    def pacing_case(fg_root, fr_root, fg_reg, fr_reg, over=None, drop=()):
        first = {'gen': {proot: fg_root, preg: fg_reg},
                 'fix1': {proot: fr_root, preg: fr_reg}}
        for side in ('gen', 'fix1'):
            ks = [k for k in (pcam, proot, preg)
                  if (side, k) not in drop]
            mw = np.tile(np.eye(3, 4), (F, len(ks), 1, 1)).astype(np.float64)
            mw[:, 1:, 2, 3] = -5.0
            pres = np.ones((F, len(ks)), np.uint8)
            for name in (proot, preg):
                if name in ks:
                    f = first[side][name]
                    pres[:, ks.index(name)] = 0
                    if f is not None:
                        pres[f - 1:, ks.index(name)] = 1
            _write_dump(pacing_dd, side, ks,
                        {pcam: 'CAMERA', proot: 'EMPTY', preg: 'EMPTY'},
                        chans, mw.reshape(F, len(ks), 12),
                        np.ones((F, len(ks), 4)), pres, ch)
        sets_p = dict(sets, labels={}, flights={}, flight_subtree={},
                      p1_objects=[proot, preg], p1_shifted=[preg],
                      p1_unshifted=[proot], p1_shift=-24,
                      p1_subtree={proot, preg}, fade_members=set(),
                      fa_j22=set(), set_members=set())
        sets_p.update(over or {})
        rep = compare(pacing_dd, sets=sets_p, require_fixes=True)
        return [r['ok'] for r in rep['required'] if r['fix'] == 'PACING-P1']

    pacing_misses = []
    for tag, args, want in (
            ('live shape root f1 both, reg 48->24', (1, 1, 24, 48), [True, True]),
            ('reg unshifted 48->48 (known-bad)', (1, 1, 48, 48), [True, False]),
            ('reg shift -23', (1, 1, 25, 48), [True, False]),
            ('reg shift -25', (1, 1, 23, 48), [True, False]),
            ('reg boundary 25->1', (1, 1, 1, 25), [True, True]),
            ('root starts later, unchanged', (100, 100, 24, 48), [True, True]),
            ('root shifted in GEN', (25, 1, 24, 48), [False, True]),
            ('root early in GEN only', (1, 25, 24, 48), [False, True]),
            ('root absent GEN', (None, 1, 24, 48), [False, True]),
            ('root absent FIX1', (1, None, 24, 48), [False, True]),
            ('reg absent GEN', (1, 1, None, 48), [True, False]),
            ('reg absent FIX1', (1, 1, 24, None), [True, False])):
        got = pacing_case(*args)
        if got != want:
            pacing_misses.append((tag, want, got))
    for tag, over, drop in (
            ('reg key missing GEN', None, (('gen', preg),)),
            ('root key missing FIX1', None, (('fix1', proot),)),
            ('partition overlap', dict(p1_shifted=[preg, proot]), ()),
            ('partition unshifted empty', dict(p1_unshifted=[]), ()),
            ('partition shifted missing', dict(p1_shifted=None), ()),
            ('partition extra object', dict(p1_shifted=[preg, 'X | y']), ()),
            ('shift zero in sets', dict(p1_shift=0), ())):
        got = pacing_case(1, 1, 24, 48, over=over, drop=drop)
        want = [True, False] if drop == (('gen', preg),) else \\
            [False, True] if drop else [False]
        if got != want:
            pacing_misses.append((tag, want, got))
    t('PACING-P1 required enumeration root vs shifted x first-present '
      '(misses %r)' % (pacing_misses,), not pacing_misses)"""),
])

# intended-differences.json as data, preserving sibling edits
data = json.load(open(SPEC))
p1 = [d for d in data['differences'] if d.get('id') == 'PACING-P1']
assert len(p1) == 1, p1
p1 = p1[0]
assert p1['objects'] == ['B009 | Traced baseline', 'Line | Datum',
                         'Line | Datum.001', 'Registration | 2',
                         'Registration | 4', 'Registration | 8'], p1
p1['shifted_objects'] = p1['objects'][1:]
p1['unshifted_objects'] = p1['objects'][:1]
p1['what'] = ('number-row build retimed -24 f, same durations '
              '(pacing/PACING.md P1: f39-67 -> f15-43); presence run starts '
              'of shifted_objects shift with the build (Datum 41->17, '
              'Datum.001 62->38, Registration 2/4/8 48/52/59->24/28/35), '
              'run ends stay at FIX1 frames (visible to f1511, hidden from '
              'f1512); unshifted_objects (B009 | Traced baseline, the EMPTY '
              'root) present f1-1511 in both dumps, never shifts')
# keep key order readable: objects, shifted, unshifted, shift_frames, what
idx = [i for i, d in enumerate(data['differences'])
       if d.get('id') == 'PACING-P1'][0]
ordered = {}
for k in ('id', 'status', 'objects', 'shifted_objects', 'unshifted_objects',
          'shift_frames', 'what'):
    if k in p1:
        ordered[k] = p1.pop(k)
ordered.update(p1)
data['differences'][idx] = ordered
with open(SPEC, 'w') as fh:
    json.dump(data, fh, indent=1)
print('edited', SPEC)

sub(EXT, [
("""P1_OBJECTS = ['B009 | Traced baseline', 'Line | Datum', 'Line | Datum.001',
              'Registration | 2', 'Registration | 4', 'Registration | 8']""",
 """P1_UNSHIFTED_OBJECTS = ['B009 | Traced baseline']   # EMPTY root, present f1-1511 both dumps, never shifts
P1_SHIFTED_OBJECTS = ['Line | Datum', 'Line | Datum.001',
                      'Registration | 2', 'Registration | 4', 'Registration | 8']
P1_OBJECTS = P1_UNSHIFTED_OBJECTS + P1_SHIFTED_OBJECTS"""),
("""        dict(id='PACING-P1', status='applied', objects=P1_OBJECTS, shift_frames=P1_SHIFT,
             what='number-row build retimed -24 f, same durations (pacing/PACING.md P1: '
                  'f39-67 -> f15-43); presence run starts shift with the build, run ends '
                  'stay at FIX1 frames (visible to f1511, hidden from f1512)'),""",
 """        dict(id='PACING-P1', status='applied', objects=P1_OBJECTS,
             shifted_objects=P1_SHIFTED_OBJECTS,
             unshifted_objects=P1_UNSHIFTED_OBJECTS, shift_frames=P1_SHIFT,
             what='number-row build retimed -24 f, same durations (pacing/PACING.md P1: '
                  'f39-67 -> f15-43); presence run starts of shifted_objects shift with '
                  'the build (Datum 41->17, Datum.001 62->38, Registration 2/4/8 '
                  '48/52/59->24/28/35), run ends stay at FIX1 frames (visible to f1511, '
                  'hidden from f1512); unshifted_objects (B009 | Traced baseline, the '
                  'EMPTY root) present f1-1511 in both dumps, never shifts'),"""),
])
print('APPLY OK')
