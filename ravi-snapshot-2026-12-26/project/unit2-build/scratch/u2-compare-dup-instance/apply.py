"""Apply U2-COMPARE-DUP-INSTANCE edits to compare_gen_fix1.py (anchored, all-or-nothing)."""
import os, sys
P = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/compare_gen_fix1.py')
src = open(P).read()
orig = src

def rep(old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit('ANCHOR count %d != 1: %r' % (n, old[:120]))
    src = src.replace(old, new)

rep("""  U2-DELETE-CLEAR / U2-DELETE-LEFTOVER  keys only in FIX1 (Clear plate copies, the
      second view layer's '#2' keys, 77 leftovers = FIX1 base keys not in layout);
      any of them rendered in GEN is a FAIL, not a mapping.""",
"""  U2-DELETE-CLEAR / U2-DELETE-LEFTOVER  Clear plate copies and 77 leftovers
      (base keys not in layout and not declared U2-SET-LINK members); any of
      them rendered in GEN is a FAIL, not a mapping. A '#N' duplicate-instance
      key (depsgraph instance of its base, present in BOTH dumps: 80 live,
      identical to base both sides) is NOT deleted: it compares '#N'-to-'#N'
      under its base's intended mappings (label factor / flight / pacing by
      base name). Deleted '#N' = instance of a deleted base (Clear plate or
      leftover/undeclared non-layout base); required U2-DELETE-CLEAR counts
      Clear plate keys + those only, never every '#' key.""")

rep("""TOL_CAM_PX, ABSENT_SCALE = 0.05, 1e-3
""",
"""TOL_CAM_PX, ABSENT_SCALE = 0.05, 1e-3


def split_instance(key):
    \"\"\"'Ink | canoe#2' -> ('Ink | canoe', '2'). A '#' that is not a trailing
    digit suffix is part of the name, not an instance marker.\"\"\"
    base, sep, suf = key.rpartition('#')
    if sep and suf.isdigit():
        return base, suf
    return key, None
""")

rep("""    grp = fades['groups'][0]
    return dict(layout=layout, diffs=diffs,""",
"""    grp = fades['groups'][0]
    set_decl = diffs.get('U2-SET-LINK', {}).get('objects') or []
    if not isinstance(set_decl, list) or \\
            not all(isinstance(n, str) and n for n in set_decl):
        raise ValueError('U2-SET-LINK objects %r is not a list of names'
                         % (set_decl,))
    return dict(layout=layout, diffs=diffs, set_members=set(set_decl),""")

rep("""    cands = [k for k in h['keys'] if k.split('#')[0] == h['camera_key']""",
"""    cands = [k for k in h['keys'] if split_instance(k)[0] == h['camera_key']""")

rep("""    sets = sets or intended_sets()
    layout = sets['layout']
    fails, rows, mapped = [], [], {}""",
"""    sets = sets or intended_sets()
    layout = sets['layout']
    set_members = sets.get('set_members') or set()

    def base_of(key):
        # a key that is itself declared (layout / set member) is its own
        # base even if its name ends in '#N'; otherwise the instance base
        return key if key in layout or key in set_members \\
            else split_instance(key)[0]

    def inst_of(key):
        return None if key in layout or key in set_members \\
            else split_instance(key)[1]

    def deleted_key(key):
        # deleted = base neither in layout nor a declared U2-SET-LINK
        # member: Clear plate copies, leftovers, undeclared non-layout
        # keys, and '#N' instances of those. '#N' of a kept base is a
        # duplicate instance and compares '#N'-to-'#N', never deleted.
        return base_of(key) not in layout and base_of(key) not in set_members

    fails, rows, mapped = [], [], {}""")

rep("""    def classify(key, a, b, kind, detail):
        base = key.split('#')[0]""",
"""    def classify(key, a, b, kind, detail):
        base = base_of(key)""")

rep("""    for key in sorted(set(gk) | set(rk)):
        base = key.split('#')[0]
        deleted = ('#' in key) or base not in layout""",
"""    for key in sorted(set(gk) | set(rk)):
        base = base_of(key)
        deleted = deleted_key(key)""")

rep("""        if deleted:
            if eg.any() and require_fixes:
                fail('deleted object rendered in GEN', key,
                     frames[np.flatnonzero(eg)[0]], frames[np.flatnonzero(eg)[-1]],
                     'Clear/leftover/second-layer key must not render in GEN')
            elif key in rk:
                fix = 'U2-DELETE-CLEAR' if ('#' in key or
                                             base.startswith('Clear plate | ')) \\
                    else 'U2-DELETE-LEFTOVER'
                note(fix, key, frames[0], frames[-1],
                     'only in FIX1, never rendered in GEN')
            continue""",
"""        if deleted:
            if eg.any() and require_fixes:
                fail('deleted object rendered in GEN', key,
                     frames[np.flatnonzero(eg)[0]], frames[np.flatnonzero(eg)[-1]],
                     'Clear/leftover/undeclared key (or its duplicate '
                     'instance) must not render in GEN')
            elif key in rk:
                fix = 'U2-DELETE-CLEAR' if (inst_of(key) or
                                             base.startswith('Clear plate | ')) \\
                    else 'U2-DELETE-LEFTOVER'
                note(fix, key, frames[0], frames[-1],
                     'deleted-base key; GEN rendering judged by required check')
            else:
                note('NON-RENDERING', key, frames[0], frames[-1],
                     'deleted-base key only in GEN, never rendered')
            continue""")

rep("""            if key is not None:
                base = key.split('#')[0]
                if '#' in key or base not in layout:
                    if n in rch and n not in gch:
                        note('U2-DELETE-CLEAR' if base.startswith('Clear plate | ')
                             or '#' in key else 'U2-DELETE-LEFTOVER',
                             n, frames[0], frames[-1], 'channel of deleted object')
                        continue""",
"""            if key is not None:
                base = base_of(key)
                if deleted_key(key):
                    if n in rch and n not in gch:
                        note('U2-DELETE-CLEAR' if base.startswith('Clear plate | ')
                             or inst_of(key) else 'U2-DELETE-LEFTOVER',
                             n, frames[0], frames[-1], 'channel of deleted object')
                        continue""")

rep("""            if key and key.split('#')[0] in sets['labels'] and n.endswith('body_hash'):
                note('U2-LABEL-SIZES', n, a, b, 'label geometry rescaled/case changed')
            elif key and key.split('#')[0] in sets['p1_subtree'] and b <= 1512:""",
"""            if key and base_of(key) in sets['labels'] and n.endswith('body_hash'):
                note('U2-LABEL-SIZES', n, a, b, 'label geometry rescaled/case changed')
            elif key and base_of(key) in sets['p1_subtree'] and b <= 1512:""")

rep("""    clear_in_gen = [k for k in gk if k.startswith('Clear plate | ') or '#' in k]
    require('U2-DELETE-CLEAR', not clear_in_gen,
            'no Clear plate / second-layer keys in GEN (%d present)' % len(clear_in_gen))""",
"""    clear_in_gen = [k for k in gk if base_of(k).startswith('Clear plate | ')
                    or (inst_of(k) and deleted_key(k))]
    require('U2-DELETE-CLEAR', not clear_in_gen,
            'no Clear plate keys or duplicate instances of deleted bases '
            'in GEN (%d present)' % len(clear_in_gen))""")

# --- selftest: duplicate-instance enumeration ---------------------------------
rep("""    # real reference vs itself: mapping PASS, required fixes FAIL (direction)""",
'''    # duplicate-instance enumeration (U2-COMPARE-DUP-INSTANCE): '#N' keys by
    # base-in-layout x in-gen x in-fix1 x rendered, plus declared-set,
    # Clear, label, EMPTY, camera and non-digit-'#' shapes; each shape is
    # mapped or failed by name. Required-fix rows unrelated to these keys
    # (dissolve/FA-J22 on the synthetic pair) are judged per key below.
    dup_dd = os.path.join(dd, 'dup')
    os.makedirs(dup_dd)
    layout2 = dict(sets['layout'], **{'Hash # tag': {'group': 'synthetic'}})
    sets2 = dict(sets, layout=layout2, set_members={'Declared | sign'},
                 p1_objects=[], p1_subtree=set(), flights={},
                 flight_subtree={}, labels={label_name: factor},
                 fade_members=set(), fa_j22=set())
    # (key, type, in_gen, in_fix1, pres_gen, pres_fix1, gen_basis_scale)
    shapes = [
        (kept, 'MESH', True, True, 1, 1, 1.0),
        (kept + '#9', 'MESH', True, True, 1, 1, 1.0),          # dup, identical
        (kept + '#2', 'MESH', True, True, 1, 1, 1.0),          # dup, channel bad
        (kept + '#3', 'MESH', True, False, 1, 0, 1.0),         # dup gen-only drawn
        (kept + '#4', 'MESH', False, True, 0, 1, 1.0),         # dup fix1-only drawn
        (kept + '#5', 'MESH', True, False, 0, 0, 1.0),         # dup gen-only dark
        (kept + '#6', 'MESH', False, True, 0, 0, 1.0),         # dup fix1-only dark
        (kept + '#7', 'MESH', True, True, 0, 0, 1.0),          # dup both dark
        (kept + '#8', 'MESH', True, True, 1, 1, 1.0),          # dup, channel gen-only
        (label_name, 'FONT', True, True, 1, 1, factor),
        (label_name + '#2', 'FONT', True, True, 1, 1, factor),  # label dup x factor
        (label_name + '#3', 'FONT', True, True, 1, 1, factor * 1.1),
        ('Declared | sign#2', 'FONT', True, True, 1, 1, 1.0),  # declared set dup
        ('Undeclared | sign#2', 'FONT', True, True, 1, 1, 1.0),
        ('Gone | base#2', 'MESH', False, True, 0, 1, 1.0),     # deleted-base dup
        ('Gone | base#3', 'MESH', True, True, 1, 1, 1.0),
        ('Gone | base#4', 'MESH', True, False, 0, 0, 1.0),
        ('Clear plate | ' + kept + '#2', 'MESH', True, True, 1, 1, 1.0),
        ('Clear plate | gen only', 'MESH', True, False, 1, 0, 1.0),
        ('Hash # tag', 'MESH', True, True, 1, 1, 1.0),         # '#' in the name
        ('Hash # tag#2', 'MESH', True, True, 1, 1, 1.0),
        (kept + ' empty#2', 'EMPTY', True, True, 1, 1, 1.0),
        ('Camera | Wide \\u2192 Tray#2', 'CAMERA', True, False, 1, 0, 1.0),
    ]
    # kept+' empty#2' base is not in layout: make it a kept EMPTY instead
    layout2[kept + ' empty'] = {'group': 'synthetic'}
    cam = 'Camera | Wide \\u2192 Tray'

    def dup_dump(label, side):
        ks = [cam] + [s[0] for s in shapes if s[2 if side == 'gen' else 3]]
        mw = np.tile(np.eye(3, 4), (F, len(ks), 1, 1)).astype(np.float64)
        mw[:, 1:, 2, 3] = -5.0
        pres = np.ones((F, len(ks)), np.uint8)
        for s in shapes:
            if s[0] in ks:
                i = ks.index(s[0])
                pres[:, i] = s[4 if side == 'gen' else 5]
                if side == 'gen':
                    mw[:, i, :, :3] *= s[6]
        col = np.ones((F, len(ks), 4))
        return ks, mw.reshape(F, len(ks), 12), col, pres

    dtypes = {s[0]: s[1] for s in shapes}
    dtypes[cam] = 'CAMERA'
    kg, mwg2, colg2, presg2 = dup_dump('gen', 'gen')
    kr, mwr2, colr2, presr2 = dup_dump('fix1', 'fix1')
    chans_g = chans + [kept + '#2|body_hash', label_name + '#2|body_hash',
                       kept + '#8|body_hash']
    chans_r = chans + [kept + '#2|body_hash', label_name + '#2|body_hash',
                       'Gone | base#2|body_hash']
    chg2 = np.tile([35.0, 36.0, 1.0, 1.0, 1.0], (F, 1))
    chr2 = np.tile([35.0, 36.0, 2.0, 2.0, 2.0], (F, 1))
    _write_dump(dup_dd, 'gen', kg, dtypes, chans_g, mwg2, colg2, presg2, chg2)
    _write_dump(dup_dd, 'fix1', kr, dtypes, chans_r, mwr2, colr2, presr2, chr2)
    rep = compare(dup_dd, sets=sets2, require_fixes=True)

    def bad_kinds(key):
        return sorted(r['kind'] for r in rep['unmapped'] if r.get('key') == key)

    def notes_of(key):
        return sorted(fix for fix, v in rep['mapped'].items()
                      for r in v['rows'] if r['key'] == key)

    expect = [
        # key, expected bad kinds, expected mapped categories (subset)
        (kept + '#9', [], []),
        (kept + '#3', ['presence'], []),
        (kept + '#4', ['presence'], []),
        (kept + '#5', [], ['NON-RENDERING']),
        (kept + '#6', [], ['NON-RENDERING']),
        (kept + '#7', [], []),
        (kept + '#8', ['channel missing'], []),
        (label_name + '#2', [], ['U2-LABEL-SIZES']),
        (label_name + '#3', ['label matrix'], []),
        ('Declared | sign#2', [], []),
        ('Undeclared | sign#2', ['deleted object rendered in GEN'], []),
        ('Gone | base#2', [], ['U2-DELETE-CLEAR']),
        ('Gone | base#3', ['deleted object rendered in GEN'], []),
        ('Gone | base#4', [], ['NON-RENDERING']),
        ('Clear plate | ' + kept + '#2',
         ['deleted object rendered in GEN'], []),
        ('Clear plate | gen only', ['deleted object rendered in GEN'], []),
        ('Hash # tag', [], []),
        ('Hash # tag#2', [], []),
        (kept + ' empty#2', [], []),
        ('Camera | Wide \\u2192 Tray#2', [], ['NON-RENDERING']),
    ]
    problems = []
    for key, want_bad, want_notes in expect:
        got_bad, got_notes = bad_kinds(key), notes_of(key)
        print(' shape %-38s bad=%s notes=%s' % (key, got_bad, got_notes))
        if got_bad != want_bad or not set(want_notes) <= set(got_notes):
            problems.append((key, want_bad, got_bad, want_notes, got_notes))
    # channel shapes: kept#2 body_hash differs both sides -> channel fail by
    # name; label#2 body_hash -> LABEL-SIZES; deleted-base channel fix1-only
    # -> DELETE-CLEAR
    if bad_kinds(kept + '#2') != ['channel ' + kept + '#2|body_hash']:
        problems.append(('kept#2 channel', bad_kinds(kept + '#2')))
    if 'U2-DELETE-CLEAR' not in notes_of('Gone | base#2|body_hash'):
        problems.append(('gone#2 channel', notes_of('Gone | base#2|body_hash')))
    # required DELETE-CLEAR counts Clear + deleted-base instances only:
    # Undeclared#2, Gone#3, Gone#4, Clear#2, Clear gen-only = 5, never the
    # kept/label/declared/hash duplicate instances
    req_clear = [r for r in rep['required'] if r['fix'] == 'U2-DELETE-CLEAR'][0]
    if req_clear['ok'] or '(5 present)' not in req_clear['check']:
        problems.append(('required DELETE-CLEAR count', req_clear))
    t('duplicate-instance enumeration: %d shapes mapped/failed by name'
      % len(expect), not problems)
    for p in problems:
        print('  PROBLEM', p)
    # shifted duplicate instance fails unmapped (known-bad, by name)
    mw_bad = mwg2.copy()
    mw_bad.reshape(F, len(kg), 3, 4)[:, kg.index(kept + '#9'), 0, 3] += 0.01
    _write_dump(dup_dd, 'gen', kg, dtypes, chans_g, mw_bad, colg2, presg2, chg2)
    rep = compare(dup_dd, sets=sets2, require_fixes=True)
    t('known-bad shifted duplicate instance #9 FAILS unmapped',
      any(r['key'] == kept + '#9' and r['kind'] == 'matrix'
          for r in rep['unmapped']))
    # pacing / flight mappings apply to '#N' by base name
    for name, over, span in (
            ('pacing', dict(p1_subtree={kept}), (0, 100)),
            ('flight', dict(flight_subtree={kept: (10, 20, kept)}), (9, 19))):
        ks = [cam, kept, kept + '#2']
        mwr3 = np.tile(np.eye(3, 4), (F, 3, 1, 1)).astype(np.float64)
        mwr3[:, 1:, 2, 3] = -5.0
        mwg3 = mwr3.copy()
        mwg3[span[0]:span[1], 2, 0, 3] += 0.01        # the duplicate moves
        if name == 'flight':
            mwg3[span[0]:span[1], 1, 0, 3] += 0.01    # rigid with its root
        pres3 = np.ones((F, 3), np.uint8)
        col3 = np.ones((F, 3, 4))
        _write_dump(dup_dd, 'gen', ks, {cam: 'CAMERA'}, chans,
                    mwg3.reshape(F, 3, 12), col3, pres3, ch)
        _write_dump(dup_dd, 'fix1', ks, {cam: 'CAMERA'}, chans,
                    mwr3.reshape(F, 3, 12), col3, pres3, ch)
        rep = compare(dup_dd, sets=dict(sets2, labels={}, **over),
                      require_fixes=False)
        cat = 'PACING-P1' if name == 'pacing' else 'U2-FLIGHT-APEX'
        t('duplicate instance under base %s mapping maps %s' % (name, cat),
          rep['n_fails'] == 0 and cat in rep['mapped']
          and any(r['key'] == kept + '#2'
                  for r in rep['mapped'][cat]['rows']))
    # real reference vs itself: mapping PASS, required-fix direction''')

assert src != orig
open(P, 'w').write(src)
print('applied', len(src) - len(orig), 'bytes delta')
