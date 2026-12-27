import hashlib
PATH = 'unit2-build/compare_gen_fix1.py'
src = open(PATH).read()
print('before sha256', hashlib.sha256(src.encode()).hexdigest())

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:120])
    src = src.replace(old, new)

# 1 docstring
rep("""      point, or a non-finite judged diff, fails by name (never vacuous).""",
"""      point, or a non-finite judged diff, fails by name (never vacuous).
      Both cameras' intrinsics are judged, never only FIX1's: lens,
      sensor_width, shift_x, shift_y, clip_start and clip_end channels
      are required by name on BOTH sides (no FIX1 fallback for a missing
      GEN channel), finite (lens/sensor/clip positive, clip_end >
      clip_start) and equal GEN vs FIX1; GEN points project with GEN
      lens/sensor/res, FIX1 points with FIX1's; res is required on both
      sides, bool refused, and must agree; any other camera| channel
      fails by name as unjudged (camera| channels are skipped in the
      channel loop, so this section is their only judge).""")

# 2 constants + res validator
rep("""CAM_MIN_DEPTH, CAM_FRAME_MARGIN_PX = 0.1, 100.0
""",
"""CAM_MIN_DEPTH, CAM_FRAME_MARGIN_PX = 0.1, 100.0
# every camera| channel the dumper emits; the camera section judges
# exactly this set on both sides and refuses any other camera| channel
# by name, so no intrinsic is checked nowhere
CAMERA_INTRINSICS = ('camera|lens', 'camera|sensor_width',
                     'camera|shift_x', 'camera|shift_y',
                     'camera|clip_start', 'camera|clip_end')
CAMERA_POSITIVE_INTRINSICS = frozenset(
    ('camera|lens', 'camera|sensor_width',
     'camera|clip_start', 'camera|clip_end'))


def _valid_res(res):
    \"\"\"A dump res is [width, height] of finite positive numbers;
    bool is refused (bool is an int subclass, [True, 720] passed).\"\"\"
    return isinstance(res, (list, tuple)) and len(res) == 2 and all(
        isinstance(v, (int, float)) and not isinstance(v, bool)
        and np.isfinite(v) and v > 0 for v in res)
""")

# 3 res both sides, never FIX1 only (missing res must fail by name,
# not crash on hr['res'])
rep("    res = hr['res']\n",
    "    res_g, res_r = hg.get('res'), hr.get('res')\n")

