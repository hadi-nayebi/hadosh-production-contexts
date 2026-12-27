#!/usr/bin/env python3
"""C2/C3 extrapolation (re-runnable after make_fill: basis spec) on the SAME head-origin geometry (geometry.py):
q=1 (spec Word/Head/Map pin channels end <=f633, asserted), Head origin =
XY inset datum + head_z(t) linear keys f681-1962, moved cards static XY
(f680 GEN + offsets), v3 camera/lens/drawn patterns. Approximation stated:
GEN C2/C3 presence/camera not built yet; application job gates built dump."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geometry as GEO
import gate_u4_gen as G
import prove_g11 as P

cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, bboxes = GEO.load()
_, arrows, items, bmap, plans = GEO.plan()
offsets = {k: tuple(v) for k, v in json.load(open(os.path.join(GEO.HERE, "offsets.json"))).items()}
anim = json.load(open(os.path.join(GEO.SPEC_BASIS, "anim.json")))   # basis: re-runnable after make_fill
for pat in ("Word | ", "Head | ", "Map pin | "):
    ends = [max(k["co"][0] for k in c["keys"]) for c in anim["channels"]
            if c["owner"].startswith(pat) and c.get("keys")]
    print("anim channels", pat, "count", len(ends), "max last-key frame", max(ends))
    assert max(ends) <= 633

frames = np.arange(681, 1963)
head_z = {}
for b in cfg["boats"]:
    k, err, z = GEO.head_z_keys(vmw, vd, b)
    head_z[b] = GEO.interp_keys(k, frames.astype(np.float64))
qs1 = {b: np.ones(len(frames)) for b in cfg["boats"]}
pos = GEO.head_pos(cfg, items, bmap, plans, qs1, head_z, nf=len(frames))
print("C2C3 head origin f681 houseboat", np.round(pos["houseboat"][0], 3),
      "speedboat", np.round(pos["speedboat"][0], 3))

vchans = list(vmeta["channels"])
_, _, _, _, vch = G.load_dump(os.path.join(GEO.ROOT, "unit4-build/dump-gen-c01"), "v3")
cam = np.asarray(vmw[680:1962, vd.idx[vmeta["camera_key_exact"]]], dtype=np.float64)
lens = np.asarray(vch[680:1962, vchans.index("camera|lens")], dtype=np.float64)
sensor = np.asarray(vch[680:1962, vchans.index("camera|sensor_width")], dtype=np.float64)
mw680 = np.asarray(mw[679], dtype=np.float64)
for boat in GEO.CARDS:
    cn = "Rim | " + boat
    lo3, hi3 = [np.array(v) for v in bboxes[cn]]
    corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                        for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
    cmw = mw680[d.idx[cn]]
    world = corners @ cmw[:, :3].T + cmw[:, 3] + np.array([offsets[boat][0], offsets[boat][1], 0.0])
    rects, centres, rvalid = [], [], []
    for i in range(len(frames)):
        px, valid = P.project(cam[i:i + 1], lens[i:i + 1], sensor[i:i + 1], world)
        rects.append([px[:, 0].min(), px[:, 1].min(), px[:, 0].max(), px[:, 1].max()])
        centres.append(px.mean(axis=0)); rvalid.append(bool(valid.all()))
    rects, centres, rvalid = np.array(rects), np.array(centres), np.array(rvalid)
    speed = np.zeros(len(frames)); speed[1:] = np.linalg.norm(centres[1:] - centres[:-1], axis=1)
    drawn_card = vd.drawn(cn)[680:1962]
    print(boat, "card drawn C2C3 frames", int(drawn_card.sum()), "of", len(frames))
    worst = []
    for b in cfg["boats"]:
        for kind in ("Head", "Map pin"):
            pn = f"{kind} | {b}"
            if kind == "Map pin" and b == boat:
                continue
            if kind == "Head":
                pts = pos[b]
            else:
                pts = np.tile(mw680[d.idx[pn], :, 3], (len(frames), 1))
            px, valid = P.project(cam, lens, sensor, pts)
            m = valid & rvalid & drawn_card & vd.drawn(pn)[680:1962]
            if not m.any():
                continue
            dx = np.maximum(np.maximum(rects[:, 0] - px[:, 0], px[:, 0] - rects[:, 2]), 0.0)
            dy = np.maximum(np.maximum(rects[:, 1] - px[:, 1], px[:, 1] - rects[:, 3]), 0.0)
            gap = np.hypot(dx, dy)
            inside = (dx == 0) & (dy == 0)
            gap[inside] = -np.minimum(np.minimum(px[inside, 0] - rects[inside, 0], rects[inside, 2] - px[inside, 0]),
                                      np.minimum(px[inside, 1] - rects[inside, 1], rects[inside, 3] - px[inside, 1]))
            for cls, cmask in (("settled", m & (speed <= 2.0)), ("moving", m & (speed > 2.0))):
                if cmask.any():
                    i = int(np.argmin(np.where(cmask, gap, np.inf)))
                    worst.append((float(gap[i]), pn, cls, int(frames[i])))
    worst.sort()
    print(boat, "worst C2C3 pairs", [(round(w[0], 1), w[1], w[2], w[3]) for w in worst[:5]])
    assert worst and worst[0][0] >= 8.0, worst[:3]
print("C2C3 OK")
