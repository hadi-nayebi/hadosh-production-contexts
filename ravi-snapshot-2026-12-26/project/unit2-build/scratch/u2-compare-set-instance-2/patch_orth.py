"""Patch 3: orthonormal basis gate + shear/rotated-instance known-bads."""
import sys
path = sys.argv[1]
s = open(path).read()

def rep(old, new, tag):
    global s
    assert s.count(old) == 1, (tag, s.count(old))
    s = s.replace(old, new)

rep("""            det_g = float(np.linalg.det(basis_g)) \\
                if np.isfinite(basis_g).all() else float('nan')
            if not np.isfinite(det_g) or det_g <= 0:
                problems.append('basis determinant %r <= 0 '
                                '(reflection/improper basis)' % det_g)""",
"""            det_g = float(np.linalg.det(basis_g)) \\
                if np.isfinite(basis_g).all() else float('nan')
            if not np.isfinite(det_g) or det_g <= 0:
                problems.append('basis determinant %r <= 0 '
                                '(reflection/improper basis)' % det_g)
            # rigid set instance: normalised columns orthonormal, so a
            # shear preserving every column norm (gen-only, no FIX1
            # direction to differ from) still fails by name
            with np.errstate(divide='ignore', invalid='ignore'):
                unit_g = basis_g / norms_g
            orth = np.abs(unit_g.T @ unit_g - np.eye(3)).max() \\
                if np.isfinite(unit_g).all() else float('nan')
            if not np.isfinite(orth) or orth > 1e-5:
                problems.append('basis not orthonormal (shear, max %.3g)'
                                % orth)""",
    'orth gate')
rep("basis determinant > 0 (no reflection, gen-only included), basis",
    "basis determinant > 0 and orthonormal (no reflection/shear,\n      gen-only included), basis", 'doc orth')

rep("""                 dup_in_g=None, dup_in_r=None, dup_basis_g=None,
                 dup_col_g=1.0, dup_scale_r=None):""",
"""                 dup_in_g=None, dup_in_r=None, dup_basis_g=None,
                 dup_col_g=1.0, dup_scale_r=None, shear_g=False,
                 dup_rot_g=False):""", 'set_case flags')
rep("""                    if rot_g and not dup:
                        mw[:, i, :, :3] = mw[:, i, :, :3][:, [1, 0, 2]] \\
                            * np.array([1.0, -1.0, 1.0])""",
"""                    if rot_g and not dup:
                        mw[:, i, :, :3] = mw[:, i, :, :3][:, [1, 0, 2]] \\
                            * np.array([1.0, -1.0, 1.0])
                    if shear_g and not dup:
                        # y column rotated toward x, norm preserved:
                        # norms + det pass, orthonormality must fail it
                        mw[:, i, 0, 1] = 1.041 * 0.5
                        mw[:, i, 1, 1] = 1.041 * 0.8660254037844386
                    if dup_rot_g and dup:
                        mw[:, i, :, :3] = mw[:, i, :, :3][:, [1, 0, 2]] \\
                            * np.array([1.0, -1.0, 1.0])""", 'set_case shear/rot')
rep("""        ('fix1-only dark instance (shrunk sign)',
         dict(dup_in_g=False, dup_in_r=True), probe + '#2', [], True),""",
"""        ('fix1-only dark instance (shrunk sign)',
         dict(dup_in_g=False, dup_in_r=True), probe + '#2', [], True),
        ('shear gen-only member (norms preserved)',
         dict(shear_g=True, in_r=False), probe, [], False),
        ('rotated gen-only instance (direction vs member FIX1)',
         dict(dup_in_g=True, dup_in_r=False, dup_rot_g=True),
         probe + '#2', [], False),""", 'gate shear cases')

open(path, 'w').write(s)
print('patched orth/shear')