# 4 camera section: slice between markers, assert unique
start = "    # camera: projected difference on FIX1 origins, rig-proof filter\n"
end = "\n    verdict = 'PASS' if not fails else 'FAIL'\n"
assert src.count(start) == 1 and src.count(end) == 1
i, j = src.index(start), src.index(end)
new_block = '''    # camera: intrinsics judged on BOTH sides, then projected
    # difference on FIX1 origins through the rig-proof filter. GEN
    # points project with GEN lens/sensor/res, FIX1 points with
    # FIX1's; a missing GEN channel never falls back to FIX1's value.
    cam = dict(tol_px=TOL_CAM_PX, worst_px=0.0, worst_frame=None,
               filter='FIX1 depth>0.1 and within frame+100px '
                      '(fit_cam_rig.proof)',
               intrinsics=list(CAMERA_INTRINSICS),
               points_judged=0, points_excluded=0)
    cam_ok = True

    def cam_fail(kind, why):
        nonlocal cam_ok
        cam_ok = False
        fails.append(dict(kind=kind, why=why))

    res_valid = {}
    for side, res_side in (('GEN', res_g), ('FIX1', res_r)):
        res_valid[side] = _valid_res(res_side)
        if not res_valid[side]:
            cam_fail('camera res', '%s res missing/malformed: %r'
                     % (side, res_side))
    if res_valid['GEN'] and res_valid['FIX1'] \\
            and [float(v) for v in res_g] != [float(v) for v in res_r]:
        cam_fail('camera res', 'GEN res %r differs from FIX1 res %r'
                 % (res_g, res_r))
    for n in sorted(set(gch) | set(rch)):
        if n.startswith('camera|') and n not in CAMERA_INTRINSICS:
            cam_fail('camera channel',
                     'unjudged camera channel %r present in %s'
                     % (n, '+'.join(s for s, m in (('GEN', gch),
                                                    ('FIX1', rch))
                                     if n in m)))
    intr = {}
    for name in CAMERA_INTRINSICS:
        intr[name] = {}
        for side, chmap, A in (('GEN', gch, G), ('FIX1', rch, R)):
            if name not in chmap:
                cam_fail('camera intrinsic',
                         '%s %s channel missing' % (side, name))
                intr[name][side] = None
                continue
            v = np.asarray(A['ch'][:F, chmap[name]], dtype=np.float64)
            intr[name][side] = v
            if not np.isfinite(v).all():
                cam_fail('camera intrinsic',
                         '%s %s non-finite' % (side, name))
            elif name in CAMERA_POSITIVE_INTRINSICS and not (v > 0).all():
                cam_fail('camera intrinsic',
                         '%s %s non-positive' % (side, name))
        vg, vf = intr[name]['GEN'], intr[name]['FIX1']
        if vg is not None and vf is not None \\
                and np.isfinite(vg).all() and np.isfinite(vf).all():
            dmax = float(np.abs(vg - vf).max()) if F else float('inf')
            if dmax > TOL_CH:
                cam_fail('camera intrinsic',
                         'GEN %s differs from FIX1 (max diff %.3g)'
                         % (name, dmax))
    for side in ('GEN', 'FIX1'):
        cs = intr['camera|clip_start'][side]
        ce = intr['camera|clip_end'][side]
        if cs is not None and ce is not None \\
                and np.isfinite(cs).all() and np.isfinite(ce).all() \\
                and not (ce > cs).all():
            cam_fail('camera intrinsic',
                     '%s camera|clip_end not greater than '
                     'camera|clip_start' % side)
    if camk_g not in gk:
        cam_fail('camera', 'GEN render camera key %r missing from dump'
                 % (camk_g,))
    if camk_r not in rk:
        cam_fail('camera', 'FIX1 render camera key %r missing from dump'
                 % (camk_r,))

    def _proj_intrinsics_ok(name):
        return all(intr[name][s] is not None
                   and np.isfinite(intr[name][s]).all()
                   and (intr[name][s] > 0).all()
                   for s in ('GEN', 'FIX1'))

    proj_ok = camk_g in gk and camk_r in rk \\
        and res_valid['GEN'] and res_valid['FIX1'] \\
        and _proj_intrinsics_ok('camera|lens') \\
        and _proj_intrinsics_ok('camera|sensor_width')
    worst, worst_f, judged, excluded, nonfinite = 0.0, None, 0, 0, 0
    if proj_ok:
        _, camM_r = eff_key(R, rk, camk_r)
        _, camM_g = eff_key(G, gk, camk_g)
        lens_g, lens_r = intr['camera|lens']['GEN'], \\
            intr['camera|lens']['FIX1']
        sens_g, sens_r = intr['camera|sensor_width']['GEN'], \\
            intr['camera|sensor_width']['FIX1']
        pts = [k for k in rk if k in gk
               and type_of(types_g, k) not in ('EMPTY', 'CAMERA', 'LIGHT')
               and type_of(types_r, k) not in ('EMPTY', 'CAMERA', 'LIGHT')]
        idx = [rk[k] for k in pts]
        for s in range(0, F, 128):
            e = min(F, s + 128)
            Rm = np.asarray(R['mw'][s:e][:, idx], dtype=np.float64) \\
                .reshape(e - s, -1, 3, 4)[:, :, :, 3]
            Pm = np.asarray(R['pres'][s:e][:, idx]) == 1

            def proj(Mc, ln, sens, res_side):
                q = np.einsum('fji,fkj->fki', Mc[:, :, :3],
                              Rm - Mc[:, None, :, 3])
                z = -q[:, :, 2]
                sc = (ln / sens * res_side[0])[:, None]
                px = np.stack(
                    [res_side[0] / 2
                     + q[:, :, 0] / np.where(z == 0, np.nan, z) * sc,
                     res_side[1] / 2
                     - q[:, :, 1] / np.where(z == 0, np.nan, z) * sc], 2)
                return px, z
            with np.errstate(divide='ignore', invalid='ignore',
                             over='ignore'):
                px_g, _z_g = proj(camM_g[s:e], lens_g[s:e], sens_g[s:e],
                                  res_g)
                px_r, z_r = proj(camM_r[s:e], lens_r[s:e], sens_r[s:e],
                                 res_r)
                d = np.abs(px_g - px_r)
            ok = Pm & camera_point_filter(px_r, z_r, res_r)
            judged += int(ok.sum())
            excluded += int((Pm & ~ok).sum())
            nonfinite += int((ok & ~np.isfinite(d).all(2)).sum())
            fin = ok[:, :, None] & np.isfinite(d)
            if fin.any():
                m = float(d[fin].max())
                if m > worst:
                    worst = m
                    worst_f = int(frames[s + np.argwhere(
                        fin & (d == m))[0][0]])
    cam.update(worst_px=worst, worst_frame=worst_f,
               points_judged=judged, points_excluded=excluded)
    if proj_ok and judged == 0:
        cam_fail('camera', 'no FIX1 origins pass rig-proof filter '
                           '(depth>0.1, frame+100px): camera unchecked')
    elif proj_ok and nonfinite:
        cam_fail('camera', 'projected diff non-finite on %d judged '
                           'in-frame points' % nonfinite)
    elif proj_ok and worst > TOL_CAM_PX:
        cam_fail('camera', 'in-frame projected diff %.4f px at f%s '
                           '> tol %.2f px' % (worst, worst_f, TOL_CAM_PX))
    elif proj_ok and cam_ok:
        note('U2-CAM-RIG', camk_g, frames[0], frames[-1],
             'in-frame projected diff worst %.4f px at f%s (tol %.2f, '
             'judged %d, excluded %d by rig-proof filter)'
             % (worst, worst_f, TOL_CAM_PX, judged, excluded))
    # not proj_ok: the named missing/malformed fails above are the
    # verdict; the camera is never silently unchecked
'''
src = src[:i] + new_block + src[j:]

