"""Patch selftest in compare_gen_fix1.py for U2-COMPARE-SET-INSTANCE-2."""
import sys

path = sys.argv[1]
s = open(path).read()
orig = s

def rep(old, new, tag, count=1):
    global s
    assert s.count(old) == count, (tag, s.count(old))
    s = s.replace(old, new)

# declaration shapes: gen_scale -> gen_basis_norms (all in selftest section)
decl = s[s.index("    # U2-SET-LINK declaration shapes:"):
         s.index("    # PACING-P1 declaration shapes")]
new_decl = decl
new_decl = new_decl.replace("'gen_scale': {sorted(sets['layout'])[0]: 1.0}",
                            "'gen_basis_norms': {sorted(sets['layout'])[0]: [1.0, 1.0, 1.0]}")
new_decl = new_decl.replace("""            ('gen_scale absent', {'id': 'U2-SET-LINK', 'objects': ['Sign'],
                                  'gen_origin': {'Sign': [0, 0, 0]}}),""",
"""            ('gen_basis_norms absent',
             {'id': 'U2-SET-LINK', 'objects': ['Sign'],
              'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_scale only (max-scale declaration refused)',
             {'id': 'U2-SET-LINK', 'objects': ['Sign'],
              'gen_scale': {'Sign': 1.041},
              'gen_origin': {'Sign': [0, 0, 0]}}),""")
new_decl = new_decl.replace("""            ('gen_origin absent', {'id': 'U2-SET-LINK', 'objects': ['Sign'],
                                   'gen_scale': {'Sign': 1.0}}),""",
"""            ('gen_origin absent', {'id': 'U2-SET-LINK', 'objects': ['Sign'],
                                   'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0]}}),""")
for a, b in [
    ("('gen_scale missing member',", "('gen_basis_norms missing member',"),
    ("'gen_scale': {'Sign': 1.0},", "'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0]},"),
    ("('gen_scale extra member',", "('gen_basis_norms extra member',"),
    ("'gen_scale': {'Sign': 1.0, 'Extra': 1.0},",
     "'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0], 'Extra': [1.0, 1.0, 1.0]},"),
    ("('gen_scale zero', {'id': 'U2-SET-LINK', 'objects': ['Sign'],\n                                'gen_scale': {'Sign': 0},",
     "('gen_basis_norms zero axis', {'id': 'U2-SET-LINK', 'objects': ['Sign'],\n                                'gen_basis_norms': {'Sign': [1.0, 0, 1.0]},"),
    ("('gen_scale negative', {'id': 'U2-SET-LINK', 'objects': ['Sign'],\n                                    'gen_scale': {'Sign': -1.0},",
     "('gen_basis_norms negative axis', {'id': 'U2-SET-LINK', 'objects': ['Sign'],\n                                    'gen_basis_norms': {'Sign': [1.0, -1.0, 1.0]},"),
    ("('gen_scale bool', {'id': 'U2-SET-LINK', 'objects': ['Sign'],\n                                'gen_scale': {'Sign': True},",
     "('gen_basis_norms bool axis', {'id': 'U2-SET-LINK', 'objects': ['Sign'],\n                                'gen_basis_norms': {'Sign': [True, 1.0, 1.0]},"),
    ("('gen_scale string', {'id': 'U2-SET-LINK', 'objects': ['Sign'],\n                                  'gen_scale': {'Sign': '1.041'},",
     "('gen_basis_norms string axis', {'id': 'U2-SET-LINK', 'objects': ['Sign'],\n                                  'gen_basis_norms': {'Sign': ['1.041', 1.0, 1.0]},"),
    ("'gen_scale': {'Sign': 1.0, 'Other': 1.0},",
     "'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0], 'Other': [1.0, 1.0, 1.0]},"),
]:
    assert new_decl.count(a) >= 1, a
    new_decl = new_decl.replace(a, b)
# remaining gen_scale in decl shapes (gen_origin missing/extra/short/string,
# entry duplicate, declared single)
new_decl = new_decl.replace("'gen_scale': {'Sign': 1.0},",
                            "'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0]},")
new_decl = new_decl.replace("'gen_scale': {'X': 1.0},",
                            "'gen_basis_norms': {'X': [1.0, 1.0, 1.0]},")
new_decl = new_decl.replace("gen_scale={'Declared | sign': 1.041},",
                            "gen_basis_norms={'Declared | sign': [0.7675, 1.0411, 0.7675]},")
new_decl = new_decl.replace("or set(got_sets['set_scale']) != want",
                            "or set(got_sets['set_basis_norms']) != want")
