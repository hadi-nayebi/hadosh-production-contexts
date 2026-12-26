"""Patch compare_gen_fix1.py: rig-proof camera point filter (U2-COMPARE-CAMERA-FILTER).
Run ONLY under flock on compare_gen_fix1.py.lock; asserts each old snippet
occurs exactly once in the file as re-read inside the lock, writes once."""
import os

PATH = os.path.expanduser(
    '~/workspace/projects/section-zero-blender/unit2-build/compare_gen_fix1.py')
src = open(PATH).read()

def rep(old, new):
    global src
    assert src.count(old) == 1, 'snippet count %d: %r' % (src.count(old), old[:80])
    src = src.replace(old, new)

rep("""  U2-CAM-RIG      render camera: projected difference <= 0.05 px on FIX1 origins.
""",
"""  U2-CAM-RIG      render camera: projected difference <= 0.05 px on FIX1 origins
      passing the rig-proof point filter (fit_cam_rig.proof: FIX1 depth
      > 0.1 and projected within frame+100 px). Off-frame origins amplify
      a tiny rotation diff without bound (live f58: Hanging ivy origin at
      (-4175,-3327) px read 0.1744 px, in-frame worst 0.0076 px), so
      only in-frame points are evidence about the picture. No judged
      point, or a non-finite judged diff, fails by name (never vacuous).
""")

rep("""TOL_CAM_PX, ABSENT_SCALE = 0.05, 1e-3
""",
"""TOL_CAM_PX, ABSENT_SCALE = 0.05, 1e-3
CAM_MIN_DEPTH, CAM_FRAME_MARGIN_PX = 0.1, 100.0


def camera_point_filter(px_ref, z_ref, res):
    \"\"\"Rig-proof point filter (fit_cam_rig.proof): a FIX1 origin is judged
    only in front of the FIX1 camera (depth > 0.1) and projected within
    frame+100 px, strict bounds as in proof(). Non-finite projection or
    depth never judges.\"\"\"
    px_ref = np.asarray(px_ref, dtype=np.float64)
    z_ref = np.asarray(z_ref, dtype=np.float64)
    return np.isfinite(z_ref) & (z_ref > CAM_MIN_DEPTH) \\
        & np.isfinite(px_ref[..., 0]) & np.isfinite(px_ref[..., 1]) \\
        & (px_ref[..., 0] > -CAM_FRAME_MARGIN_PX) \\
        & (px_ref[..., 0] < res[0] + CAM_FRAME_MARGIN_PX) \\
        & (px_ref[..., 1] > -CAM_FRAME_MARGIN_PX) \\
        & (px_ref[..., 1] < res[1] + CAM_FRAME_MARGIN_PX)
""")

