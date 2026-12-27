"""World-fixed arrow sizes for the baked Units 5/6 arrows (A05 / Unit 6 B13). Pure numpy, no bpy.

Why: kit/arrows.py upgrade_baked_arrow (and the generators before it) set head length/radius and
shaft radius EVERY FRAME from the camera (pix = depth/F, perspective_factor, view_fit_head_length,
pixel floors/ceilings, screen-overlap shrink). That breaks the world rule (Hadi 15:18/15:21). His
Dec 23 arrow standard asks for real 3D arrows whose perspective alone makes toward-camera arrows
thicker: that is world sizing.

Rule here, per arrow (head + its shafts/arcs share one decision):
  * ONE world head radius R, ONE world head length Lh, ONE world shaft radius Rs, for its whole life.
  * Chosen once, at the shot's MAIN camera distance D (median apex depth over the frames where the
    arrow is fully on): R = median on-screen head radius the delivered film shows there x D / F,
    i.e. the delivered look at the main distance (doubled heads, standard proportions) is kept.
    Rs likewise from the shaft. Lh = R x the arrow's own median length/radius ratio, measured only on
    frames where it points across the view (|facing| < 0.5), so the camera-driven view-fit
    lengthening of end-on heads is not carried over.
  * Tip (apex) fixed every frame: head loc = apex - dir * len. Rotation, shaft root, shaft length,
    colour untouched.
  * Only time/geometry (never camera) may change the size: a head never takes more than half its
    arrow (world length root->apex), so while the arrow draws on, the head is scaled down with
    the same shape: len_t = min(Lh, 0.5*arrow_len_t), r_t = R*len_t/Lh.
  * Overlap: no per-frame screen shrink. Heads whose world cones come closer than PAD (both visible)
    get ONE constant world factor for their whole life (geometry, not camera). Reported.
Camera is read only to pick D once per arrow and for the report/flags (px floors at every frame)."""
import numpy as np

MIN_HEAD_BASE_PX = 11.0     # kit MIN_HEAD_PX[1]
MIN_HEAD_LEN_PX = 14.0      # kit VIEW_HEAD_MIN_PX: end-on visible length
MIN_SHAFT_PX = 1.6
MAX_HEAD_BASE_PX = 30.0
MAX_FRACTION = 0.50         # kit UPGRADE_MAX_FRACTION (head <= half its arrow), world length here
FULL_ALPHA = 0.99           # "fully on" = alpha >= 99% of its max
ACROSS = 0.5                # |facing| below this = pointing across the view


def unit(v):
    v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n < 1e-12, 1.0, n)


def qrot(q, v):
    q = np.asarray(q, float); v = np.asarray(v, float)
    u = q[..., 1:]; w = q[..., :1]
    t = 2 * np.cross(u, v)
    return v + w * t + np.cross(u, t)


def cam_axes(cq):
    cq = unit(cq)
    return qrot(cq, [1, 0, 0]), qrot(cq, [0, 1, 0]), qrot(cq, [0, 0, 1])


def depth(cpos, cq, p):
    _, _, B = cam_axes(cq)
    return np.sum((np.asarray(cpos) - np.asarray(p)) * B, -1)


def project(cpos, cq, p, F):
    L, U, B = cam_axes(cq); d = np.asarray(p, float) - np.asarray(cpos, float)
    z = np.maximum(1e-9, -np.sum(d * B, -1))
    return np.stack([F * np.sum(d * L, -1) / z, F * np.sum(d * U, -1) / z], -1)


def head_geom(loc, q, scale):
    """Baked head: mesh +Z 0..1, scale=(r,r,len). Returns dir, apex, r, len per frame."""
    d = unit(qrot(unit(q), [0, 0, 1]))
    ln = np.asarray(scale)[:, 2]; r = np.asarray(scale)[:, 0]
    return d, np.asarray(loc) + d * ln[:, None], r, ln