# extra malformed basis shapes, appended before entry-duplicate shape
new_decl = new_decl.replace("""            ('entry duplicate',""",
"""            ('gen_basis_norms scalar', {'id': 'U2-SET-LINK',
                                        'objects': ['Sign'],
                                        'gen_basis_norms': {'Sign': 1.041},
                                        'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms short', {'id': 'U2-SET-LINK',
                                       'objects': ['Sign'],
                                       'gen_basis_norms': {'Sign': [1.0, 1.0]},
                                       'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms long', {'id': 'U2-SET-LINK',
                                      'objects': ['Sign'],
                                      'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0, 1.0]},
                                      'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms nan axis', {'id': 'U2-SET-LINK',
                                          'objects': ['Sign'],
                                          'gen_basis_norms': {'Sign': [float('nan'), 1.0, 1.0]},
                                          'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms inf axis', {'id': 'U2-SET-LINK',
                                          'objects': ['Sign'],
                                          'gen_basis_norms': {'Sign': [float('inf'), 1.0, 1.0]},
                                          'gen_origin': {'Sign': [0, 0, 0]}}),
            ('entry duplicate',""")
assert 'gen_scale' not in new_decl.replace(
    "gen_scale only (max-scale declaration refused)", "").replace(
    "'gen_scale': {'Sign': 1.041},", ""), \
    [l for l in new_decl.splitlines() if 'gen_scale' in l]
s = s.replace(decl, new_decl)

# set_case extensions: per-axis basis, instance side/colour/basis
rep("""    def set_case(declared=True, tg='FONT', tr='FONT', in_g=True, in_r=True,
                 pres_g=1, scale_g=1.041, scale_r=1e-4, shift_g=0.0,
                 col_g=1.0, rot_g=False, move_g=False, extra_dup=False,
                 pose=True):
        def arr(side):
            ks = [cam] + ([probe] if (in_g if side == 'gen' else in_r) else []) \\
                + ([probe + '#2'] if extra_dup else [])
            mw = np.tile(np.eye(3, 4), (F, len(ks), 1, 1)).astype(np.float64)
            mw[:, 1:, 2, 3] = -5.0
            pres = np.ones((F, len(ks)), np.uint8)
            col = np.ones((F, len(ks), 4))
            for k in ks[1:]:
                i = ks.index(k)
                sc = scale_g if side == 'gen' else scale_r
                mw[:, i, :, :3] *= sc
                if side == 'gen':
                    mw[:, i, 0, 3] += shift_g
                    col[:, i, 0] = col_g
                    pres[:, i] = pres_g if isinstance(pres_g, int) else 1
                    if pres_g == 'partial':
                        pres[100:, i] = 0
                    if rot_g:
                        mw[:, i, :, :3] = mw[:, i, :, :3][:, [1, 0, 2]] \\
                            * np.array([1.0, -1.0, 1.0])
                    if move_g:
                        mw[99, i, 0, 3] += 0.01
            return ks, mw.reshape(F, len(ks), 12), col, pres""",
"""    def set_case(declared=True, tg='FONT', tr='FONT', in_g=True, in_r=True,
                 pres_g=1, scale_g=1.041, scale_r=1e-4, shift_g=0.0,
                 col_g=1.0, rot_g=False, move_g=False, extra_dup=False,
                 pose=True, basis_g=None, declared_norms=None,
                 dup_in_g=None, dup_in_r=None, dup_basis_g=None,
                 dup_col_g=1.0, dup_scale_r=None):
        # basis_g / dup_basis_g: per-axis GEN basis diag (squash/reflection
        # shapes); declared_norms defaults to the uniform 1.041 pose
        if dup_in_g is None:
            dup_in_g = extra_dup
        if dup_in_r is None:
            dup_in_r = extra_dup
        def arr(side):
            ks = [cam] + ([probe] if (in_g if side == 'gen' else in_r) else []) \\
                + ([probe + '#2'] if (dup_in_g if side == 'gen'
                                      else dup_in_r) else [])
            mw = np.tile(np.eye(3, 4), (F, len(ks), 1, 1)).astype(np.float64)
            mw[:, 1:, 2, 3] = -5.0
            pres = np.ones((F, len(ks)), np.uint8)
            col = np.ones((F, len(ks), 4))
            for k in ks[1:]:
                i = ks.index(k)
                dup = k == probe + '#2'
                if side == 'gen' and (dup_basis_g if dup else basis_g):
                    mw[:, i, :, :3] *= np.asarray(
                        dup_basis_g if dup else basis_g, dtype=np.float64)
                elif side == 'fix1' and dup and dup_scale_r is not None:
                    mw[:, i, :, :3] *= dup_scale_r
                else:
                    mw[:, i, :, :3] *= scale_g if side == 'gen' else scale_r
                if side == 'gen':
                    mw[:, i, 0, 3] += shift_g
                    col[:, i, 0] = dup_col_g if dup else col_g
                    pres[:, i] = pres_g if isinstance(pres_g, int) else 1
                    if pres_g == 'partial':
                        pres[100:, i] = 0
                    if rot_g and not dup:
                        mw[:, i, :, :3] = mw[:, i, :, :3][:, [1, 0, 2]] \\
                            * np.array([1.0, -1.0, 1.0])
                    if move_g and not dup:
                        mw[99, i, 0, 3] += 0.01
            return ks, mw.reshape(F, len(ks), 12), col, pres""",
    'set_case signature')
