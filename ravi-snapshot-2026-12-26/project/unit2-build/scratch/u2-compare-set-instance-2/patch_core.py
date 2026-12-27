"""Patch compare_gen_fix1.py for U2-COMPARE-SET-INSTANCE-2 (exact snippets)."""
import sys

path = sys.argv[1]
s = open(path).read()
orig = s

def rep(old, new, tag):
    global s
    assert s.count(old) == 1, (tag, s.count(old))
    s = s.replace(old, new)

# --- docstring ---
rep("""      member (and its '#N' instances): in GEN at the declared gen_scale /
      gen_origin, matrix constant all frames, basis direction and colour
      equal to FIX1, FIX1 never rendered -- a shrunk/moved/recoloured
      sign fails by name.""",
"""      member (and its '#N' instances): in GEN at the declared
      gen_basis_norms (per-axis column norms -- the sign basis is
      anisotropic, 0.7675/1.0411/0.7675, so a max-scale declaration
      cannot see a squash) / gen_origin, matrix constant all frames,
      basis determinant > 0 (no reflection, gen-only included), basis
      direction and colour equal to FIX1 (a GEN-only instance is judged
      against the member's FIX1 direction/colour), FIX1 never rendered.
      Required enumerates member keys in BOTH dumps: a FIX1-only
      rendered instance fails by name, never maps as restoration
      (restoration is GEN-present / FIX1-absent only). A shrunk,
      squashed, reflected, moved or recoloured sign fails by name.""",
    'doc set-link')
rep("""list of names, with gen_scale/gen_origin declared for exactly those
names (finite positive scale, 3 finite origin numbers); entry, 'objects'""",
"""list of names, with gen_basis_norms/gen_origin declared for exactly
those names (3 finite positive per-axis norms, 3 finite origin
numbers); entry, 'objects'""",
    'doc declaration')

# --- intended_sets declaration validation ---
rep("""    # U2-SET-LINK declaration (U2-COMPARE-SET-INSTANCE): the linked-set
    # instance members are declared as data with their GEN pose. Entry,
    # 'objects', gen_scale or gen_origin absent/malformed is""",
"""    # U2-SET-LINK declaration (U2-COMPARE-SET-INSTANCE): the linked-set
    # instance members are declared as data with their GEN pose. Entry,
    # 'objects', gen_basis_norms or gen_origin absent/malformed is""",
    'decl comment')
rep("""    set_scale = set_entry.get('gen_scale')
    set_origin = set_entry.get('gen_origin')
    def _finite_num(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool) \\
            and v == v and abs(v) != float('inf')
    if not isinstance(set_scale, dict) or set(set_scale) != set(set_decl) \\
            or not all(_finite_num(v) and v > 0 for v in set_scale.values()):
        raise ValueError('U2-SET-LINK gen_scale %r does not declare a '
                         'finite positive scale for exactly the objects'
                         % (set_scale,))""",
"""    set_basis = set_entry.get('gen_basis_norms')
    set_origin = set_entry.get('gen_origin')
    def _finite_num(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool) \\
            and v == v and abs(v) != float('inf')
    # per-axis basis norms, never max scale alone: the sign basis is
    # anisotropic (0.7675/1.0411/0.7675), so diag(0.5,1.041,1.041) kept
    # the declared max and passed required (REV-U2-COMPARE-SET-INSTANCE)
    if not isinstance(set_basis, dict) or set(set_basis) != set(set_decl) \\
            or not all(isinstance(v, list) and len(v) == 3
                       and all(_finite_num(x) and x > 0 for x in v)
                       for v in set_basis.values()):
        raise ValueError('U2-SET-LINK gen_basis_norms %r does not declare '
                         '3 finite positive per-axis basis norms for '
                         'exactly the objects' % (set_basis,))""",
    'decl basis')
rep("""    return dict(layout=layout, diffs=diffs, set_members=set(set_decl),
                set_scale=dict(set_scale),""",
"""    return dict(layout=layout, diffs=diffs, set_members=set(set_decl),
                set_basis_norms={k: list(v) for k, v in set_basis.items()},""",
    'decl return')

# --- main loop: restoration maps only GEN-present / FIX1-absent ---
rep("""        for a, b in runs(eg != er):
            classify(key, a, b, 'presence',
                     'gen=%s fix1=%s' % (bool(eg[a - f0]), bool(er[a - f0])))""",
"""        for a, b in runs(eg != er):
            if base in set_members and er[a - f0] and not eg[a - f0]:
                # restoration is GEN-present / FIX1-absent only: a
                # declared member/instance FIX1 rendered and GEN lacks
                # is a missing rendered object, never U2-SET-LINK
                fail('presence', key, a, b,
                     'FIX1 rendered, GEN absent: declared set '
                     'member/instance missing in GEN')
            else:
                classify(key, a, b, 'presence',
                         'gen=%s fix1=%s' % (bool(eg[a - f0]),
                                             bool(er[a - f0])))""",
    'presence direction')

