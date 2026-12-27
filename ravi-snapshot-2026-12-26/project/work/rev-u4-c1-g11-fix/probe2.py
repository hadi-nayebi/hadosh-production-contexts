#!/usr/bin/env python3
"""REV-U4-C1-G11-FIX probe 2: tray infeasibility (constant-offset search,
houseboat card vs tray heads/pins), design worst margins all pairs,
C2/C3 extrapolation for ALL cards (risen heads), builder C2/C3 rerun values."""
import json, math, os, re, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ("unit4-build", "kit", "unit3-build"):
    sys.path.insert(0, os.path.join(ROOT, p))
import gate_u4_gen as G
NF = 680
cfg = G.config(os.path.join(ROOT, "work/u4-c1-g11-fix/spec-copy"))
meta, mw, pres, col, ch = G.load_dump(os.path.join(ROOT, "unit4-build/dump-gen-c01"), "gen")
vmeta, vmw, vpres, vcol, vch = G.load_dump(os.path.join(ROOT, "unit4-build/dump-gen-c01"), "v3")
d, vd = G.Dump(meta, mw, pres, col, ch), G.Dump(vmeta, vmw, vpres, vcol, vch)
boats = cfg["boats"]
names = [n for n in meta["keys"] if n.startswith("Rim | ")
         and n.split(" | ", 1)[1] in boats and d.drawn(n)[:NF].any()]
bboxes = G.bboxes_from_blends(
    [os.path.join(ROOT, "unit4-build/Picture-04-GEN-c01.blend"),
     os.path.join(ROOT, "unit4-build/assets/u4_props.blend")], names)

def project(cam, lens, sensor, pts):
    nf = pts.shape[0]
    cm = np.zeros((nf, 4, 4)); cm[:, :3, :] = cam; cm[:, 3, 3] = 1.0
    inv = np.linalg.inv(cm)
    rel = np.einsum("fij,fj->fi", inv[:, :3, :3], pts) + inv[:, :3, 3]
    depth = -rel[:, 2]
    fpx = lens / sensor * 1280.0
    return (np.stack([640.0 + fpx * rel[:, 0] / depth,
                      360.0 - fpx * rel[:, 1] / depth], axis=1), depth > 0.1)

chans = list(meta["channels"])
cam = np.asarray(mw[:NF, d.idx[meta["camera_key_exact"]]], dtype=np.float64)
lens = np.asarray(ch[:NF, chans.index("camera|lens")], dtype=np.float64)
sensor = np.asarray(ch[:NF, chans.index("camera|sensor_width")], dtype=np.float64)

def card_rects(boat, off, nf=NF, mw_=None, cam_=None, lens_=None, sensor_=None, drawn=None):
    mw_ = mw if mw_ is None else mw_; cam_ = cam if cam_ is None else cam_
    lens_ = lens if lens_ is None else lens_; sensor_ = sensor if sensor_ is None else sensor_
    cn = "Rim | " + boat
    lo3, hi3 = [np.array(v) for v in bboxes[cn]]
    corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                        for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
    cmw = np.asarray(mw_[:nf, d.idx[cn]], dtype=np.float64)
    world = (np.einsum("cj,fij->fci", corners, cmw[:, :, :3]) + cmw[:, None, :, 3]
             + np.array([off[0], off[1], 0.0]))
    cm = np.zeros((nf, 4, 4)); cm[:, :3, :] = cam_[:nf]; cm[:, 3, 3] = 1.0
    inv = np.linalg.inv(cm)
    rel = np.einsum("fij,fcj->fci", inv[:, :3, :3], world) + inv[:, None, :3, 3]
    depth = -rel[:, :, 2]
    fpx = (lens_[:nf] / sensor_[:nf] * 1280.0)[:, None]
    px = np.stack([640.0 + fpx * rel[:, :, 0] / depth,
                   360.0 - fpx * rel[:, :, 1] / depth], axis=2)
    rect = np.stack([px[:, :, 0].min(1), px[:, :, 1].min(1),
                     px[:, :, 0].max(1), px[:, :, 1].max(1)], axis=1)
    centre = px.mean(axis=1)
    speed = np.zeros(nf); speed[1:] = np.linalg.norm(centre[1:] - centre[:-1], axis=1)
    valid = (depth > 0.1).all(axis=1)
    valid &= (d.drawn(cn)[:nf] if drawn is None else drawn)
    speed[1:][~valid[:-1]] = 0.0
    return rect, valid, speed

def points(head_z=None, nf=NF, cam_=None, lens_=None, sensor_=None, mw_=None):
    cam_ = cam if cam_ is None else cam_; lens_ = lens if lens_ is None else lens_
    sensor_ = sensor if sensor_ is None else sensor_; mw_ = mw if mw_ is None else mw_
    out = []
    for n in d.keys:
        m = re.match(r"^(Map pin|Head) \| (?P<k>[^|]+)$", n)
        if m and m.group("k") in boats:
            pts = np.array(mw_[:nf, d.idx[n], :, 3], dtype=np.float64)
            if head_z is not None and m.group(1) == "Head":
                pts[:, 2] = head_z[n][:nf]
            px, valid = project(cam_[:nf], lens_[:nf], sensor_[:nf], pts)
            out.append((m.group("k"), m.group(1), n, px, valid & d.drawn(n)[:nf]))
    return out

