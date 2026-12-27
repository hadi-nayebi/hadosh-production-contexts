"""REV-U3-LABEL-INFRAME-2 independent probes (reviewer's own cameras/cards).
Run: render-slot/cpulock -- nice -n 15 python3 unit3-build/review/facing2.py
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from check_label_inframe import check_label_inframe  # noqa

def cam_matrix(elev_deg, yaw_deg=0.0, dist=5.0, target=(0, 0, 0)):
    e, y = math.radians(elev_deg), math.radians(yaw_deg)
    pos = np.array(target) + dist * np.array([math.sin(y) * math.cos(e) * -1 * -1,
                                              -math.cos(y) * math.cos(e), math.sin(e)])
    fwd = np.array(target) - pos; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    m = np.zeros((3, 4)); m[:, 0], m[:, 1], m[:, 2], m[:, 3] = right, up, -fwd, pos
    return m

def basis(z, y, pos, s=1.0):
    z = np.asarray(z, float); z /= np.linalg.norm(z)
    y = np.asarray(y, float) - z * np.dot(y, z); y /= np.linalg.norm(y)
    x = np.cross(y, z)
    m = np.zeros((3, 4)); m[:, 0], m[:, 1], m[:, 2], m[:, 3] = x * s, y * s, z * s, pos
    return m

def rot_min(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); c = np.dot(a, b)
    if np.linalg.norm(v) < 1e-12:
        return np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * (1 / (1 + c))

def card(kind, pos, cam, variant="builder"):
    cp, cu, cb = cam[:, 3], cam[:, 1], cam[:, 2]
    to = cp - pos
    if kind == "screen":
        return basis(cb, cu, pos)
    if kind == "point":
        if variant == "builder":       # up = camera up squared
            return basis(to, cu, pos)
        if variant == "trackto":       # Blender Track To, up axis = world Z
            return basis(to, [0, 0, 1.0], pos)
        if variant == "damped":        # Damped Track from rest (normal -Y, up +Z)
            R = rot_min(np.array([0, -1.0, 0]), to)
            return basis(R @ np.array([0, -1.0, 0]), R @ np.array([0, 0, 1.0]), pos)
    if kind == "axial":
        h = to - np.array([0, 0, 1.0]) * to[2]
        return basis(h, [0, 0, 1.0], pos)
    return basis([0, 0, 1.0], [0, 1.0, 0], pos)

def at_px(cam, px, py, W, H, lens, sensor, depth=4.0):
    f = lens / sensor * W
    R, U, B = cam[:, 0], cam[:, 1], -cam[:, 2]
    return cam[:, 3] + B * depth + R * (px - W / 2) / f * depth + U * (H / 2 - py) / f * depth

def dump(cams, cards, names, W, H, lens, sensor):
    F = len(cams)
    mw = np.stack([np.stack([c] + [cd[f] for cd in cards]) for f, c in enumerate(cams)])
    return {"keys": ["Camera"] + names, "types": dict({"Camera": "CAMERA"}, **{n: "MESH" for n in names}),
            "camera_key_exact": "Camera", "res": [float(W), float(H)], "frames": [1, F], "n_frames": F,
            "channels": ["camera|lens", "camera|sensor_width", "camera|shift_x", "camera|shift_y"],
            "mw": mw, "pres": np.ones((F, len(names) + 1), np.uint8),
            "ch": np.tile([lens, sensor, 0.0, 0.0], (F, 1))}

RECT = [-0.05, -0.02, 0.05, 0.02]
def row(n, kind, F):
    r = {"object": n, "rect": list(RECT), "facing": kind}
    if kind == "axial": r["axis"] = [0, 0, 1]
    if kind != "none": r["fixed_frames"] = [1, F]
    return r

out = []
def say(s):
    print(s); out.append(s)

# ---- A. perfect cards, grid of cameras/positions -----------------------
fails_A = []
for (W, H) in ((1280, 720), (512, 288), (1920, 1080), (1080, 1080)):
    for lens in (18.0, 35.0, 85.0):
        for elev in (0.0, 15.0, 30.0, 60.0, 80.0):
            cam = cam_matrix(elev, yaw_deg=20)
            mx, my = 0.05 * W, 0.05 * H
            ins = 0.03 * W
            pts = [(x, y) for x in (mx + ins, W / 2, W - mx - ins) for y in (my + ins, H / 2, H - my - ins)]
            for kind in ("screen", "point", "axial", "none"):
                names, cards_, rows = [], [], []
                for i, (px, py) in enumerate(pts):
                    pos = at_px(cam, px, py, W, H, lens, 36.0, depth=4.0)
                    m = card(kind, pos, cam)
                    n = f"{kind}{i}"; names.append(n); cards_.append([m, m]); rows.append(row(n, kind, 2))
                t = {"location_tol_u": 0.002, "label_count": len(rows), "labels": rows}
                ok, pr, st = check_label_inframe(t, dump([cam, cam], cards_, names, W, H, lens, 36.0))
                if not ok:
                    fails_A.append((W, H, lens, elev, kind, pr[:2]))
say(f"A perfect builder-construction cards (4 res x 3 lens x 5 elev x 4 types x 9 positions): "
    f"{len(fails_A)} configs failed")
for f in fails_A[:8]:
    say(f"   A-fail {f}")

# ---- B. other real Blender 'point' constructions ------------------------
for variant in ("trackto", "damped"):
    worst = []
    for elev in (0.0, 30.0, 60.0):
        for lens in (18.0, 35.0):
            W, H = 1280, 720
            cam = cam_matrix(elev, yaw_deg=20)
            names, cards_, rows = [], [], []
            for i, (px, py) in enumerate([(100, 60), (W / 2, 60), (W - 100, H - 60), (W / 2, H / 2), (100, H / 2)]):
                pos = at_px(cam, px, py, W, H, lens, 36.0)
                m = card("point", pos, cam, variant)
                n = f"p{i}"; names.append(n); cards_.append([m, m]); rows.append(row(n, "point", 2))
            t = {"location_tol_u": 0.002, "label_count": len(rows), "labels": rows}
            ok, pr, st = check_label_inframe(t, dump([cam, cam], cards_, names, W, H, lens, 36.0))
            mr = max(s.get("max_roll_deg", 0) for s in st.values())
            worst.append((elev, lens, ok, round(mr, 2)))
    say(f"B point card built with Blender {variant}: (elev, lens, ok, max roll deg) {worst}")

# ---- C. frozen rotation per type over small and large orbits ----------
for arc in (3.0, 8.0, 40.0):
    res = {}
    for kind in ("screen", "point", "axial"):
        F = 21
        cams = [cam_matrix(30, yaw_deg=arc * f / (F - 1)) for f in range(F)]
        pos = np.array([0.3, 0.2, 0.1])
        m0 = card(kind, pos, cams[0])
        t = {"location_tol_u": 0.002, "label_count": 1, "labels": [row("c", kind, F)]}
        ok, pr, st = check_label_inframe(t, dump(cams, [[m0] * F], ["c"], 1280, 720, 35.0, 36.0))
        res[kind] = ok
        # perfect follower passes
        okp, prp, _ = check_label_inframe(t, dump(cams, [[card(kind, pos, c) for c in cams]], ["c"], 1280, 720, 35.0, 36.0))
        res[kind + "_perfect"] = okp
    say(f"C orbit {arc} deg, frozen card ok? / perfect ok?: {res}")

# rolled card per type (10 deg about normal)
def rolled(m, deg):
    a = math.radians(deg); z = m[:, 2] / np.linalg.norm(m[:, 2])
    K = np.array([[0, -z[2], z[1]], [z[2], 0, -z[0]], [-z[1], z[0], 0]])
    R = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
    r = m.copy(); r[:, :3] = R @ m[:, :3]; return r
cam = cam_matrix(30)
res = {}
for kind in ("screen", "point", "axial"):
    m = rolled(card(kind, np.array([0, 0, 0.1]), cam), 10)
    t = {"location_tol_u": 0.002, "label_count": 1, "labels": [row("c", kind, 2)]}
    ok, pr, _ = check_label_inframe(t, dump([cam, cam], [[m, m]], ["c"], 1280, 720, 35.0, 36.0))
    res[kind] = (ok, pr[:1])
say(f"C2 card rolled 10 deg about its normal: {res}")

# ---- D. safe-area at 512x288, exact boundary -----------------------------
for (W, H) in ((1280, 720), (512, 288)):
    cam = cam_matrix(30)
    f = 35.0 / 36.0 * W
    hw = 0.05 * 4.0 / f * W * 0  # unused
    r = {}
    for side, (px, py) in {"left": (0.05 * W, H / 2), "top": (W / 2, 0.05 * H)}.items():
        for d in (-1.0, +1.0):
            # place card so its closest corner sits d px inside the safe edge
            half_px_x = 0.05 * f / 4.0
            half_px_y = 0.02 * f / 4.0
            if side == "left":
                c = (px + half_px_x + d, py)
            else:
                c = (px, py + half_px_y + d)
            pos = at_px(cam, c[0], c[1], W, H, 35.0, 36.0)
            m = card("screen", pos, cam)
            t = {"location_tol_u": 0.002, "label_count": 1, "labels": [row("c", "screen", 2)]}
            ok, pr, st = check_label_inframe(t, dump([cam, cam], [[m, m]], ["c"], W, H, 35.0, 36.0))
            r[f"{side}{d:+.0f}px"] = (ok, round(st.get("c", {}).get("worst_slack_px", float('nan')), 2))
    say(f"D safe edge at {W}x{H} (5% = {0.05*W:.1f} x {0.05*H:.1f} px): {r}")

# ---- E. readable threshold gaming --------------------------------------
cam = cam_matrix(30)
W, H = 1280, 720
def sc(px, s, kind="none"):
    m = card(kind, at_px(cam, px, H / 2, W, H, 35.0, 36.0), cam); m[:, :3] *= s; return m
t = {"location_tol_u": 0.002, "label_count": 1,
     "labels": [{"object": "c", "rect": list(RECT), "facing": "none"}]}
# 49% for 90 frames parked past the left safe edge, 1 frame at 100% inside
F = 91
cards_ = [sc(30.0, 0.49)] * 90 + [sc(W / 2, 1.0)]
ok, pr, st = check_label_inframe(t, dump([cam] * F, [cards_], ["c"], W, H, 35.0, 36.0))
say(f"E1 label parked 90 frames at 49% size, corner past left safe edge (3 s): ok={ok}")
# label rescaled down to 45% for the rest of the shot, sitting outside safe (settled, readable size)
cards_ = [sc(W / 2, 1.0)] * 30 + [sc(30.0, 0.45)] * 60
ok, pr, st = check_label_inframe(t, dump([cam] * 90, [cards_], ["c"], W, H, 35.0, 36.0))
say(f"E2 label settled at 45% of earlier size for 2 s past the left safe edge: ok={ok}")
# projected size in px of the 49% card
f = 35.0 / 36.0 * W
say(f"   rect at 100%: {0.10*f/4.0:.1f} x {0.04*f/4.0:.1f} px; at 49%: {0.049*f/4.0:.1f} x {0.0196*f/4.0:.1f} px")
# bigger card: real Unit 2-size label at 49%
t2 = {"location_tol_u": 0.002, "label_count": 1,
      "labels": [{"object": "c", "rect": [-0.6, -0.12, 0.6, 0.12], "facing": "none"}]}
cards_ = [sc(160.0, 0.49)] * 90 + [sc(W / 2, 1.0)]
ok, pr, st = check_label_inframe(t2, dump([cam] * F, [cards_], ["c"], W, H, 35.0, 36.0))
say(f"E3 big card ({1.2*f/4*0.49:.0f} px wide at 49%) parked 3 s past left safe edge: ok={ok}")

with open(os.path.join(HERE, "facing2.out"), "w") as fh:
    fh.write("\n".join(out) + "\n")