rep("""    # camera: projected difference on FIX1 origins
    cam = dict(tol_px=TOL_CAM_PX, worst_px=0.0, worst_frame=None)
    if camk_g in gk and camk_r in rk and 'camera|lens' in rch:
        _, camM_r = eff_key(R, rk, camk_r)
        _, camM_g = eff_key(G, gk, camk_g)
        lens = np.asarray(R['ch'][:F, rch['camera|lens']], dtype=np.float64)
        sens = np.asarray(R['ch'][:F, rch['camera|sensor_width']], dtype=np.float64)
        lens_g = np.asarray(G['ch'][:F, gch['camera|lens']], dtype=np.float64) \\
            if 'camera|lens' in gch else lens
        if np.abs(lens_g - lens).max() > TOL_CH:
            fails.append(dict(kind='camera lens', why='GEN lens differs from FIX1'))
        pts = [k for k in rk if k in gk
               and type_of(types_g, k) not in ('EMPTY', 'CAMERA', 'LIGHT')
               and type_of(types_r, k) not in ('EMPTY', 'CAMERA', 'LIGHT')]
        idx = [rk[k] for k in pts]
        worst, worst_f = 0.0, None
        for s in range(0, F, 128):
            e = min(F, s + 128)
            Rm = np.asarray(R['mw'][s:e][:, idx], dtype=np.float64) \\
                .reshape(e - s, -1, 3, 4)[:, :, :, 3]
            Pm = np.asarray(R['pres'][s:e][:, idx]) == 1

            def proj(Mc, ln):
                q = np.einsum('fji,fkj->fki', Mc[:, :, :3], Rm - Mc[:, None, :, 3])
                z = -q[:, :, 2]
                sc = (ln / sens[s:e] * res[0])[:, None]
                px = np.stack([res[0] / 2 + q[:, :, 0] / np.where(z == 0, np.nan, z) * sc,
                               res[1] / 2 - q[:, :, 1] / np.where(z == 0, np.nan, z) * sc], 2)
                px[z <= 1e-6] = np.nan
                return px
            d = np.abs(proj(camM_g[s:e], lens_g[s:e]) - proj(camM_r[s:e], lens[s:e]))
            d[~Pm] = np.nan
            if np.isfinite(d).any():
                m = np.nanmax(d)
                if m > worst:
                    worst = float(m)
                    worst_f = int(frames[s + np.unravel_index(
                        np.nanargmax(d), d.shape)[0]])
        cam.update(worst_px=worst, worst_frame=worst_f)
        if worst > TOL_CAM_PX:
            fails.append(dict(kind='camera', why='projected diff %.4f px at f%s '
                              '> tol %.2f px' % (worst, worst_f, TOL_CAM_PX)))
        else:
            note('U2-CAM-RIG', camk_g, frames[0], frames[-1],
                 'projected diff worst %.4f px at f%s (tol %.2f)'
                 % (worst, worst_f, TOL_CAM_PX))
    else:
        fails.append(dict(kind='camera', why='camera key/lens channel missing'))
""",
"""    # camera: projected difference on FIX1 origins, rig-proof filter
    cam = dict(tol_px=TOL_CAM_PX, worst_px=0.0, worst_frame=None,
               filter='FIX1 depth>0.1 and within frame+100px '
                      '(fit_cam_rig.proof)',
               points_judged=0, points_excluded=0)
    if camk_g in gk and camk_r in rk and 'camera|lens' in rch \\
            and 'camera|sensor_width' in rch:
        _, camM_r = eff_key(R, rk, camk_r)
        _, camM_g = eff_key(G, gk, camk_g)
        lens = np.asarray(R['ch'][:F, rch['camera|lens']], dtype=np.float64)
        sens = np.asarray(R['ch'][:F, rch['camera|sensor_width']], dtype=np.float64)
        lens_g = np.asarray(G['ch'][:F, gch['camera|lens']], dtype=np.float64) \\
            if 'camera|lens' in gch else lens
        res_ok = isinstance(res, (list, tuple)) and len(res) == 2 and all(
            isinstance(v, (int, float)) and np.isfinite(v) and v > 0
            for v in res)
        lens_ok = bool(np.isfinite(lens).all() and np.isfinite(sens).all()
                       and np.isfinite(lens_g).all() and (lens > 0).all()
                       and (sens > 0).all() and (lens_g > 0).all())
        if not res_ok:
            fails.append(dict(kind='camera',
                              why='res missing/malformed: %r' % (res,)))
        if not lens_ok:
            fails.append(dict(kind='camera lens',
                              why='lens/sensor non-finite or non-positive'))
        elif np.abs(lens_g - lens).max() > TOL_CH:
            fails.append(dict(kind='camera lens', why='GEN lens differs from FIX1'))
        pts = [k for k in rk if k in gk
               and type_of(types_g, k) not in ('EMPTY', 'CAMERA', 'LIGHT')
               and type_of(types_r, k) not in ('EMPTY', 'CAMERA', 'LIGHT')]
        idx = [rk[k] for k in pts]
        worst, worst_f, judged, excluded, nonfinite = 0.0, None, 0, 0, 0
        if res_ok and lens_ok:
            for s in range(0, F, 128):
                e = min(F, s + 128)
                Rm = np.asarray(R['mw'][s:e][:, idx], dtype=np.float64) \\
                    .reshape(e - s, -1, 3, 4)[:, :, :, 3]
                Pm = np.asarray(R['pres'][s:e][:, idx]) == 1

                def proj(Mc, ln):
                    q = np.einsum('fji,fkj->fki', Mc[:, :, :3],
                                  Rm - Mc[:, None, :, 3])
                    z = -q[:, :, 2]
                    sc = (ln / sens[s:e] * res[0])[:, None]
                    px = np.stack(
                        [res[0] / 2 + q[:, :, 0] / np.where(z == 0, np.nan, z) * sc,
                         res[1] / 2 - q[:, :, 1] / np.where(z == 0, np.nan, z) * sc], 2)
                    return px, z
                with np.errstate(divide='ignore', invalid='ignore',
                                 over='ignore'):
                    px_g, _z_g = proj(camM_g[s:e], lens_g[s:e])
                    px_r, z_r = proj(camM_r[s:e], lens[s:e])
                    d = np.abs(px_g - px_r)
                ok = Pm & camera_point_filter(px_r, z_r, res)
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
        if res_ok and lens_ok and judged == 0:
            fails.append(dict(kind='camera',
                              why='no FIX1 origins pass rig-proof filter '
                                  '(depth>0.1, frame+100px): camera unchecked'))
        elif nonfinite:
            fails.append(dict(kind='camera',
                              why='projected diff non-finite on %d judged '
                                  'in-frame points' % nonfinite))
        elif worst > TOL_CAM_PX:
            fails.append(dict(kind='camera', why='in-frame projected diff '
                              '%.4f px at f%s > tol %.2f px'
                              % (worst, worst_f, TOL_CAM_PX)))
        elif res_ok and lens_ok:
            note('U2-CAM-RIG', camk_g, frames[0], frames[-1],
                 'in-frame projected diff worst %.4f px at f%s (tol %.2f, '
                 'judged %d, excluded %d by rig-proof filter)'
                 % (worst, worst_f, TOL_CAM_PX, judged, excluded))
    else:
        fails.append(dict(kind='camera', why='camera key/lens channel missing'))
""")

