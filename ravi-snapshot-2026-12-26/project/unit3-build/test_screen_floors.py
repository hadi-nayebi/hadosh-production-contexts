"""Tests for check_screen_floors (U3-SCREEN-FLOORS). Plain Python, no Blender.

Known-bad probes (from the brief, written before the check was trusted):
  K1 a 13 x 11 px head must FAIL (14 x 11 passes; 14 x 10.9 fails)
  K2 a 1.4 px rod must FAIL (1.5 px passes)
  K3 a correct head moving away until it is under the floor must FAIL
  K4 approved Unit 2 GEN must PASS -- run on the real dump by census_screen_floors.py
     (reported separately, see `--live`), never loosened.
Plus: projection == kit/spec_eval.project, draft scaling, whole-ramp transit exemption
(U3-SCREEN-FLOORS-2: false-alarm probe 2.1 px line with 8-frame grow passes), chunk range,
fade/pres gating, malformed refusals by name, mirrored matrices, empty evidence, the
ops known-bad catalogue, table builder geometry (cone/flat/tube/bar/curve).

Run: python3 test_screen_floors.py [--live]
"""
import copy
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import check_screen_floors as C  # noqa: E402

KIT = os.path.join(os.path.dirname(HERE), "kit")
sys.path.insert(0, KIT)
import spec_eval  # noqa: E402

FAILS = []


def ok(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f" -- {extra}" if extra and not cond else ""))
    if not cond:
        FAILS.append(name)


FPX1280 = 35.0 / 36.0 * 1280.0       # px per unit at depth 1