def solve_arrow(H, shafts, root, cam, extra=()):
    """H: dict(location (n,3), rotation_quaternion (n,4), scale (n,3), color (n,4)) of the head.
    shafts: list of track dicts (location, scale, color). root: (n,3) arrow start (first shaft loc).
    cam: (cpos (n,3), cq (n,4), F). Returns dict(new head loc/scale, new shaft scales, constants, flags).
    Frames where the head is hidden keep their old values exactly."""
    cpos, cq, F = cam
    d, apex, r, ln = head_geom(H['location'], H['rotation_quaternion'], H['scale'])
    a = H['color'][:, 3]
    vis = (a > 1e-3) & (ln > 1e-7)
    if not vis.any():
        return None
    full = vis & (a >= FULL_ALPHA * a[vis].max())
    base = apex - d * ln[:, None]
    dep = depth(cpos, cq, apex)
    D = float(np.median(dep[full]))
    # delivered on-screen head radius (px) on fully-on frames, at the main distance
    px_r = r * F / np.maximum(1e-9, depth(cpos, cq, base))
    R = float(np.median(px_r[full])) * D / F
    _, _, B = cam_axes(cq)
    facing = -np.sum(d * B, -1)                   # +1 toward the camera
    across = full & (np.abs(facing) < ACROSS)
    ratio_src = across if across.sum() >= 3 else full
    ratio = float(np.median(ln[ratio_src] / np.maximum(1e-12, r[ratio_src])))
    Lh = R * ratio
    # shaft radius: all shafts/arcs of one arrow share one value
    Rs_px = []
    for S in shafts:
        sv = full & (S['scale'][:, 0] > 1e-7) & (S['color'][:, 3] > 1e-3)
        if sv.any():
            Rs_px.append(S['scale'][sv, 0] * F / np.maximum(1e-9, depth(cpos[sv], cq[sv], S['location'][sv])))
    Rs = float(np.median(np.concatenate(Rs_px))) * D / F if Rs_px else None
    return dict(D=D, R=R, Lh=Lh, ratio=ratio, Rs=Rs, vis=vis, full=full, apex=apex, dir=d,
                root=np.asarray(root), F=F, ratio_from='across' if ratio_src is across else 'full')


def head_size(sol, k=1.0):
    """Per-frame head (r, len) from world constants and world arrow length only (no camera)."""
    alen = np.linalg.norm(sol['apex'] - sol['root'], axis=1)
    Lh, R = sol['Lh'] * k, sol['R'] * k
    ln = np.minimum(Lh, MAX_FRACTION * alen)
    return R * ln / Lh, ln


def apply_head(H, sol, k=1.0):
    r_t, ln_t = head_size(sol, k)
    vis = sol['vis']
    loc = H['location'].copy(); sc = H['scale'].copy()
    loc[vis] = sol['apex'][vis] - sol['dir'][vis] * ln_t[vis, None]
    sc[vis, 0] = r_t[vis]; sc[vis, 1] = r_t[vis]; sc[vis, 2] = ln_t[vis]
    return loc, sc


def apply_shaft(S, Rs):
    sc = S['scale'].copy()
    on = sc[:, 0] > 1e-7
    sc[on, 0] = Rs; sc[on, 1] = Rs
    return sc


# ---------------- constant world overlap factor (geometry only) ----------------
def seg_dist(p0, p1, q0, q1):
    """Closest distance between segments p0p1 and q0q1 (vectorised over frames)."""
    u = p1 - p0; v = q1 - q0; w = p0 - q0
    a = np.sum(u * u, -1); b = np.sum(u * v, -1); c = np.sum(v * v, -1)
    d = np.sum(u * w, -1); e = np.sum(v * w, -1)
    den = np.maximum(a * c - b * b, 1e-18)
    s = np.clip((b * e - c * d) / den, 0, 1)
    t = np.clip((b * s + e) / np.maximum(c, 1e-18), 0, 1)
    s = np.clip((b * t - d) / np.maximum(a, 1e-18), 0, 1)
    return np.linalg.norm(w + u * s[..., None] - v * t[..., None], axis=-1)