def worst_pairs(boat, off, pts, rect=None, valid=None, speed=None):
    if rect is None:
        rect, valid, speed = card_rects(boat, off)
    moving = speed > 2.0
    rows = []
    for pk, kind, pn, px, pvalid in pts:
        if kind == "Map pin" and pk == boat:
            continue
        m = valid & pvalid[:len(rect)]
        if not m.any():
            continue
        dx = np.maximum(np.maximum(rect[:, 0] - px[:, 0], px[:, 0] - rect[:, 2]), 0.0)
        dy = np.maximum(np.maximum(rect[:, 1] - px[:, 1], px[:, 1] - rect[:, 3]), 0.0)
        gap = np.hypot(dx, dy)
        inside = (dx == 0.0) & (dy == 0.0)
        gap[inside] = -np.minimum(np.minimum(px[inside, 0] - rect[inside, 0],
                                             rect[inside, 2] - px[inside, 0]),
                                  np.minimum(px[inside, 1] - rect[inside, 1],
                                             rect[inside, 3] - px[inside, 1]))
        for cls, cmask in (("settled", m & ~moving), ("moving", m & moving)):
            if cmask.any():
                i = int(np.argmin(np.where(cmask, gap, np.inf)))
                rows.append((float(gap[i]), boat, pn, cls, i + 1))
    return rows

# tray geometry facts f613
rect, valid, speed = card_rects("houseboat", (0.0, 0.0))
print("houseboat rect f613", np.round(rect[612], 1), "width %.1f" % (rect[612, 2] - rect[612, 0]))
tray_pts = points()
heads613 = [px[612] for pk, kind, pn, px, pv in tray_pts if kind == "Head" and pv[612]]
heads613 = np.array(heads613)
print("tray head row f613 x %.1f-%.1f y %.1f-%.1f n=%d"
      % (heads613[:, 0].min(), heads613[:, 0].max(), heads613[:, 1].min(), heads613[:, 1].max(), len(heads613)))
print("houseboat rect f148", np.round(rect[147], 1), "f180", np.round(rect[179], 1))

# constant-offset search, tray heads, houseboat: maximise min(settled-8, moving)
best = None
for ox in np.arange(-0.60, 0.601, 0.02):
    for oy in np.arange(-0.60, 0.601, 0.02):
        rows = worst_pairs("houseboat", (ox, oy), tray_pts)
        s = min(r[0] for r in rows if r[3] == "settled")
        mv = min(r[0] for r in rows if r[3] == "moving")
        score = min(s - 8.0, mv)
        if best is None or score > best[0]:
            best = (score, float(ox), float(oy), s, mv)
print("tray constant-offset search houseboat best score %.2f off (%.2f,%.2f) settled %.2f moving %.2f"
      % best)

# design worst margins, ALL cards, exact v3 z + offsets
head_z = {f"Head | {b}": np.asarray(vmw[:NF, vd.idx[f"Head | {b}"], 2, 3], dtype=np.float64)
          for b in boats}
design_pts = points(head_z=head_z)
offsets = {"houseboat": (0.0, -0.011), "speedboat": (0.211, -0.093)}
allrows = []
for b in boats:
    if f"Rim | {b}" not in bboxes:
        continue
    allrows += worst_pairs(b, offsets.get(b, (0.0, 0.0)), design_pts)
for cls in ("settled", "moving"):
    rs = sorted([r for r in allrows if r[3] == cls])[:5]
    print("design worst", cls, [(round(r[0], 1), r[1], r[2], r[4]) for r in rs])

# C2/C3 extrapolation, ALL cards: static GEN XY f680, v3 camera/drawn, risen z
vchans = list(vmeta["channels"])
vcam = np.asarray(vmw[680:1962, vd.idx[vmeta["camera_key_exact"]]], dtype=np.float64)
vlens = np.asarray(vch[680:1962, vchans.index("camera|lens")], dtype=np.float64)
vsensor = np.asarray(vch[680:1962, vchans.index("camera|sensor_width")], dtype=np.float64)
NF2 = 1962 - 680
mw_static = np.tile(np.asarray(mw[679:680], dtype=np.float64), (NF2, 1, 1, 1))
pts2 = []
for n in d.keys:
    m = re.match(r"^(Map pin|Head) \| (?P<k>[^|]+)$", n)
    if m and m.group("k") in boats:
        pts = np.tile(np.asarray(mw[679, d.idx[n], :, 3], dtype=np.float64), (NF2, 1))
        if m.group(1) == "Head":
            pts[:, 2] = np.asarray(vmw[680:1962, vd.idx[n], 2, 3], dtype=np.float64)
        px, valid = project(vcam, vlens, vsensor, pts)
        pts2.append((m.group("k"), m.group(1), n, px, valid & vd.drawn(n)[680:1962]))
rows2 = []
for b in boats:
    if f"Rim | {b}" not in bboxes:
        print("C2C3 no bbox", b); continue
    rect2, valid2, speed2 = card_rects(b, offsets.get(b, (0.0, 0.0)), nf=NF2,
                                       mw_=mw_static, cam_=vcam, lens_=vlens,
                                       sensor_=vsensor, drawn=vd.drawn(f"Rim | {b}")[680:1962])
    rs = worst_pairs(b, offsets.get(b, (0.0, 0.0)), pts2, rect=rect2, valid=valid2, speed=speed2)
    rs = [(r[0], r[1], r[2], r[3], r[4] + 680) for r in rs]
    rows2 += rs
    if rs:
        w = min(rs)
        print("C2C3 worst", b, round(w[0], 1), w[2], w[3], "f%d" % w[4],
              "drawn frames", int(valid2.sum()))
print("C2C3 all-cards worst", [(round(r[0], 1), r[1], r[2], r[3], r[4])
                               for r in sorted(rows2)[:6]])
print("PROBE2 DONE")