# 5 _write_dump res parameter (None omits res: missing-res known-bad)
rep("def _write_dump(dd, label, keys, types, channels, mw, col, pres, ch, not_evaluated=()):",
    "def _write_dump(dd, label, keys, types, channels, mw, col, pres, ch,\n"
    "                not_evaluated=(), res=(1280.0, 720.0)):")
rep("""             camera_key_exact='Camera | Wide \u2192 Tray', res=[1280.0, 720.0],""",
    """             camera_key_exact='Camera | Wide \u2192 Tray',""")
rep("""    json.dump(h, open(os.path.join(dd, label + '.json'), 'w'))""",
    """    if res is not None:
        h['res'] = res
    json.dump(h, open(os.path.join(dd, label + '.json'), 'w'))""")

# 6 synthetic channels carry every intrinsic, both sides identical
rep("""    chans = ['camera|lens', 'camera|sensor_width']
    ch = np.tile([35.0, 36.0], (F, 1))""",
    """    chans = list(CAMERA_INTRINSICS)
    ch = np.tile([35.0, 36.0, 0.0, 0.0, 0.1, 1000.0], (F, 1))""")
rep("    chg2 = np.tile([35.0, 36.0, 1.0, 1.0, 1.0], (F, 1))",
    "    chg2 = np.tile([35.0, 36.0, 0.0, 0.0, 0.1, 1000.0, 1.0, 1.0, 1.0], (F, 1))")
rep("    chr2 = np.tile([35.0, 36.0, 2.0, 2.0, 2.0], (F, 1))",
    "    chr2 = np.tile([35.0, 36.0, 0.0, 0.0, 0.1, 1000.0, 2.0, 2.0, 2.0], (F, 1))")

# 7 cam_case carries per-side channels/values/res
rep("""    def cam_case(p1, p2, cam_g_mw):
        for label, cam_mw in (('fix1', np.eye(3, 4)), ('gen', cam_g_mw)):
            mw = np.tile(np.eye(3, 4), (F, len(cam_keys), 1, 1)) \\
                .astype(np.float64)
            mw[:, 0] = cam_mw
            mw[:, 1, :, 3] = p1
            mw[:, 2, :, 3] = p2
            _write_dump(dd, label, cam_keys, cam_types, chans,
                        mw.reshape(F, len(cam_keys), 12),
                        np.ones((F, len(cam_keys), 4)),
                        np.ones((F, len(cam_keys)), np.uint8), ch)
        return compare(dd, sets=sets, require_fixes=False)""",
    """    def cam_case(p1, p2, cam_g_mw, chans_g=None, chans_r=None,
                 ch_g=None, ch_r=None, res_g=(1280.0, 720.0),
                 res_r=(1280.0, 720.0)):
        sides = (('fix1', np.eye(3, 4), chans_r, ch_r, res_r),
                 ('gen', cam_g_mw, chans_g, ch_g, res_g))
        for label, cam_mw, chans_side, ch_side, res_side in sides:
            mw = np.tile(np.eye(3, 4), (F, len(cam_keys), 1, 1)) \\
                .astype(np.float64)
            mw[:, 0] = cam_mw
            mw[:, 1, :, 3] = p1
            mw[:, 2, :, 3] = p2
            _write_dump(dd, label, cam_keys, cam_types,
                        chans if chans_side is None else chans_side,
                        mw.reshape(F, len(cam_keys), 12),
                        np.ones((F, len(cam_keys), 4)),
                        np.ones((F, len(cam_keys)), np.uint8),
                        ch if ch_side is None else ch_side,
                        res=res_side)
        return compare(dd, sets=sets, require_fixes=False)""")

