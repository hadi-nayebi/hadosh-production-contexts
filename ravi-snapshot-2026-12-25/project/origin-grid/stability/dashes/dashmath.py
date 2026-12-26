"""Screen-constant dashes: pure-Python mirror of the Geometry Nodes group in gn_screen_dash.py.
Camera convention = Blender: matrix_world rows (4x4), camera looks down local -Z, sensor fit horizontal."""
import numpy as np
RES = (1280.0, 720.0)
NEAR = 0.01

def cam_space(P, M):
    M = np.asarray(M, float); R = M[:3, :3]; t = M[:3, 3]
    return (P - t) @ R            # R^T (p - t) for row points

def project(P, M, lens=35.0, sensor=36.0):
    q = cam_space(P, M); z = -q[:, 2]
    k = lens / sensor * RES[0]
    with np.errstate(divide='ignore', invalid='ignore'):
        x = q[:, 0] / z * k + RES[0] / 2; y = -q[:, 1] / z * k + RES[1] / 2
    return np.stack([x, y], 1), z

def samples(a, b, n=1024):
    t = np.linspace(0, 1, n)[:, None]
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t, t[:, 0]

def screen_arc(a, b, M, n=1024, **cam):
    """Screen arc length (px) from a toward b per sample; samples behind the near plane get no length."""
    P, t = samples(a, b, n); S, z = project(P, M, **cam)
    ok = z > NEAR
    seg = np.zeros(n); d = np.linalg.norm(np.diff(S, axis=0), axis=1)
    good = ok[1:] & ok[:-1]; d = np.where(good, d, 0.)
    seg[1:] = d
    return np.cumsum(seg), S, z, t

def mask_screen(s, dash_px, gap_px, phase_px=0.):
    """dash where ((s - phase) mod period) < dash  (GN: Math 'Floored Modulo' then Less Than)."""
    P = dash_px + gap_px
    return np.mod(s - phase_px, P) < dash_px

def mask_fixed(t, n_dash, duty):
    """current build: n_dash pieces, piece j covers [j/n, j/n + duty/n] of a->b."""
    return np.mod(t * n_dash, 1.0) < duty

def runs(mask, s, S, z):
    """Visible on-screen runs -> list of (kind, length_px, clipped_at_frame_edge, touches_line_end)."""
    inside = (z > NEAR) & (S[:, 0] >= 0) & (S[:, 0] <= RES[0]) & (S[:, 1] >= 0) & (S[:, 1] <= RES[1])
    out = []; n = len(mask); i = 0
    while i < n:
        j = i
        while j + 1 < n and mask[j + 1] == mask[i] and inside[j + 1] == inside[i]:
            j += 1
        if inside[i]:
            # extend to boundaries halfway to neighbours for sub-sample accuracy
            lo = s[i] if i == 0 else (s[i - 1] + s[i]) / 2
            hi = s[j] if j == n - 1 else (s[j] + s[j + 1]) / 2
            clipped = (i > 0 and not inside[i - 1]) or (j < n - 1 and not inside[j + 1])
            out.append(('dash' if mask[i] else 'gap', hi - lo, clipped, i == 0 or j == n - 1))
        i = j + 1
    return out

def judge(rs, dash_px, gap_px, tol=.25):
    """Interior runs (not clipped, not at a line end) within +-tol of target; no gap > 2x target."""
    bad = []; worst_gap = 0.; worst_dev = 0.
    for kind, L, clipped, end in rs:
        tgt = dash_px if kind == 'dash' else gap_px
        if kind == 'gap': worst_gap = max(worst_gap, L)
        if clipped or end: continue
        dev = abs(L - tgt) / tgt; worst_dev = max(worst_dev, dev)
        if dev > tol: bad.append((kind, round(L, 2)))
    return dict(worst_dev=worst_dev, worst_gap=worst_gap, gap_ok=worst_gap <= 2 * gap_px, bad=bad)