# --- required block rewrite ---
old_req = s[s.index("    # U2-SET-LINK required:"):s.index("    # camera: projected difference")]
new_req = '''    # U2-SET-LINK required: declared linked-set members restored in GEN at
    # the declared pose (sign full-size, never shrunk/squashed/reflected/
    # moved/recoloured), FIX1 never rendered them. Judged per member and
    # its '#N' instances, enumerating member keys in BOTH dumps: a
    # FIX1-only rendered instance fails by name (required looping GEN
    # keys only mapped it away, REV-U2-COMPARE-SET-INSTANCE), and a
    # GEN-only instance's basis direction/colour are judged against the
    # member's FIX1 basis/colour.
    set_basis = sets.get('set_basis_norms') or {}
    set_origin = sets.get('set_origin') or {}

    def _basis_decl(name):
        v = set_basis.get(name)
        if isinstance(v, (list, tuple)) and len(v) == 3 and all(
                isinstance(x, (int, float)) and not isinstance(x, bool)
                and np.isfinite(x) and x > 0 for x in v):
            return [float(x) for x in v]
        return None

    for name in sorted(set_members):
        keys_g = [k for k in sorted(gk) if base_of(k) == name]
        keys_r = [k for k in sorted(rk) if base_of(k) == name]
        if name not in gk:
            require('U2-SET-LINK', False,
                    '%s declared set member missing from GEN dump' % name)
        for key in sorted(set(keys_g) | set(keys_r)):
            if key not in gk:
                # FIX1-only member key: rendered there and missing in
                # GEN is a missing rendered object; dark there (the
                # shrunk sign) is the intended restoration, named ok
                er_r = eff_key(R, rk, key)[0]
                require('U2-SET-LINK', not er_r.any(),
                        '%s FIX1-only declared set key: rendered %d '
                        'frames in FIX1, missing in GEN%s'
                        % (key, int(er_r.sum()),
                           '' if not er_r.any() else
                           '; FIX1-only rendered instance fails'))
                continue
            eg, mg = eff_key(G, gk, key)
            pres_g = np.asarray(G['pres'][:F, gk[key]]) == 1
            want_basis = _basis_decl(name)
            want_or = set_origin.get(name)
            problems = []
            if type_of(types_g, key) is None or (key in rk and
                    type_of(types_g, key) != type_of(types_r, key)):
                problems.append('type gen %r != fix1 %r'
                                % (types_g.get(key), types_r.get(key)))
            if not pres_g.all():
                problems.append('present %d/%d frames' % (pres_g.sum(), F))
            if type_of(types_g, key) != 'EMPTY' and not eg.all():
                problems.append('rendered %d/%d frames' % (eg.sum(), F))
            if key in rk and eff_key(R, rk, key)[0].any():
                problems.append('FIX1 rendered it %d frames'
                                % eff_key(R, rk, key)[0].sum())
            # full basis, per axis: every column norm against the
            # declared norms, determinant > 0 (a gen-only reflection
            # has no FIX1 direction to differ from, so det is its gate)
            basis_g = mg[0, :, :3]
            norms_g = np.linalg.norm(basis_g, axis=0)
            if want_basis is None or not np.isfinite(mg).all() \\
                    or np.abs(norms_g - np.asarray(want_basis)).max() > TOL_U:
                problems.append('basis norms %r != declared '
                                'gen_basis_norms %r'
                                % (norms_g.tolist(), set_basis.get(name)))
            det_g = float(np.linalg.det(basis_g)) \\
                if np.isfinite(basis_g).all() else float('nan')
            if not np.isfinite(det_g) or det_g <= 0:
                problems.append('basis determinant %r <= 0 '
                                '(reflection/improper basis)' % det_g)
            if want_or is None or not np.isfinite(mg).all() \\
                    or np.abs(mg[:, :, 3] - np.asarray(want_or)).max() > TOL_U:
                problems.append('origin %r != declared gen_origin %r'
                                % (mg[0, :, 3].tolist(), want_or))
            if np.abs(mg - mg[0]).max() > TOL_U:
                problems.append('matrix not constant (max dev %.3g u)'
                                % np.abs(mg - mg[0]).max())
            # direction/colour reference: this key in FIX1, else the
            # member itself in FIX1 (GEN-only instance), else none
            ref_key = key if key in rk else (name if name in rk else None)
            if ref_key is not None:
                _, mr = eff_key(R, rk, ref_key)
                with np.errstate(divide='ignore', invalid='ignore'):
                    bg = basis_g / norms_g
                    br = mr[0, :, :3] / np.linalg.norm(mr[0, :, :3], axis=0)
                if not np.isfinite(bg).all() or not np.isfinite(br).all() \\
                        or np.abs(bg - br).max() > 1e-5:
                    problems.append('basis direction differs from FIX1 '
                                    '%r (max %.3g)'
                                    % (ref_key, np.abs(bg - br).max()))
                dc = np.abs(np.asarray(G['col'][:F, gk[key]], dtype=np.float64)
                            - np.asarray(R['col'][:F, rk[ref_key]],
                                         dtype=np.float64)).max()
                if not np.isfinite(dc) or dc > TOL_COL:
                    problems.append('colour differs from FIX1 %r '
                                    '(max %.3g)' % (ref_key, dc))
            require('U2-SET-LINK', not problems,
                    '%s restored in GEN at declared basis norms %r '
                    'origin %r, constant, FIX1 absent%s'
                    % (key, want_basis, want_or,
                       ('; ' + '; '.join(problems)) if problems else ''))

'''
s = s.replace(old_req, new_req)

open(path, 'w').write(s)
print('patched core, delta bytes', len(s) - len(orig))
