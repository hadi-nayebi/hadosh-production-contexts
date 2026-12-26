"""Pure-numpy core for Unit 6 world-space edits B7 (points), B8 (fleet vessels), B12 (house vector growth).
No bpy here, so the mock test runs outside Blender. Camera arrays are read once and used only for:
the one reference-frame conversion per visible span, and asserts/reports. Nothing is placed per frame
from the camera after these edits.

Conventions (Unit 5/6 stage.py): objects are unparented, keyed per frame in WORLD space;
camera quaternion q, back vector B = q @ (0,0,1); depth(p) = (C - p) . B; F = focal in px.
"""
import numpy as np

# ---------- quaternion helpers (w, x, y, z), vectorised over leading axis ----------
def qmul(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    w1, x1, y1, z1 = np.moveaxis(a, -1, 0); w2, x2, y2, z2 = np.moveaxis(b, -1, 0)
    return np.stack([w1*w2 - x1*x2 - y1*y2 - z1*z2, w1*x2 + x1*w2 + y1*z2 - z1*y2,
                     w1*y2 - x1*z2 + y1*w2 + z1*x2, w1*z2 + x1*y2 - y1*x2 + z1*w2], -1)

def qconj(q):
    q = np.asarray(q, float); return q * np.array([1, -1, -1, -1])

def qrot(q, v):
    q = np.asarray(q, float); v = np.asarray(v, float)
    u = q[..., 1:]; w = q[..., :1]
    t = 2 * np.cross(u, v)
    return v + w * t + np.cross(u, t)

def back(q): return qrot(q, np.broadcast_to([0., 0., 1.], np.shape(q)[:-1] + (3,)))

def depth(C, Q, P): return np.einsum('ij,ij->i', C - P, back(Q))

def unit(v):
    v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.maximum(n, 1e-30)

def ang(a, b):
    c = np.clip(np.einsum('...i,...i', unit(a), unit(b)), -1, 1); return np.degrees(np.arccos(c))

def qang(a, b):
    """angle between rotations in degrees"""
    d = np.abs(np.einsum('...i,...i', unit(a), unit(b))); return np.degrees(2 * np.arccos(np.clip(d, -1, 1)))

def spans(mask):
    idx = np.flatnonzero(mask)
    if not len(idx): return []
    cut = np.flatnonzero(np.diff(idx) > 1)
    return list(zip(np.r_[idx[0], idx[cut + 1]].tolist(), np.r_[idx[cut], idx[-1]].tolist()))

def ref_index(alpha, i0, i1):
    """Reference frame of a visible span: full-opacity frame nearest the middle (A06 convention)."""
    seg = alpha[i0:i1 + 1]; top = np.flatnonzero(seg >= seg.max() - 1e-6) + i0
    mid = (i0 + i1) / 2; return int(top[np.argmin(np.abs(top - mid))])

def moving(C, Q, i0, i1, tol=1e-6):
    return (np.ptp(C[i0:i1 + 1], 0).max() > tol) or (qang(Q[i0:i1 + 1], Q[i0]).max() > 1e-4)

# ---------- B7: points (sphere + core) get a fixed world radius ----------
def b7_point(sl, ss, cl, cs, vis, alpha, C, Q):
    """sl/ss sphere loc/scale (n,3); cl/cs core loc/scale; vis bool (n,); alpha (n,).
    Old: radius u = r*depth/F (constant px), core = p + B(f)*u*.88 (toward the camera every frame).
    New: per span, radius = old * D_ref/depth(f)  -> world radius r*D_ref/F (authored r(t) pulses kept);
         core offset along the fixed world direction B(ref), length .88*u_new."""
    sl, ss, cl, cs = (np.array(a, float) for a in (sl, ss, cl, cs))
    nsl, nss, ncl, ncs = sl.copy(), ss.copy(), cl.copy(), cs.copy()
    D = depth(C, Q, sl); out = []
    for i0, i1 in spans(vis):
        r = ref_index(alpha, i0, i1); s = slice(i0, i1 + 1)
        assert (D[s] > 0).all(), ('point behind camera', i0, i1)
        k = D[r] / D[s]
        off = cl[s] - sl[s]; L = np.linalg.norm(off, axis=1)
        # identify the old construction: core offset toward the camera every frame (only meaningful if it exists)
        old_dir_err = float(ang(off, back(Q[s])).max()) if (L > 1e-12).all() else None
        dref = unit(off[r - i0]) if L[r - i0] > 1e-12 else back(Q[r:r + 1])[0]
        nss[s] = ss[s] * k[:, None]; ncs[s] = cs[s] * k[:, None]
        ncl[s] = sl[s] + dref[None] * (L * k)[:, None]
        # asserts: world radius = old * D_ref/depth, core direction fixed in the world, core length ratio kept
        wr = nss[s, 0] / ss[s, 0] * D[s]
        assert np.abs(wr - D[r]).max() <= 1e-6 * max(1, D[r]), 'radius not world-fixed'
        if (L > 1e-12).all():
            assert ang(ncl[s] - nsl[s], dref[None]).max() <= 0.01, 'core direction moved'
            assert np.allclose(np.linalg.norm(ncl[s] - nsl[s], axis=1) / nss[s, 0], L / ss[s, 0], rtol=1e-6)
        out.append(dict(frames=[i0, i1], ref=r, D_ref=float(D[r]), depth_range=[float(D[s].min()), float(D[s].max())],
                        px_ratio_range=[float(k.min()), float(k.max())], old_core_vs_camera_deg=old_dir_err,
                        camera_moves=bool(moving(C, Q, i0, i1))))
    return nsl, nss, ncl, ncs, out

# ---------- B8: fleet vessel models leave the lens ----------
def b8_vessel(parts, vis_union, alpha_union, C, Q, M, lens_z=1.4):
    """parts: {role: dict(loc, rot, scale, vis)} all sharing one pose (models.vessel puts every role at
    screen(x,y,1.4) with rotation A@pose@Q(Y,turn), scale*1.4/F).
    New, per visible span with ONE reference frame for the whole vessel:
      cam-relative pose at f   rel(f) = Q(f)^-1 (loc - C(f)),  qrel(f) = Q(f)^-1 rot(f)
      world pose               loc' = C_ref + Q_ref (rel * k),  rot' = Q_ref qrel,  scale' = scale * k
      k = depth(M at ref) / measured lens depth (B8f: 0.0434 in v5 coords, not 1.4)  -> the boat sits at the boat cluster's depth (mean point M) on the ray it
      was drawn on at the reference frame, and reads the same size there. After that the camera moves
      around it; the authored screen path (fixed x,y, rocking turn) becomes a fixed world spot + world rocking."""
    out = []; new = {k: {p: np.array(v[p], float).copy() for p in ('loc', 'rot', 'scale')} for k, v in parts.items()}
    for i0, i1 in spans(vis_union):
        r = ref_index(alpha_union, i0, i1); s = slice(i0, i1 + 1)
        Dm = float(depth(C[r:r + 1], Q[r:r + 1], np.asarray(M, float)[None])[0])
        assert Dm > 0, 'mean point behind reference camera'
        rep = dict(frames=[i0, i1], ref=r, D_mean_ref=Dm, camera_moves=bool(moving(C, Q, i0, i1))); lz_seen = []
        for role, v in parts.items():
            vv = np.asarray(v['vis'], bool)[s]
            if not vv.any(): continue
            idx = np.arange(i0, i1 + 1)[vv]
            loc = np.asarray(v['loc'], float)[idx]; rot = np.asarray(v['rot'], float)[idx]; sc = np.asarray(v['scale'], float)[idx]
            d0 = depth(C[idx], Q[idx], loc)
            # B8f (Dec 24, 2026): the v5 scene is in U5/U6 shared coords, so screen(x,y,1.4) sits at a measured
            # lens depth (0.0434 in v5), not 1.4. Measure it: the median depth over visible frames; a majority must
            # be pinned (2e-5 u, float32 key noise); every other frame must pass the lag-structure asserts below.
            lz = float(np.median(d0)); pinned = np.abs(d0 - lz) <= 2e-5   # float32 key noise: measured <=9e-6 on exactly-pinned dolly frames; real lag reaches 1.1e-3
            assert pinned.mean() > 0.5, (role, 'not lens-pinned at a constant depth', lz, float(pinned.mean()))
            rel = qrot(qconj(Q[idx]), loc - C[idx]); qrel = qmul(qconj(Q[idx]), rot)
            # Lag frames: unpinned frames happen only where the camera moves (old keys trail the camera). They are
            # camera-compensation error, not authored motion: hold the last pinned frame's camera-relative pose,
            # so the world pose is held there. Must be at a span edge (contiguous run touching first/last frame).
            lag = ~pinned
            if lag.any():
                n = len(idx); step = np.linalg.norm(np.diff(C[idx], axis=0), axis=1) > 1e-9
                mv = np.r_[False, step] | np.r_[step, False]          # camera moves into or out of this frame
                assert mv[lag].all(), (role, 'unpinned frames while the camera is still', np.asarray(idx)[lag & ~mv][:5].tolist())
                t0_ = n
                while t0_ > 0 and mv[t0_ - 1]: t0_ -= 1               # camera-moving run touching the span end
                h1_ = 0
                while h1_ < n and mv[h1_]: h1_ += 1                   # camera-moving run touching the span start
                li = np.flatnonzero(lag)
                inside = li[(li < t0_) & (li >= h1_)]
                assert not len(inside), (role, 'unpinned frames inside the span', np.asarray(idx)[inside][:5].tolist())
                held = []
                if (li >= t0_).any():
                    assert t0_ > 0 and pinned[t0_ - 1], (role, 'no pinned frame before the tail run')
                    rel[t0_:] = rel[t0_ - 1]; qrel[t0_:] = qrel[t0_ - 1]; held.append((t0_, n - 1, t0_ - 1))
                if (li < h1_).any():
                    assert h1_ < n and pinned[h1_], (role, 'no pinned frame after the head run')
                    rel[:h1_] = rel[h1_]; qrel[:h1_] = qrel[h1_]; held.append((0, h1_ - 1, h1_))
                rep.setdefault('lag_held', {})[role] = [dict(frames=[int(idx[x]), int(idx[y])], n=int(y - x + 1),
                    max_depth_dev=float(np.abs(d0[x:y + 1] / lz - 1).max()), held_from=int(idx[z])) for x, y, z in held]
            k = Dm / lz; rep['k'] = k; rep['lens_depth'] = lz
            nl = C[r] + qrot(np.broadcast_to(Q[r], qrel.shape), rel * k)
            nq = qmul(np.broadcast_to(Q[r], qrel.shape), qrel)
            lz_seen.append(lz); assert abs(lz / lz_seen[0] - 1) <= 1e-5, (role, 'roles of one vessel at different lens depths', lz, lz_seen[0])
            new[role]['loc'][idx] = nl; new[role]['rot'][idx] = nq; new[role]['scale'][idx] = sc * k
            # asserts: world spot fixed when the authored screen spot is fixed; scale fixed; same image at ref
            if np.ptp(rel, 0).max() < 1e-9:
                assert np.ptp(nl, 0).max() <= 1e-6, (role, 'world spot drifts')
            if np.ptp(sc, 0).max() < 1e-12:
                assert np.ptp(sc * k, 0).max() <= 1e-9, (role, 'scale changes')
            if r in idx:
                j = int(np.flatnonzero(idx == r)[0])
                # same ray from the reference camera, k times further
                assert ang(nl[j] - C[r], loc[j] - C[r]) <= 1e-6 and abs(np.linalg.norm(nl[j] - C[r]) / np.linalg.norm(loc[j] - C[r]) - k) <= 1e-9
            if rep['camera_moves']:
                relnew = qrot(qconj(Q[idx]), nl - C[idx])
                assert np.ptp(relnew, 0).max() > 1e-6, (role, 'still rides with the camera')
            rep.setdefault('roles', {})[role] = dict(frames=int(len(idx)), world_drift=float(np.ptp(nl, 0).max()),
                                                    min_depth=float(depth(C[idx], Q[idx], nl).min()))
        assert all(x['min_depth'] > 0.05 for x in rep.get('roles', {}).values()), ('vessel behind/inside the lens', rep)
        out.append(rep)
    return new, out

# ---------- B12: house vector grows in world time, no dolly term ----------
WIDE, NEAR = 43.6, 4.16
def ratio(u): return NEAR * (WIDE / NEAR) ** u / WIDE
def old_progress(u): return u * ratio(u)
def invert_progress(p, n=60):
    lo = np.zeros_like(p); hi = np.ones_like(p)
    for _ in range(n):
        mid = (lo + hi) / 2; m = old_progress(mid) < p; lo = np.where(m, mid, lo); hi = np.where(m, hi, mid)
    return (lo + hi) / 2

def b12_solve(start, end, vis):
    """start: house-vector tail per frame (shaft location), end: head point per frame. Returns window,
    reach(f), old/new scale, new start, map coefficients. Old (build.py copy_and_homes):
      progress = reach*ratio(reach), scale = ratio*lerp(WIDE/NEAR, factor, reach)   (dolly-compensated)
    New: one homothety about a fixed world point X, s(f) = factor**reach (constant growth rate in time):
      start = X + (M - X)*s, end = X + (M + delta - X)*s, X = (O1 - factor*M)/(1 - factor).
      s = 1 -> exactly the old start frame, s = factor -> exactly the old end frame."""
    start = np.asarray(start, float); end = np.asarray(end, float); vis = np.asarray(vis, bool)
    iv = np.flatnonzero(vis); assert len(iv), 'house vector never visible'
    M = start[iv[0]]; O1 = start[iv[-1]]
    away = (np.linalg.norm(start - M, axis=1) > 1e-7) & (np.linalg.norm(start - O1, axis=1) > 1e-7) & vis
    w = np.flatnonzero(away); assert len(w), 'no travel window found'
    i0, i1 = int(w[0]), int(w[-1]); assert (away[i0:i1 + 1]).all(), 'travel window not contiguous'
    assert vis[i0 - 1] and vis[i1 + 1], 'window edges must be visible rest frames'
    MO = O1 - M; s = slice(i0, i1 + 1)
    p = (start[s] - M) @ MO / (MO @ MO)
    perp = np.linalg.norm(start[s] - (M + p[:, None] * MO), axis=1).max()
    assert perp <= 1e-5 * max(1, np.linalg.norm(MO)), ('tail leaves the M->O1 line', perp)
    V = end - start; d0 = np.linalg.norm(V[i0 - 1]); factor = np.linalg.norm(V[i1 + 1]) / d0
    dir_err = float(ang(V[s], V[i0 - 1][None]).max()); assert dir_err <= 0.01, ('vector direction changes', dir_err)
    u = invert_progress(p); s_old = np.linalg.norm(V[s], axis=1) / d0
    model = ratio(u) * (WIDE / NEAR + (factor - WIDE / NEAR) * u)
    model_err = float(np.abs(s_old / model - 1).max())
    assert model_err <= 2e-3, ('scene does not match the build.py travel model', model_err)
    s_new = factor ** u; X = (O1 - factor * M) / (1 - factor)
    start_new = X + (M - X) * s_new[:, None]
    k = s_new / s_old
    return dict(i0=i0, i1=i1, M=M, O1=O1, factor=float(factor), d0=float(d0), reach=u, s_old=s_old, s_new=s_new,
                start_old=start[s], start_new=start_new, k=k, X=X, model_err=model_err, dir_err=dir_err)

def b12_map(sol, P):
    """map points of the old configuration (rows = window frames) to the new one (similarity about the tail)."""
    return sol['start_new'] + (np.asarray(P, float) - sol['start_old']) * sol['k'][:, None]
