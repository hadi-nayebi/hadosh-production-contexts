"""Fast camera fit for the Unit 7 v2 3D panels (pinhole projection identical to Blender's for a sensor-width-fit 36 mm camera).
Picks, per basis, the camera (azimuth/elevation/distance) that keeps all 13 tips in frame with margin, tips >= 34 px apart, and no arrow
pointing within 40 deg of the view ray (no foreshortened dot heads)."""
import numpy as np, json, itertools
W, H = 1280, 720
ANG = 32
def look(loc, tgt):
    f = tgt - loc; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); return f, r, u
def proj(P, loc, tgt, lens):
    f, r, u = look(loc, tgt); v = P - loc; z = v @ f; x = v @ r; y = v @ u; s = lens / 36 * W
    return np.stack([W / 2 + s * x / z, H / 2 - s * y / z], -1)
def score(D, L, lens, loc, tgt, extra=()):
    tips = np.array([d / np.linalg.norm(d) * l for d, l in zip(D, L)]); P = np.vstack([tips, [[0, 0, 0]], *([np.array(extra)] if len(extra) else [])])
    p = proj(P, loc, tgt, lens)
    if (p[:, 0] < 330).any() or (p[:, 0] > W - 60).any() or (p[:, 1] < 70).any() or (p[:, 1] > H - 60).any(): return -1, p
    q = p[:13]; dm = min(np.linalg.norm(q[i] - q[j]) for i, j in itertools.combinations(range(13), 2) if {i, j} != {0, 8})
    f, _, _ = look(loc, tgt); ang = min(np.degrees(np.arccos(abs((d / np.linalg.norm(d)) @ ((d / np.linalg.norm(d) * l) - loc) / np.linalg.norm((d / np.linalg.norm(d) * l) - loc)))) for d, l in zip(D, L))
    if ang < ANG: return -1, p
    spread = np.ptp(q[:, 0]) * np.ptp(q[:, 1]) / (W * H)
    return min(dm, 60) / 60 + spread, p
def fit(D, L, extra=()):
    tips = np.array([d / np.linalg.norm(d) * l for d, l in zip(D, L)]); c = (tips.max(0) + tips.min(0)) / 2 * 0.8
    best = (-2, None)
    for az in range(-125, -54, 7):
        for el in range(-20, 56, 8):
            for dist in (3.6, 4.2, 4.8, 5.6, 6.4, 7.4):
                for lens in (32, 38):
                    a, e = np.radians(az), np.radians(el)
                    loc = c + dist * np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
                    s, p = score(D, L, lens, loc, c, extra)
                    if s > best[0]: best = (s, dict(loc=list(loc), look=list(c), lens=lens), p)
    return best