# 8 intrinsics enumeration after the camera integration test
rep("""    t('camera integration enumeration (misses %r)'
      % ([n for n, c in cam_cases if not c],),
      all(c for _n, c in cam_cases))""",
    """    t('camera integration enumeration (misses %r)'
      % ([n for n, c in cam_cases if not c],),
      all(c for _n, c in cam_cases))
    # camera intrinsics enumeration: intrinsic x side x shape. GEN
    # sensor 18 / GEN lens missing / GEN res 640x360 all PASSed worst
    # 0.0 before this redo (GEN projected with FIX1 intrinsics, GEN
    # lens fell back to FIX1's); every shape must now FAIL by name.
    intr_good = [35.0, 36.0, 0.0, 0.0, 0.1, 1000.0]
    intr_bad = {'camera|lens': 50.0, 'camera|sensor_width': 18.0,
                'camera|shift_x': 0.1, 'camera|shift_y': -0.1,
                'camera|clip_start': 0.5, 'camera|clip_end': 500.0}
    intr_problems = []

    def intr_case(side, name, shape):
        chans_g, chans_r = list(chans), list(chans)
        vals_g, vals_r = list(intr_good), list(intr_good)
        chans_side = chans_g if side == 'GEN' else chans_r
        vals_side = vals_g if side == 'GEN' else vals_r
        i = chans_side.index(name)
        if shape == 'differs':
            vals_side[i] = intr_bad[name]
        elif shape == 'non-finite':
            vals_side[i] = float('nan')
        elif shape == 'non-positive':
            vals_side[i] = 0.0
        elif shape == 'missing':
            del chans_side[i]
            del vals_side[i]
        return cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4),
                        chans_g=chans_g, chans_r=chans_r,
                        ch_g=np.tile(vals_g, (F, 1)),
                        ch_r=np.tile(vals_r, (F, 1)))

    for name in chans:
        for side in ('GEN', 'FIX1'):
            shapes = ['differs', 'missing', 'non-finite']
            if name in CAMERA_POSITIVE_INTRINSICS:
                shapes.append('non-positive')
            for shape in shapes:
                rep = intr_case(side, name, shape)
                named = any(name in f.get('why', '')
                            and (side in f.get('why', '')
                                 or shape == 'differs')
                            for f in rep['fails'])
                if rep['verdict'] != 'FAIL' or not named:
                    intr_problems.append((name, side, shape,
                                          rep['n_fails'],
                                          [f.get('why')
                                           for f in rep['fails'][:3]]))
    for side, res_bad, shape in (
            ('GEN', [640.0, 360.0], 'differs'),
            ('FIX1', [640.0, 360.0], 'differs'),
            ('GEN', [True, 720.0], 'bool'),
            ('FIX1', [1280.0, True], 'bool'),
            ('GEN', None, 'missing'),
            ('FIX1', None, 'missing'),
            ('GEN', [1280.0], 'malformed'),
            ('FIX1', '1280x720', 'malformed')):
        rep = cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4),
                       res_g=res_bad if side == 'GEN' else (1280.0, 720.0),
                       res_r=res_bad if side == 'FIX1' else (1280.0, 720.0))
        named = any((side + ' res') in f.get('why', '')
                    for f in rep['fails'])
        if rep['verdict'] != 'FAIL' or not named:
            intr_problems.append(('res', side, shape, rep['n_fails'],
                                  [f.get('why')
                                   for f in rep['fails'][:3]]))
    for side in ('GEN', 'FIX1'):
        extra = dict(chans_g=chans + ['camera|sensor_height'],
                     ch_g=np.tile(intr_good + [24.0], (F, 1))) \\
            if side == 'GEN' else \\
            dict(chans_r=chans + ['camera|sensor_height'],
                 ch_r=np.tile(intr_good + [24.0], (F, 1)))
        rep = cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4), **extra)
        named = any('camera|sensor_height' in f.get('why', '')
                    for f in rep['fails'])
        if rep['verdict'] != 'FAIL' or not named:
            intr_problems.append(('camera|sensor_height', side, 'extra',
                                  rep['n_fails'],
                                  [f.get('why')
                                   for f in rep['fails'][:3]]))
    rep = cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4))
    if rep['n_fails'] != 0:
        intr_problems.append(('identical intrinsics', 'both', 'pass',
                              rep['n_fails'],
                              [f.get('why') for f in rep['fails'][:3]]))
    t('camera intrinsics enumeration intrinsic x side x shape + res '
      '(misses %r)' % (intr_problems,), not intr_problems)""")

open(PATH, 'w').write(src)
print('after sha256', hashlib.sha256(src.encode()).hexdigest())
print('lines', src.count(chr(10)))