rep("""    # real reference vs itself: mapping PASS, required-fix direction
""",
"""    # camera rig-proof filter enumeration: depth x frame-position shapes,
    # judged only in front (z>0.1) and within frame+100px, strict bounds
    cam_shapes = [
        ((640., 360.), 5., True), ((640., 360.), 0.1, False),
        ((640., 360.), 0.100001, True), ((640., 360.), 0., False),
        ((640., 360.), -5., False),
        ((-100., 360.), 5., False), ((-99.999, 360.), 5., True),
        ((1380., 360.), 5., False), ((1379.999, 360.), 5., True),
        ((640., -100.), 5., False), ((640., -99.999), 5., True),
        ((640., 820.), 5., False), ((640., 819.999), 5., True),
        ((-4175., -3327.), 5., False),   # live Hanging ivy origin, f58
        ((float('nan'), 360.), 5., False),
        ((640., float('inf')), 5., False),
        ((640., 360.), float('nan'), False),
        ((640., 360.), float('inf'), False),
    ]
    cam_bad = [(px, z, want) for px, z, want in cam_shapes
               if bool(camera_point_filter(np.array(px), z,
                                           [1280., 720.])) != want]
    t('camera filter enumeration depth x frame shapes (misses %r)'
      % (cam_bad,), not cam_bad)
    # camera integration: in-frame diff fails; off-frame and near-plane
    # diffs map only with an in-frame point judged; an empty judged set
    # and a non-finite GEN camera fail by name, never vacuous
    kept_cands = sorted(n for n, o in sets['layout'].items()
                        if o['group'].startswith('u2_props')
                        and n not in sets['labels']
                        and n not in sets['flights']
                        and n not in sets['flight_subtree']
                        and n not in sets['p1_subtree'])
    assert kept_cands[0] == kept
    kept2 = kept_cands[1]
    cam_keys = ['Camera | Wide \\u2192 Tray', kept, kept2]
    cam_types = {cam_keys[0]: 'CAMERA', kept: 'MESH', kept2: 'MESH'}
    fpx = 35. / 36. * 1280.

    def cam_case(p1, p2, cam_g_mw):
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
        return compare(dd, sets=sets, require_fixes=False)

    def cam_shift(dx):
        m = np.eye(3, 4); m[0, 3] = dx; return m

    def cam_rot_y(theta):
        m = np.eye(3, 4)
        c, s = np.cos(theta), np.sin(theta)
        m[:3, :3] = [[c, 0, s], [0, 1, 0], [-s, 0, c]]
        return m

    cam_cases = []
    rep = cam_case((0, 0, -5), (1, 0, -5), cam_shift(0.1 * 5 / fpx))
    cam_cases.append(('in-frame 0.1px fails',
                      rep['verdict'] == 'FAIL'
                      and any(f['kind'] == 'camera' for f in rep['fails'])
                      and abs(rep['camera']['worst_px'] - 0.1) < 0.01
                      and rep['camera']['points_judged'] == 2 * F))
    # rotation diff: 0.01 px at centre, ~0.17 px at the off-frame origin
    rep = cam_case((0, 0, -5), (-20, 0, -5), cam_rot_y(0.01 / fpx))
    cam_cases.append(('off-frame diff maps, in-frame worst reported',
                      rep['n_fails'] == 0
                      and rep['camera']['points_judged'] == F
                      and rep['camera']['points_excluded'] == F
                      and abs(rep['camera']['worst_px'] - 0.01) < 0.005))
    # translation diff: 0.01 px at depth 5, 1 px at depth 0.05 (excluded)
    rep = cam_case((0, 0, -5), (0, 0, -0.05), cam_shift(0.01 * 5 / fpx))
    cam_cases.append(('depth<=0.1 diff maps',
                      rep['n_fails'] == 0
                      and rep['camera']['points_judged'] == F
                      and rep['camera']['points_excluded'] == F
                      and abs(rep['camera']['worst_px'] - 0.01) < 0.005))
    rep = cam_case((-20, 0, -5), (20, 0, -5), cam_rot_y(0.01 / fpx))
    cam_cases.append(('empty judged set fails by name',
                      rep['verdict'] == 'FAIL'
                      and rep['camera']['points_judged'] == 0
                      and any('no FIX1 origins' in f.get('why', '')
                              for f in rep['fails'])))
    bad_cam = np.eye(3, 4); bad_cam[0, 0] = np.nan
    rep = cam_case((0, 0, -5), (1, 0, -5), bad_cam)
    cam_cases.append(('non-finite GEN camera fails by name',
                      rep['verdict'] == 'FAIL'
                      and any('non-finite' in f.get('why', '')
                              for f in rep['fails'])))
    t('camera integration enumeration (misses %r)'
      % ([n for n, c in cam_cases if not c],),
      all(c for _n, c in cam_cases))
    # real reference vs itself: mapping PASS, required-fix direction
""")

with open(PATH, 'w') as fh:
    fh.write(src)
print('patched', PATH, len(src))