def pair_factor(si, sj, pad, kmin=0.5):
    """One constant k (shared by both, equal-shrink like the kit's equal rule) so the two cones,
    scaled about their tips, keep `pad` world clearance on every frame both are visible."""
    both = si['vis'] & sj['vis']
    if not both.any():
        return 1.0, 0
    def gap(k):
        ri, li = head_size(si, k); rj, lj = head_size(sj, k)
        ai, aj = si['apex'][both], sj['apex'][both]
        bi = ai - si['dir'][both] * li[both, None]; bj = aj - sj['dir'][both] * lj[both, None]
        return seg_dist(ai, bi, aj, bj) - (ri[both] + rj[both]) - pad
    if gap(1.0).min() >= 0:
        return 1.0, 0
    lo, hi = kmin, 1.0
    if gap(lo).min() < 0:
        return kmin, int((gap(lo) < 0).sum())
    for _ in range(30):
        m = 0.5 * (lo + hi)
        if gap(m).min() >= 0: lo = m
        else: hi = m
    return lo, 0


def flags(sol, k, cam, frames):
    """Pixel floors/ceilings at every visible frame (report only, never feeds a size)."""
    cpos, cq, F = cam
    r_t, ln_t = head_size(sol, k)
    vis = sol['vis']
    apex = sol['apex']; base = apex - sol['dir'] * ln_t[:, None]
    pa, pb = project(cpos, cq, apex, F), project(cpos, cq, base, F)
    vis_len = np.linalg.norm(pa - pb, axis=1)
    base_px = 2 * r_t * F / np.maximum(1e-9, depth(cpos, cq, base))
    shaft_px = (2 * sol['Rs'] * F / np.maximum(1e-9, depth(cpos, cq, sol['root']))
                if sol['Rs'] else np.full(len(vis), np.inf))
    # an end-on head reads by its visible length OR its round base; it fails only if both are small
    small_head = vis & (np.maximum(vis_len, base_px) < MIN_HEAD_LEN_PX)
    out = dict(
        under_14px=spans(small_head, frames), under_11px_base=spans(vis & (base_px < MIN_HEAD_BASE_PX), frames),
        shaft_under_1p6=spans(vis & (shaft_px < MIN_SHAFT_PX), frames),
        over_30px_base=spans(vis & (base_px > MAX_HEAD_BASE_PX), frames),
        min_head_px=float(np.min(np.maximum(vis_len, base_px)[vis])), max_base_px=float(np.max(base_px[vis])))
    # report only: the head at its MAIN frame (fully-on frame whose apex depth is closest to D)
    full = sol['full']; dep = depth(cpos, cq, apex)
    im = int(np.flatnonzero(full)[np.argmin(np.abs(dep[full] - sol['D']))])
    facing = float(-np.sum(sol['dir'][im] * cam_axes(cq[im:im + 1])[2][0]))
    out.update(main_frame=int(frames[im]), main_len_px=float(vis_len[im]), main_base_px=float(base_px[im]),
               main_px=float(max(vis_len[im], base_px[im])), main_angle_to_view_deg=float(np.degrees(np.arccos(np.clip(-facing, -1, 1)))),
               main_ok_14=bool(max(vis_len[im], base_px[im]) >= MIN_HEAD_LEN_PX))
    return out


def spans(mask, frames=None):
    idx = np.flatnonzero(mask)
    if not len(idx): return []
    cut = np.flatnonzero(np.diff(idx) > 1)
    s = np.r_[idx[0], idx[cut + 1]]; e = np.r_[idx[cut], idx[-1]]
    if frames is None: return [[int(a), int(b)] for a, b in zip(s, e)]
    return [[int(frames[a]), int(frames[b])] for a, b in zip(s, e)]