def rot_y(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


R_X = rot_y(90)  # local +Z -> world +X (screen-horizontal axis)


def mat(R=np.eye(3), t=(0, 0, 0), s=1.0):
    m = np.zeros((3, 4))
    m[:, :3] = np.asarray(R) * s
    m[:, 3] = t
    return m


def make_dump(objs, F, res=(1280, 720), cam=None, lens=35.0, sensor=36.0):
    """objs: {name: (mats (F,3,4), pres (F,), alpha (F,))}. Camera at origin, -Z view."""
    names = list(objs)
    N = len(names) + 1
    mw = np.zeros((F, N, 3, 4))
    mw[:, 0] = mat() if cam is None else cam
    col = np.ones((F, N, 4))
    pres = np.ones((F, N), np.uint8)
    for i, n in enumerate(names, 1):
        m, p, a = objs[n]
        mw[:, i], pres[:, i], col[:, i, 3] = m, p, a
    ch = np.array([[lens, sensor]] * F, float)
    return {"meta": {}, "cam_key": "Cam", "pos": {"Cam": 0, **{n: i for i, n in enumerate(names, 1)}},
            "mw": mw, "col": col, "pres": pres, "ch": ch,
            "channels": ["camera|lens", "camera|sensor_width"], "frames": [1, F], "res": list(res)}


def static(m, F, pres=1, alpha=1.0):
    return (np.repeat(np.asarray(m)[None], F, 0), np.full(F, pres, np.uint8), np.full(F, alpha))


def head_row(name, L, half_base):
    """Flat head (exact projection): tip +Z, base segment along local Y."""
    return {"object": name, "kind": "head", "tip": [0, 0, L], "base_center": [0, 0, 0],
            "base_points": [[0, half_base, 0], [0, -half_base, 0]]}


def rod_row(name, length, half_w):
    return {"object": name, "kind": "line", "path": [[-length / 2, 0, 0], [length / 2, 0, 0]],
            "section": [[0, half_w, 0], [0, -half_w, 0]], "section_axes": [1, 2]}


SRC = [{"path": "synthetic.blend", "sha256": "0" * 64}]


def table(rows, samples=8):
    return C.finish_table(rows, SRC, samples)


def px_to_world(px, d, W=1280):
    return px * d / (35.0 / 36.0 * W)


D = 10.0
F = 5
T_HEAD = lambda lp, bp: head_row("H", px_to_world(lp, D), px_to_world(bp, D) / 2)
POSE = mat(R_X, (0, 0, -D))


def run(rows, objs, F=F, res=(1280, 720), **kw):
    return C.check_screen_floors(table(rows), make_dump(objs, F, res, **kw))


# ---------------------------------------------------------------- K1 / K2 --
r = run([T_HEAD(14, 11)], {"H": static(POSE, F)})
ok("K0 14x11 px head passes", r[0], r[1])
ok("K0 measured length 14.000 base 11.000",
   abs(r[2]["H"]["min_length_px"] - 14) < 1e-3 and abs(r[2]["H"]["min_base_px"] - 11) < 1e-3,
   r[2].get("H"))
r = run([T_HEAD(13, 11)], {"H": static(POSE, F)})
ok("K1 13x11 px head fails by name", not r[0] and any("'H'" in p and "head below" in p for p in r[1]), r[1])
r = run([T_HEAD(14, 10.9)], {"H": static(POSE, F)})
ok("K1b 14x10.9 px head fails", not r[0], r[1])
rod = lambda w: rod_row("R", 2.0, px_to_world(w, D) / 2)
r = run([rod(1.5)], {"R": static(mat(t=(0, 0, -D)), F)})
ok("K2 1.5 px rod passes", r[0], r[1])
r = run([rod(1.4)], {"R": static(mat(t=(0, 0, -D)), F)})
ok("K2 1.4 px rod fails by name", not r[0] and any("'R'" in p and "line below" in p for p in r[1]), r[1])
# rod across the frame partly: only in-picture samples judged (thin end off-screen)
r = run([{"object": "R", "kind": "line", "path": [[-40, 0, 0], [0, 0, 0]],
          "section": [[0, px_to_world(1.6, D) / 2, 0], [0, -px_to_world(1.6, D) / 2, 0]],
          "section_axes": [1, 2]}], {"R": static(mat(t=(0, 0, -D)), F)})
ok("K2b rod running off-picture judged on in-picture samples (passes at 1.6 px)", r[0], r[1])

# ---------------------------------------------------------------------- K3 --
F3 = 60
depths = np.linspace(8, 20, F3)
mats = np.stack([mat(R_X, (0, 0, -d)) for d in depths])
row = head_row("H", px_to_world(16, 8), px_to_world(13, 8) / 2)   # 16x13 px at d=8
r = run([row], {"H": (mats, np.ones(F3, np.uint8), np.ones(F3))}, F=F3)
first_bad = int(np.argmax(16 * 8 / depths < 14)) + 1
ok("K3 correct head receding below floor fails", not r[0], r[1])
ok("K3 failure starts at the predicted frame",
   r[2]["H"]["spans_below"] and r[2]["H"]["spans_below"][0][0] == first_bad,
   (r[2]["H"]["spans_below"], first_bad))
r = run([row], {"H": (mats[:5], np.ones(5, np.uint8), np.ones(5))}, F=5)
ok("K3b same head near the camera passes", r[0], r[1])
# end-on cone (screenshot #29): base wide, length ~0 on screen -> fails
end_on = mat(np.eye(3), (0, 0, -D))     # tip +Z points at the camera
r = run([T_HEAD(30, 30)], {"H": static(end_on, F)})
ok("K3c end-on head (reads as a ball) fails on length", not r[0] and r[2]["H"]["min_length_px"] < 1, r[1])

# ------------------------------------------------- 3D cone heads (U6-HEAD-FLOOR) --
# Ring base = cone: base >= 11 px + direction (tip offset >= max(2, 0.2*base)),
# length reported not floored at 14 (camera-facing foreshortening, REV-U6-C1-FIXES).
def cone_row(name, length_px, base_px):
    L = px_to_world(length_px, D)
    r_ = px_to_world(base_px, D) / 2
    ring = [[r_ * math.cos(a), r_ * math.sin(a), 0.0]
            for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    return {"object": name, "kind": "head", "tip": [0, 0, L],
            "base_center": [0, 0, 0], "base_points": ring}


ok("cone detection: ring base is cone, flat segment is not",
   C.is_cone_head(cone_row("H", 6, 14)) and not C.is_cone_head(T_HEAD(14, 11)))
r = run([cone_row("H", 6, 14)], {"H": static(POSE, F)})
ok("cone length 6 base 14 passes (length reported, not floored)",
   r[0] and r[2]["H"]["head_kind"] == "cone"
   and abs(r[2]["H"]["min_length_px"] - 6) < 0.01
   and abs(r[2]["H"]["min_base_px"] - 14) < 0.01, r[1])
r = run([cone_row("H", 20, 10.9)], {"H": static(POSE, F)})
ok("cone base 10.9 below floor fails by name",
   not r[0] and any("cone head below" in p for p in r[1]), r[1])
r = run([cone_row("H", 20, 11)], {"H": static(POSE, F)})
ok("cone base 11.0 at floor passes", r[0], r[1])
r = run([cone_row("H", 30, 30)], {"H": static(end_on, F)})
ok("cone truly end-on (tip offset ~0) fails direction check",
   not r[0] and r[2]["H"]["min_length_px"] < 1, r[1])
r = run([cone_row("H", 1, 30)], {"H": static(POSE, F)})
ok("cone length 1 base 30 fails direction check", not r[0], r[1])
r = run([cone_row("H", 3, 11)], {"H": static(POSE, F)})
ok("cone length 3 base 11 passes direction check", r[0], r[1])

# ----------------------------------------------------- projection identity --
rng = np.random.default_rng(7)
cams = []
for _ in range(6):
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    w, x, y, z = q
    Rq = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                   [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                   [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    cams.append(mat(Rq, rng.normal(size=3) * 3))
cams = np.stack(cams)
dd = make_dump({}, 6, cam=cams, lens=50.0, sensor=36.0)
dd["mw"][:, 0] = cams
inv, fu = C._camera(dd)
worst, compared = 0.0, 0
for f in range(6):
    m4 = np.eye(4)
    m4[:3] = cams[f]
    for _ in range(40):
        p = rng.normal(size=3) * 4
        ref = spec_eval.project(m4, p, lens=50.0, sensor=36.0, W=1280, H=720)
        px, v = C.project(inv[f:f + 1], fu[f:f + 1], p[None, None], 1280, 720)
        if ref is None:
            ok_ = not v[0, 0]
            if not ok_:
                worst = float("inf")
            continue
        compared += 1
        worst = max(worst, float(np.max(np.abs(px[0, 0] - np.asarray(ref)))) if v[0, 0] else float("inf"))
ok(f"projection == kit/spec_eval.project ({compared} points, max diff {worst:.2e} px)",
   compared > 50 and worst < 1e-6)

# ------------------------------------------------------------ draft scale --
for w, h in ((512, 288), (640, 360)):
    k = w / 1280
    good = run([T_HEAD(14, 11)], {"H": static(POSE, F)}, res=(w, h))
    bad = run([T_HEAD(13, 11)], {"H": static(POSE, F)}, res=(w, h))
    ok(f"draft {w}x{h}: floors x{k} ({14 * k:.2f}x{11 * k:.2f}), same verdicts",
       good[0] and not bad[0] and abs(good[2]["H"]["min_length_px"] - 14 * k) < 1e-3,
       (good[1], bad[1]))
r = run([rod(1.5)], {"R": static(mat(t=(0, 0, -D)), F)}, res=(512, 288))
ok("draft 512x288: 1.5 px-final rod (0.6 px) passes floor 0.6", r[0], r[1])
r = run([rod(1.4)], {"R": static(mat(t=(0, 0, -D)), F)}, res=(512, 288))
ok("draft 512x288: 1.4 px-final rod fails", not r[0], r[1])
r = run([T_HEAD(14, 11)], {"H": static(POSE, F)}, res=(1280, 800))
ok("non-16:9 res refused by name", not r[0] and any("16:9" in p for p in r[1]), r[1])

# --------------------------------------------------------- drawn gating --
Ft = 80
small_head = T_HEAD(28, 22)   # full size 28x22 px; below floor when scale < 0.5


def scaled(svals, pres=None, alpha=None):
    m = np.stack([mat(R_X, (0, 0, -D), s) for s in svals])
    n = len(svals)
    return (m, np.ones(n, np.uint8) if pres is None else pres,
            np.ones(n) if alpha is None else alpha)


ent = np.concatenate([np.linspace(0.03, 1.0, 12), np.ones(Ft - 12)])
r = run([small_head], {"H": scaled(ent)}, F=Ft)
ok("entrance dot 3%->100% over 12 frames: the whole ramp (11 moving frames) exempt, landing judged",
   r[0] and r[2]["H"]["frames_exempt_transit"] == 11, r)
ent30 = np.concatenate([np.linspace(0.03, 0.49, 30), np.ones(Ft - 30)])
r = run([small_head], {"H": scaled(ent30)}, F=Ft)
ok("30-frame ramp still exempt (bound inclusive)", r[0], r[1])
ent31 = np.concatenate([np.linspace(0.03, 0.49, 31), np.ones(Ft - 31)])
r = run([small_head], {"H": scaled(ent31)}, F=Ft)
ok("31-frame ramp is judged and fails", not r[0], r[1])
# --- REV-U3-SCREEN-FLOORS false-alarm probe: rest size under 2x floor, judged mid-ramp by
# the old <50% cut-off. 2.1 px line, uniform 8-frame grow, then rest: must PASS.
grow8 = np.concatenate([np.linspace(0.03, 1.0, 8), np.ones(Ft - 8)])
mg = np.stack([mat(t=(0, 0, -D), s=v) for v in grow8])
r = C.check_screen_floors(table([rod(2.1)]), make_dump({"R": (mg, np.ones(Ft, np.uint8), np.ones(Ft))}, Ft))
ok("false-alarm probe: 2.1 px line with an 8-frame uniform grow PASSES", r[0], r[1])
# same with exit shrink (8 frames down to a 3% dot then hidden)
shr8 = np.concatenate([np.ones(Ft - 9), np.linspace(1.0, 0.03, 8), [1e-5]])
ms = np.stack([mat(t=(0, 0, -D), s=v) for v in shr8])
r = C.check_screen_floors(table([rod(2.1)]), make_dump({"R": (ms, np.ones(Ft, np.uint8), np.ones(Ft))}, Ft))
ok("false-alarm probe: 2.1 px line with an 8-frame shrink exit PASSES", r[0], r[1])
# the real v6 shape: ramp with overshoot (bounce) then rest at its own size
bounce = np.concatenate([np.linspace(0.03, 1.1, 10), np.linspace(1.08, 1.0, 4), np.ones(Ft - 14)])
r = run([T_HEAD(15.5, 12.5)], {"H": scaled(bounce)}, F=Ft)
ok("ramp with bounce overshoot then rest: whole ramp exempt, rest judged, passes", r[0], r[1])
# a 1.4 px line at rest after a grow still fails (rest frames judged)
mg14 = np.stack([mat(t=(0, 0, -D), s=v) for v in grow8])
r = C.check_screen_floors(table([rod(1.4)]), make_dump({"R": (mg14, np.ones(Ft, np.uint8), np.ones(Ft))}, Ft))
ok("1.4 px line at rest after an 8-frame grow fails (settled frames judged)", not r[0]
   and r[2]["R"]["spans_below"][0][0] == 8, r)
# parked mid-way: grow to 45%, hold 3 frames, grow on -> the held frames are judged
hold = np.concatenate([np.linspace(0.03, 0.45, 6), np.full(3, 0.45), np.linspace(0.6, 1, 4), np.ones(Ft - 13)])
r = run([small_head], {"H": scaled(hold)}, F=Ft)
ok("grow parked at 45% for 3 frames: parked frames judged and fail", not r[0]
   and r[2]["H"]["spans_below"] == [[6, 9]], r)
# slow story shrink over 60 frames to 40% is not transit (run > 30): judged
slow = np.concatenate([np.ones(10), np.linspace(1.0, 0.4, 60), np.full(Ft - 70, 0.4)])
r = run([small_head], {"H": scaled(slow)}, F=Ft)
ok("60-frame story shrink to 40%: judged, fails", not r[0], r[1])
# long two-stage grow (approved Unit 2 GEN B016 shape): dot -> 40% in 8 frames, then on to
# full over 39 frames: first 30 frames exempt, frames 31..47 judged (>= ~70%) -> passes
b016 = np.concatenate([np.linspace(0.016, 0.40, 8), np.linspace(0.41, 1.0, 39), np.ones(Ft - 47)])
r = run([small_head], {"H": scaled(b016)}, F=Ft)
ok("47-frame two-stage grow: first second exempt, rest judged, passes", r[0]
   and r[2]["H"]["frames_exempt_transit"] == 30, r)
# long grow that is still small after its first second: frame 31 judged and fails
slowg = np.concatenate([np.linspace(0.03, 0.6, 50), np.ones(Ft - 50)])
r = run([small_head], {"H": scaled(slowg)}, F=Ft)
ok("50-frame grow still under the floor after 30 frames: judged, fails", not r[0]
   and r[2]["H"]["spans_below"][0][0] == 31, r)
# long exit shrink: last 30 frames exempt, earlier small frames judged
slowx = np.concatenate([np.ones(Ft - 51), np.linspace(1.0, 0.3, 10), np.linspace(0.29, 0.03, 40), [1e-5]])
r = run([small_head], {"H": scaled(slowx)}, F=Ft)
ok("50-frame shrink exit: last 30 exempt, earlier under-floor frames judged, fails", not r[0], r[1])
okx = np.concatenate([np.ones(Ft - 51), np.linspace(1.0, 0.6, 30), np.linspace(0.58, 0.03, 20), [1e-5]])
r = run([small_head], {"H": scaled(okx)}, F=Ft)
ok("50-frame slow-then-fast shrink exit: last 30 exempt, earlier frames judged at >= 73%, passes",
   r[0] and r[2]["H"]["frames_exempt_transit"] == 30, r)
park = np.concatenate([np.linspace(0.03, 0.45, 8), np.full(50, 0.45), np.ones(Ft - 58)])
r = run([small_head], {"H": scaled(park)}, F=Ft)
ok("head parked at 45% scale (label-inframe hole) fails", not r[0], r[1])
park49 = np.concatenate([np.full(Ft, 0.49)])
r = run([small_head], {"H": scaled(np.concatenate([np.ones(5), park49[5:]]))}, F=Ft)
ok("head shrunk to 49% and kept there fails", not r[0], r[1])
exitv = np.concatenate([np.ones(Ft - 10), np.linspace(1.0, 0.0, 10)])
r = run([small_head], {"H": scaled(exitv)}, F=Ft)
ok("exit shrink to 0 over 10 frames passes (0 scale = not drawn)", r[0], r[1])
alpha = np.ones(Ft)
alpha[40:] = 0.0
tiny = scaled(np.concatenate([np.ones(40), np.full(Ft - 40, 0.2)]), alpha=alpha)
r = run([small_head], {"H": tiny}, F=Ft)
ok("faded-out (alpha 0) small frames not judged", r[0], r[1])
pres = np.ones(Ft, np.uint8)
pres[40:] = 0
r = run([small_head], {"H": scaled(np.concatenate([np.ones(40), np.full(Ft - 40, 0.2)]), pres=pres)}, F=Ft)
ok("absent (pres 0) small frames not judged", r[0], r[1])
alpha = np.ones(Ft)
alpha[40:] = 0.3
r = run([small_head], {"H": scaled(np.concatenate([np.ones(40), np.full(Ft - 40, 0.2)]), alpha=alpha)}, F=Ft)
ok("half-faded (alpha 0.3) small head is still drawn and fails", not r[0], r[1])
collapsed = np.concatenate([np.ones(40), np.full(Ft - 40, 1e-5)])
r = run([small_head], {"H": scaled(collapsed)}, F=Ft)
ok("old absence-by-scale (1e-5) not drawn", r[0], r[1])
r = C.check_screen_floors(table([small_head, rod(1.6)]),
                          make_dump({"H": scaled(np.full(Ft, 1e-4)),
                                     "R": static(mat(t=(0, 0, -D)), Ft)}, Ft))
ok("hidden carry-over collapsed on EVERY frame is not drawn (v6 B004/B005/B016)",
   r[0] and r[2]["H"]["frames_drawn"] == 0, r[1])
# line draw-on along its length: section axes stay full -> judged (thin rod fails)
m = np.stack([mat(t=(0, 0, -D)) for _ in range(Ft)])
m[:20, 0, 0] = np.linspace(0.01, 1, 20)       # local X (length) scale animates
r = C.check_screen_floors(table([rod(1.4)]), make_dump({"R": (m, np.ones(Ft, np.uint8), np.ones(Ft))}, Ft))
ok("draw-on rod (length scale animating) is judged from frame 1, 1.4 px fails",
   not r[0] and r[2]["R"]["spans_below"][0][0] == 1, r[1])
# off-picture element judged nowhere -> empty evidence
r = run([T_HEAD(14, 11)], {"H": static(mat(R_X, (0, 0, +D)), F)})
ok("element only behind the camera: nothing measured -> fails", not r[0]
   and any("nothing was measured" in p for p in r[1]), r[1])

# off-picture end-on etc.
# min over samples: a rod receding in depth -- 3 px near, 1 px far -> fails on the far end
rr = {"object": "R", "kind": "line", "path": [[0, 0, 0], [0, 0, -20]],
      "radius": px_to_world(3.0, D) / 2, "section_axes": "all"}
recede = mat(rot_y(-30), (0, 0, -D))
r = C.check_screen_floors(table([rr]), make_dump({"R": static(recede, F)}, F))
ok("receding line: thin far end fails (minimum over samples)", not r[0]
   and r[2]["R"]["min_width_px"] < 1.5, r[1])
# only in-picture samples judged: a line whose thin part lies off-picture passes
offp = {"object": "R", "kind": "line", "path": [[-1, 0, -D], [1, 0, -D], [20, 0, -D], [200, 0, -100]],
        "radius": px_to_world(3.0, D) / 2, "section_axes": "all"}
r = C.check_screen_floors(table([offp]), make_dump({"R": static(mat(), F)}, F))
ok("line thin only off-picture (0.3 px at depth 100, outside frame) passes", r[0], r[1])
# non-uniform squash entrance: one section axis growing 30%->100% over 10 frames is a ramp
# of the smallest-axis fraction (exempt); the same axis HELD at 30% for 10 frames is parked
Fs = 40
msq = np.stack([mat(t=(0, 0, -D)) for _ in range(Fs)])
msq[:10, :, 1] *= np.linspace(0.3, 0.95, 10)[:, None]
r = C.check_screen_floors(table([rod(1.6)]), make_dump({"R": (msq, np.ones(Fs, np.uint8), np.ones(Fs))}, Fs))
ok("10-frame squash entrance (section axis 30%->95%) exempt by smallest-axis fraction", r[0]
   and r[2]["R"]["frames_exempt_transit"] == 10, r)
msq2 = np.stack([mat(t=(0, 0, -D)) for _ in range(Fs)])
msq2[:10, :, 1] *= 0.3
r = C.check_screen_floors(table([rod(1.6)]), make_dump({"R": (msq2, np.ones(Fs, np.uint8), np.ones(Fs))}, Fs))
ok("section axis held at 30% for 10 frames is parked, judged, fails", not r[0], r[1])

# ------------------------------------------------------------ chunk range --
# grow crossing the chunk start: ramp found on the whole timeline, so the in-range ramp
# frames stay exempt; a parked small head outside the range is not judged in this chunk
cross = np.concatenate([np.ones(20), np.linspace(1.0, 0.03, 10), np.full(10, 1e-5),
                        np.linspace(0.03, 1.0, 10), np.ones(Ft - 50)])
r = C.check_screen_floors(table([small_head]), make_dump({"H": scaled(cross)}, Ft), frame_range=(45, Ft))
ok("chunk starting mid-ramp: in-range ramp frames exempt, passes", r[0], r[1])
pk = np.concatenate([np.full(30, 0.45), np.ones(Ft - 30)])
r = C.check_screen_floors(table([small_head]), make_dump({"H": scaled(pk)}, Ft), frame_range=(40, Ft))
ok("parked failure outside the chunk range is not judged in this chunk", r[0], r[1])
lg = np.concatenate([np.ones(10), np.linspace(0.03, 0.6, 50), np.ones(Ft - 60)])
lg[:10] = 1e-5
r = C.check_screen_floors(table([small_head]), make_dump({"H": scaled(lg)}, Ft), frame_range=(35, Ft))
ok("long grow crossing the chunk start: its first second counted from the real start, "
   "in-range frames past it judged, fails", not r[0] and r[2]["H"]["spans_below"][0][0] == 41, r)
r = C.check_screen_floors(table([small_head]), make_dump({"H": scaled(pk)}, Ft), frame_range=(1, 39))
ok("parked failure inside the chunk range fails", not r[0], r[1])
hid = np.concatenate([np.full(40, 1e-5), np.ones(Ft - 40)])
r = C.check_screen_floors(table([small_head]), make_dump({"H": scaled(hid)}, Ft), frame_range=(1, 30))
ok("chunk with no element drawn in range: nothing to judge, passes (stated in stats)",
   r[0] and r[2]["H"]["frames_drawn"] == 0, r)
r = C.check_screen_floors(table([small_head]), make_dump({"H": scaled(pk)}, Ft), frame_range=(0, 10))
ok("frame_range starting at 0 refused by name", not r[0] and "frame_range" in r[1][0], r[1])
r = C.check_screen_floors(table([small_head]), make_dump({"H": scaled(pk)}, Ft), frame_range=(10, Ft + 5))
ok("frame_range past the dump refused by name", not r[0] and "outside" in r[1][0], r[1])
# built-scene names (kit arrow_layer): heads 'Arrowhead | <id>', history rods 'Rod | <id>'
ok("kit-built names classified: 'Arrowhead | galleon' head, 'Rod | B023 EARLIER' line, "
   "'Shaft | canoe' line, 'Axis dash | axis-0' excluded (GN screen-dash, width driver-floored; "
   "LINE until the U6 C1 census crashed on its geometry), 'GridAsset | lines' excluded",
   C.classify("Arrowhead | galleon") == "head" and C.classify("Rod | B023 EARLIER") == "line"
   and C.classify("Shaft | canoe") == "line" and C.classify("Axis dash | axis-0").startswith("excluded:")
   and C.classify("GridAsset | lines").startswith("excluded:"))
# Unit 6 names (U6-SCREEN-FLOORS-CLASSIFY): real heads judged, arc/mean-edge lines judged,
# grid z rulers + house/boat drawing parts excluded with reason; patterns stay narrow.
ok("unit6 names classified: 'Head | canoe' head, 'Arc | arc-0' + 'Mean • shaft edge' line, "
   "z ruler / Home / boat drawing parts excluded, near-miss names still unclassified",
   C.classify("Head | canoe") == "head" and C.classify("Head | house mean") == "head"
   and C.classify("Arc | arc-0") == "line" and C.classify("Arc | arc-3#2") == "line"
   and C.classify("Mean • shaft edge") == "line"
   and C.classify("Origin grid | Grid • local 1 | z+ ruler").startswith("excluded:")
   and C.classify("Origin grid | Grid • local 1 | z- ruler").startswith("excluded:")
   and C.classify("Home 00 | line#2").startswith("excluded:")
   and C.classify("carrack | detail").startswith("excluded:")
   and C.classify("houseboat | rim").startswith("excluded:")
   and C.classify("Headline | x") is None and C.classify("Arc | other") is None
   and C.classify("galleon | line") is None and C.classify("Mean • tip edge") is None)
# Unit 5 bend-piece names (U5-ARCS-DASHES-2): tube/cone meshes judged, GN arc/dash
# excluded with reason (empty base mesh; width by construction), patterns stay narrow.
ok("unit5 bend names classified: 'Glow run | canoe' + 'Common run' + 'Mean \u2022 shaft' line, "
   "'Mean \u2022 head' head, 'Arc | canoe' + 'Dash | canoe' + landed axis dash excluded, "
   "near-miss names still unclassified",
   C.classify("Glow run | canoe") == "line" and C.classify("Common run") == "line"
   and C.classify("Mean \u2022 shaft") == "line" and C.classify("Mean \u2022 head") == "head"
   and C.classify("Arc | canoe").startswith("excluded:")
   and C.classify("Dash | canoe").startswith("excluded:")
   and C.classify("Axis dash | landed-size-plus").startswith("excluded:")
   and C.classify("Dash | other") is None and C.classify("Glow run | other") is None
   and C.classify("Common run x") is None and C.classify("Mean \u2022 shaftx") is None)
try:
    C.scope({"keys": ["Headline | x"], "types": {"Headline | x": "MESH"}})
    ok("scope: planted unclassified name refused by name", False)
except C.FloorError as e:
    ok("scope: planted unclassified name refused by name", "Headline | x" in str(e))

r = C.check_screen_floors(table([row]), make_dump({"H": (mats, np.ones(F3, np.uint8), np.ones(F3))}, F3),
                          frame_step=3)
ok("sampled census (every 3rd frame) still fails the receding head, stats say frame_step 3",
   not r[0] and r[2]["H"]["frame_step"] == 3, r[1])
ok("frame_step 0 refused by name",
   not C.check_screen_floors(BASE if False else table([T_HEAD(14, 11)]),
                             make_dump({"H": static(POSE, F)}, F), frame_step=0)[0])

# ---------------------------------------------------------- refusals ------
base_rows = [T_HEAD(14, 11), rod(1.6)]
objs = {"H": static(POSE, F), "R": static(mat(t=(0, 0, -D)), F)}
DUMP = make_dump(objs, F)
BASE = table(base_rows)
ok("base table passes", C.check_screen_floors(BASE, DUMP)[0])


def refuse(name, mut, needle, dump=None, rehash=True):
    t = copy.deepcopy(BASE)
    mut(t)
    if rehash and isinstance(t.get("elements"), list):   # isolate the named defect
        try:
            t["elements_sha256"] = C.elements_digest(t["elements"], t.get("sources"))
        except (TypeError, ValueError):
            pass
    res = C.check_screen_floors(t, DUMP if dump is None else dump)
    ok(f"refuse: {name}", not res[0] and any(needle in p for p in res[1]), res[1])


refuse("empty elements", lambda t: t.update(elements=[], element_count=0), "empty")
refuse("missing elements", lambda t: t.pop("elements"), "missing top-level key 'elements'")
refuse("unknown top key", lambda t: t.update(extra=1), "unknown top-level key")
refuse("element_count mismatch", lambda t: t.update(element_count=3), "element_count")
refuse("element_count bool", lambda t: t.update(element_count=True), "element_count")
refuse("res_ref draft", lambda t: t.update(res_ref=[512, 288]), "res_ref")
refuse("line_samples 0", lambda t: t.update(line_samples=0), "line_samples")
refuse("kind typo", lambda t: t["elements"][0].update(kind="Head"), "kind")
refuse("unknown row key", lambda t: t["elements"][0].update(tipp=[0, 0, 1]), "unknown key 'tipp'")
refuse("missing tip", lambda t: t["elements"][0].pop("tip"), "missing 'tip'")
refuse("NaN tip", lambda t: t["elements"][0].update(tip=[0, 0, float("nan")]), "finite")
refuse("bool coordinate", lambda t: t["elements"][0].update(tip=[0, 0, True]), "finite")
refuse("zero-length head", lambda t: t["elements"][0].update(tip=[0, 0, 0]), "degenerate")
refuse("one base point", lambda t: t["elements"][0].update(base_points=[[0, 1, 0]]), "base_points")
refuse("duplicate row", lambda t: (t["elements"].append(copy.deepcopy(t["elements"][0])),
                                   t.update(element_count=3)), "duplicate")
refuse("object not in dump", lambda t: t["elements"][0].update(object="Ghost"), "'Ghost'")
refuse("object empty", lambda t: t["elements"][0].update(object=""), "object")
refuse("line both section and radius", lambda t: t["elements"][1].update(radius=0.1), "exactly one")
refuse("line radius 0", lambda t: (t["elements"][1].pop("section"), t["elements"][1].update(radius=0)), "radius")
refuse("line one point", lambda t: t["elements"][1].update(path=[[0, 0, 0]]), "path")
refuse("line zero length", lambda t: t["elements"][1].update(path=[[0, 0, 0], [0, 0, 0]]), "zero length")
refuse("line duplicate point", lambda t: t["elements"][1].update(
    path=[[-1, 0, 0], [-1, 0, 0], [1, 0, 0]]), "zero-length segment")
refuse("section_axes bad", lambda t: t["elements"][1].update(section_axes=[1, 1]), "section_axes")
refuse("section zero", lambda t: t["elements"][1].update(section=[[0, 0, 0], [0, 0, 0]]), "zero size")
refuse("row not a dict", lambda t: t["elements"].__setitem__(0, "H"), "not an object")
refuse("table edited after generation (coordinate nudged)",
       lambda t: t["elements"][1]["section"][0].__setitem__(1, 1.0), "elements_sha256", rehash=False)
refuse("section_axes entry dropped (re-hashed)", lambda t: t["elements"][1].update(section_axes=[2]),
       "section_axes")
refuse("path copied into section (re-hashed)",
       lambda t: t["elements"][1].update(section=copy.deepcopy(t["elements"][1]["path"])), "square")
refuse("sources sha not hex", lambda t: t["sources"][0].update(sha256="x" * 64), "sources")
refuse("sources empty", lambda t: t.update(sources=[]), "sources")
ok("refuse: table not a dict", not C.check_screen_floors([], DUMP)[0])
bad = make_dump(objs, F)
bad["mw"][:, bad["pos"]["H"], :, 0] *= -1
refuse("mirrored object matrix", lambda t: None, "mirrored", dump=bad)
bad = make_dump(objs, F)
bad["mw"][:, 0, :, 0] *= -1
refuse("mirrored camera", lambda t: None, "improper", dump=bad)
bad = make_dump(objs, F)
bad["mw"][:, 0, :, :3] *= 2
refuse("scaled camera", lambda t: None, "scaled", dump=bad)
bad = make_dump(objs, F)
bad["channels"] = ["camera|focal", "camera|sensor_width"]
refuse("lens channel missing", lambda t: None, "camera|lens", dump=bad)
bad = make_dump(objs, F)
bad["ch"][2, 0] = 0
refuse("lens 0 on one frame", lambda t: None, "lens", dump=bad)
bad = make_dump(objs, F)
bad["pres"][:, bad["pos"]["H"]] = 2
refuse("pres value 2", lambda t: None, "pres values", dump=bad)
bad = make_dump(objs, F)
bad["mw"][1, bad["pos"]["R"], 0, 3] = np.nan
refuse("NaN object matrix", lambda t: None, "non-finite", dump=bad)
bad = make_dump(objs, F)
bad["channels"] = ["camera|lens", "camera|sensor_width", "camera|shift_x"]
bad["ch"] = np.hstack([bad["ch"], np.full((F, 1), 0.1)])
refuse("camera shift", lambda t: None, "shift", dump=bad)

# ------------------------------------------------------ builder geometry --
cone = [[0, 0, 0.077]] + [[0.0614 * math.cos(a), 0.0614 * math.sin(a), -0.0756]
                          for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)] + [[0, 0, -0.0756]]
h = C.head_from_verts(cone, "cone")
ok("builder: cone apex +Z, base at -0.0756, 33 base pts",
   np.allclose(h["tip"], [0, 0, 0.077]) and abs(h["base_center"][2] + 0.0756) < 1e-9
   and len(h["base_points"]) == 33, h["tip"])
dart = [[0.152, 0, 0.009], [-0.11, 0.108, 0.009], [-0.068, 0, 0.009], [-0.11, -0.108, 0.009]]
h = C.head_from_verts(dart, "dart")
ok("builder: B016 dart tip +X, barbs at -0.11 (span 0.216)",
   np.allclose(h["tip"], [0.152, 0, 0.009]) and abs(h["base_center"][0] + 0.11) < 1e-9
   and len(h["base_points"]) == 2, h)
tri = [[-0.191, -0.1, 0], [0.191, -0.1, 0], [0, 0.24, 0], [-0.191, -0.1, 0.052],
       [0.191, -0.1, 0.052], [0, 0.24, 0.052]]
h = C.head_from_verts(tri, "Direction | head")
ok("builder: Direction | head tip +Y (prism), base y=-0.1",
   abs(h["tip"][1] - 0.24) < 1e-9 and abs(h["base_center"][1] + 0.1) < 1e-9, h)
try:
    C.head_from_verts([[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0]], "square")
    ok("builder: square (no apex) refused", False)
except C.FloorError as e:
    ok("builder: square (no apex) refused", "ambiguous" in str(e), str(e))
bar = [[sx * 1.73, sy * 0.007, sz * 0.004] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
L = C.line_from_mesh(bar, "Major axis")
ok("builder: bar along X, 4-corner section, axes [1,2]",
   L["section_axes"] == [1, 2] and len(L["section"]) == 4
   and np.allclose(sorted(abs(c[1]) for c in L["section"]), [0.007] * 4), L)
tube = [[0.009 * math.cos(a), 0.009 * math.sin(a), z] for z in (0, 1.0)
        for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
L = C.line_from_mesh(tube, "Shaft")
ok("builder: tube along Z, 16-pt ring r=0.009",
   L["section_axes"] == [0, 1] and len(L["section"]) == 16
   and np.allclose(np.linalg.norm(L["section"], axis=1), 0.009), L)
ok("builder: classify", C.classify("Arrowhead.013") == "head" and C.classify("Ray.004#2") == "line"
   and C.classify("Walnut | stringing").startswith("excluded") and C.classify("Foo") is None)
try:
    C.scope({"keys": ["Pointer | x"], "types": {"Pointer | x": "MESH"}})
    ok("scope: unclassified candidate refused by name", False)
except C.FloorError as e:
    ok("scope: unclassified candidate refused by name", "Pointer | x" in str(e))
# round cone measured via 3-D ring at an oblique angle vs analytic silhouette
ringrow = {"object": "H", "kind": "head", "tip": [0, 0, 0.3], "base_center": [0, 0, 0],
           "base_points": [[0.1 * math.cos(a), 0.1 * math.sin(a), 0]
                           for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]}
r = run([ringrow], {"H": static(POSE, F)})
exp_base = 2 * 0.1 * FPX1280 / D
ok("cone ring side-on: base px ~ 2r*f/d (within 1%)",
   abs(r[2]["H"]["min_base_px"] - exp_base) / exp_base < 0.01, (r[2]["H"], exp_base))

# ---------------------------------------------------------- catalogue -----
from known_bad_shapes import probe, assert_all_fail  # noqa: E402
os.makedirs("/tmp/screen-floors", exist_ok=True)
CAT = table([T_HEAD(14.2, 11.2), rod(1.52)], samples=2)
chk = lambda tb: C.check_screen_floors(tb, DUMP)[0]
NA = ["declared_evidence_skipped", "duplicate_keep_last", "identity_swap_count_preserving",
      "boundary_and_span", "timestamp_value", "matrix_improper", "extent_vs_origin"]
# NA reasons: no evidence/proof list in the table (element_count + elements_sha256 tested
# directly); duplicate rows tested directly (refuse: duplicate row); 2 rows of different
# kinds so no count-preserving swap exists; no frame spans in the table (frames come from
# the dump); no timestamps; matrices live in the dump (mirrored/scaled/NaN dump matrices
# tested directly above); heads/lines are measured over full extent (all base points, all
# section offsets, every in-picture sample), tested by K2b / cone ring.
try:
    rep = assert_all_fail(chk, CAT, allow_not_applicable=NA)
    ok("known-bad catalogue: every mutant killed (digest on)", True)
except AssertionError as exc:
    ok("known-bad catalogue: every mutant killed (digest on)", False, str(exc)[:800])


def chk_rehash(tb):
    """Validation alone: re-hash each mutant so the digest cannot be what kills it."""
    tb = copy.deepcopy(tb)
    if isinstance(tb, dict) and isinstance(tb.get("elements"), list):
        try:
            tb["elements_sha256"] = C.elements_digest(tb["elements"], tb.get("sources"))
        except (TypeError, ValueError):
            pass
    return C.check_screen_floors(tb, DUMP)[0]


# Equivalent survivors with the digest bypassed: geometry still valid and still above
# the floor (the table IS the geometry; a different valid geometry that clears the floor
# is a correct PASS -- the digest + sources sha bind it to the .blend), and the provenance
# path label (the sha256 is the binding, the path is a label).
REP2 = probe(chk_rehash, CAT)
surv = sorted((sh, l) for sh, v in REP2.items() if isinstance(v, dict) and "passed_wrong" in v
              for l in v["passed_wrong"])
crash = sorted((sh, l) for sh, v in REP2.items() if isinstance(v, dict) and "crashed" in v
               for l in v["crashed"])
geo = re.compile(r"^elements\.\d+\.(tip|base_center|base_points|path|section)(\.\d+)+ "
                 r"|^sources\.0\.path |^elements_sha256\b")  # harness re-hashes the digest
nonequiv = [x for x in surv if not geo.search(x[1])]
ok(f"catalogue with digest bypassed: no crashes, survivors only geometry/label "
   f"({len(surv)} equivalent)", not crash and not nonequiv, (crash, nonequiv))
json.dump({"digest_on": rep, "digest_bypassed_survivors": surv}, open("/tmp/screen-floors/probe.json", "w"),
          default=str, indent=1)

if "--live" in sys.argv:
    import subprocess
    subprocess.run([sys.executable, os.path.join(HERE, "census_screen_floors.py")], check=False)

print(f"\n{'ALL PASS' if not FAILS else 'FAILED: ' + ', '.join(FAILS)}")
sys.exit(1 if FAILS else 0)