rep("""        over = dict(set_members={probe} if declared else set(),
                    set_scale={probe: 1.041} if declared and pose else {},
                    set_origin={probe: [0.0, 0.0, -5.0]}
                    if declared and pose else {})""",
"""        over = dict(set_members={probe} if declared else set(),
                    set_basis_norms={probe: list(declared_norms
                                                 or (1.041, 1.041, 1.041))}
                    if declared and pose else {},
                    set_origin={probe: [0.0, 0.0, -5.0]}
                    if declared and pose else {})""",
    'set_case over')

# new known-bad enumeration after the existing declared #2 instance case
rep("""    t('set-instance enumeration: non-layout x type x declared shapes '
      '(misses %r)' % (set_problems,), not set_problems)""",
"""    # gate holes (U2-COMPARE-SET-INSTANCE-2): anisotropic squash per axis
    # x member/instance/gen-only, reflection gen-only, FIX1-only rendered
    # instance, GEN-only recoloured instance -- each fails required by
    # name; live anisotropic sign basis still passes
    live_norms = (0.7675, 1.0411, 0.7675)
    gate_cases = [
        ('anisotropic declared correct (live sign basis)',
         dict(basis_g=live_norms, declared_norms=live_norms),
         probe, [], True),
        ('squash x member', dict(basis_g=(0.5, 1.041, 1.041)),
         probe, [], False),
        ('squash y member', dict(basis_g=(1.041, 0.2, 1.041)),
         probe, [], False),
        ('squash z member', dict(basis_g=(1.041, 1.041, 0.2)),
         probe, [], False),
        ('squash x gen-only member',
         dict(basis_g=(0.5, 1.041, 1.041), in_r=False), probe, [], False),
        ('squash y instance only',
         dict(extra_dup=True, dup_basis_g=(1.041, 0.2, 1.041)),
         probe + '#2', [], False),
        ('reflection gen-only member',
         dict(basis_g=(-1.041, 1.041, 1.041), in_r=False),
         probe, [], False),
        ('reflection y gen-only member',
         dict(basis_g=(1.041, -1.041, 1.041), in_r=False),
         probe, [], False),
        ('reflection gen-only instance',
         dict(dup_in_g=True, dup_in_r=False,
              dup_basis_g=(-1.041, 1.041, 1.041)),
         probe + '#2', [], False),
        ('correct gen-only instance',
         dict(dup_in_g=True, dup_in_r=False), probe + '#2', [], True),
        ('gen-only recoloured instance',
         dict(dup_in_g=True, dup_in_r=False, dup_col_g=0.5),
         probe + '#2', [], False),
        ('fix1-only rendered instance',
         dict(dup_in_g=False, dup_in_r=True, dup_scale_r=1.041),
         probe + '#2', ['presence'], False),
        ('fix1-only dark instance (shrunk sign)',
         dict(dup_in_g=False, dup_in_r=True), probe + '#2', [], True),
    ]
    for tag, kw, key, want_bad, want_req in gate_cases:
        rep = set_case(**kw)
        got_bad, got_req = kinds_for(rep, key), req_ok(rep, key)
        print(' set gate %-42s bad=%s req=%s' % (tag, got_bad, got_req))
        if got_bad != want_bad or got_req != want_req:
            set_problems.append((tag, want_bad, got_bad, want_req, got_req))
    # member correct while its instance is squashed: rows are per key
    rep = set_case(extra_dup=True, dup_basis_g=(0.5, 1.041, 1.041))
    if not req_ok(rep, probe) or req_ok(rep, probe + '#2'):
        set_problems.append(('squash instance, member correct',
                             req_ok(rep, probe), req_ok(rep, probe + '#2')))
    t('set-instance enumeration: non-layout x type x declared shapes '
      '(misses %r)' % (set_problems,), not set_problems)""",
    'gate cases')

open(path, 'w').write(s)
print('patched selftest, delta bytes', len(s) - len(orig))
