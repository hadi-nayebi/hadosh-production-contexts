#!/usr/bin/env python3
"""Search label-at-tip placements (settled f680, static camera), vectorized.
Centre in anchor depth plane (centre_y = anchor_y); scale s restores
front-plane screen size (depth ratio, cap 19.03px preserved).
Constraints: clearance >=10px to every Head/Map pin, >=6px to placed
labels, frame margin >=4px, own-anchor gap <=24px (houseboat <=32,
below its anchor). Objective: centre-anchor screen distance."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labels_common as C

basis = C.Basis()
points = basis.points()
FI = 679
pts680 = np.array([px[FI] for _, _, _, px, v in points if v[FI]])
print("points at f680", len(pts680))

# camera projection at f680, precomputed inverse
cm = np.zeros((4, 4)); cm[:3, :] = basis.cam[FI]; cm[3, 3] = 1.0
INV = np.linalg.inv(cm)
FPX = basis.lens[FI] / basis.sensor[FI] * 1280.0

def proj(pts):
    pts = np.atleast_2d(np.asarray(pts, dtype=float))
    rel = pts @ INV[:3, :3].T + INV[:3, 3]
    depth = -rel[:, 2]
    return np.stack([640.0 + FPX * rel[:, 0] / depth,
                     360.0 - FPX * rel[:, 1] / depth], axis=1)

design = {}
for boat in C.BOATS:
    anch = C.anchor(basis, boat)
    W = basis.world("Word | " + boat)[FI, :, 3]
    g11 = np.array(C.G11_OFF.get(boat, (0, 0, 0)), dtype=float)
    cen_raw = basis.card_corners_world(boat)[FI].mean(axis=0)
    cen0 = cen_raw - g11
    s = C.depth_of(basis, anch) / C.depth_of(basis, cen_raw)
    base = W + g11 + s * (cen0 - W)
    cn = "Rim | " + boat
    lo3, hi3 = [np.array(v) for v in basis.bboxes[cn]]
    corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                        for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
    mw = basis.world(cn)[FI]
    raw = corners @ mw[:, :3].T + mw[:, 3]
    # rect px offsets from centre px, exact at anchor depth plane centre=anchor
    off0 = anch - base
    world0 = (W + g11 + off0) + s * (raw - W)
    px0 = proj(world0)
    rect0 = np.array([px0[:, 0].min(), px0[:, 1].min(), px0[:, 0].max(), px0[:, 1].max()])
    cpx0 = px0.mean(axis=0)
    design[boat] = {"anchor": anch, "s": float(s), "base": base, "W": W, "g11": g11,
                    "rect_off": rect0 - np.array([cpx0[0], cpx0[1], cpx0[0], cpx0[1]]),
                    "apx": proj(anch)[0], "R": s * (raw - cen0)}
    print(boat, "anchor", [round(float(v), 3) for v in anch],
          "s", round(float(s), 3), "cap_unscaled", round(19.03 / float(s), 1),
          "rect_w", round(float(rect0[2] - rect0[0])), "rect_h", round(float(rect0[3] - rect0[1])))

def rect_gap_grid(rects, other):
    dx = np.maximum(np.maximum(other[0] - rects[:, 2], rects[:, 0] - other[2]), 0.0)
    dy = np.maximum(np.maximum(other[1] - rects[:, 3], rects[:, 1] - other[3]), 0.0)
    gap = np.hypot(dx, dy)
    inside = (dx == 0) & (dy == 0)
    if inside.any():
        gap[inside] = -np.minimum(
            np.minimum(rects[inside, 2], other[2]) - np.maximum(rects[inside, 0], other[0]),
            np.minimum(rects[inside, 3], other[3]) - np.maximum(rects[inside, 1], other[1]))
    return gap

def search(boat, placed):
    d = design[boat]; anch, apx = d["anchor"], d["apx"]
    best = None
    for step, span, cx, cz in ((0.02, 0.90, anch[0], anch[2]),
                               (0.005, 0.03, None, None)):
        if cx is None:
            cx, cz = best[3][0], best[3][2]
        xs = cx + np.arange(-int(span / step), int(span / step) + 1) * step
        zs = cz + np.arange(-int(span / step), int(span / step) + 1) * step
        gx, gz = np.meshgrid(xs, zs)
        centres = np.stack([gx.ravel(), np.full(gx.size, anch[1]), gz.ravel()], axis=1)
        cpx = proj(centres)
        rects = cpx[:, [0, 1, 0, 1]] + d["rect_off"][None, :]
        ok = (rects[:, 0] >= 4) & (rects[:, 1] >= 4) & (rects[:, 2] <= 1276) & (rects[:, 3] <= 716)
        # clearance to points
        dx = np.maximum(np.maximum(rects[:, None, 0] - pts680[None, :, 0],
                                   pts680[None, :, 0] - rects[:, None, 2]), 0.0)
        dy = np.maximum(np.maximum(rects[:, None, 1] - pts680[None, :, 1],
                                   pts680[None, :, 1] - rects[:, None, 3]), 0.0)
        gap = np.hypot(dx, dy)
        inside = (dx == 0) & (dy == 0)
        if inside.any():
            ii, jj = np.nonzero(inside)
            gap[ii, jj] = -np.minimum(
                np.minimum(pts680[jj, 0] - rects[ii, 0], rects[ii, 2] - pts680[jj, 0]),
                np.minimum(pts680[jj, 1] - rects[ii, 1], rects[ii, 3] - pts680[jj, 1]))
        min_clear = gap.min(axis=1)
        ok &= min_clear >= 10.0
        own_gap = C.gap_rect_point(rects, np.tile(apx, (len(rects), 1)))
        ok &= own_gap <= (32.0 if boat == "houseboat" else 24.0)
        ok &= own_gap >= 8.0  # anchor is the cone tip: >=8px from the head itself
        # outward preference (soft): label beyond its tip from the hub,
        # as in the ChatGPT R2 reference; hard constraints above decide first
        hub_px = proj(np.array([0.1, -0.58, 0.144]))[0]
        out_dir = apx - hub_px; out_dir = out_dir / np.linalg.norm(out_dir)
        rel = cpx - apx[None, :]
        cosang = (rel @ out_dir) / np.maximum(np.linalg.norm(rel, axis=1), 1e-9)
        for b2, r in placed.items():
            if b2 != boat:
                ok &= rect_gap_grid(rects, r) >= 6.0
        if boat == "houseboat":
            ok &= (rects[:, 1] > apx[1] + 8) & (np.abs(cpx[:, 0] - apx[0]) <= 70)
        # camera exit sweep f1860-1920: no label over a head/pin in frame
        for fr in range(1855, 1926):
            fi = fr - 1
            cmf = np.zeros((4, 4)); cmf[:3, :] = basis.cam[fi]; cmf[3, 3] = 1.0
            invf = np.linalg.inv(cmf)
            fpxf = basis.lens[fi] / basis.sensor[fi] * 1280.0
            corners_w = centres[:, None, :] + d["R"][None, :, :]
            rel = corners_w @ invf[:3, :3].T + invf[:3, 3]
            depth = -rel[:, :, 2]
            pxf = np.stack([640.0 + fpxf * rel[:, :, 0] / depth,
                            360.0 - fpxf * rel[:, :, 1] / depth], axis=2)
            rf = np.stack([pxf[:, :, 0].min(1), pxf[:, :, 1].min(1),
                           pxf[:, :, 0].max(1), pxf[:, :, 1].max(1)], axis=1)
            inframe = (rf[:, 2] >= 0) & (rf[:, 0] <= 1280) & (rf[:, 3] >= 0) & (rf[:, 1] <= 720) & (depth > 0.1).all(axis=1)
            pts_f = np.array([px[fi] for _, _, _, px, v in points
                              if v[fi] and 0 <= px[fi][0] <= 1280 and 0 <= px[fi][1] <= 720])
            if len(pts_f):
                dxf = np.maximum(np.maximum(rf[:, None, 0] - pts_f[None, :, 0],
                                            pts_f[None, :, 0] - rf[:, None, 2]), 0.0)
                dyf = np.maximum(np.maximum(rf[:, None, 1] - pts_f[None, :, 1],
                                            pts_f[None, :, 1] - rf[:, None, 3]), 0.0)
                gapf = np.hypot(dxf, dyf)
                ins = (dxf == 0) & (dyf == 0)
                gapf[ins] = -1.0
                ok &= ~inframe | (gapf.min(axis=1) >= 0.0)
            for b2, (cen2, R2) in placed_exit.items():
                if b2 == boat:
                    continue
                cw2 = cen2[None, :] + R2
                rel2 = cw2 @ invf[:3, :3].T + invf[:3, 3]
                dep2 = -rel2[:, 2]
                if (dep2 <= 0.1).any():
                    continue
                px2 = np.stack([640.0 + fpxf * rel2[:, 0] / dep2,
                                360.0 - fpxf * rel2[:, 1] / dep2], axis=1)
                r2 = np.array([px2[:, 0].min(), px2[:, 1].min(),
                               px2[:, 0].max(), px2[:, 1].max()])
                if r2[2] < 0 or r2[0] > 1280 or r2[3] < 0 or r2[1] > 720:
                    continue
                ok &= ~inframe | (rect_gap_grid(rf, r2) >= 0.0)
        dist = np.linalg.norm(cpx - apx[None, :], axis=1)
        score = dist * (1.0 - 0.35 * cosang)
        score[~ok] = np.inf
        i = int(np.argmin(score))
        if np.isfinite(score[i]):
            cand = (float(dist[i]), centres[i] - d["base"], rects[i], centres[i],
                    float(min_clear[i]), float(own_gap[i]), cpx[i])
            cand = cand + (float(score[i]),)
            if best is None or cand[-1] < best[-1] - 1e-9:
                best = cand
        print(f"search {boat} step {step}: " +
              (f"dist {best[0]:.0f}px centre {[round(float(v),3) for v in best[3]]} "
               f"min_clear {best[4]:.1f} own_gap {best[5]:.1f}" if best else "NONE"))
    return best

placed = {}
placed_exit = {}
order = ["houseboat", "speedboat", "cutter", "trireme", "hovercraft", "yacht",
         "galleon", "carrack", "longship", "kayak", "canoe", "coracle", "runabout"]
for it in range(2):
    for boat in order:
        best = search(boat, placed)
        assert best, boat
        design[boat].update(off=[float(v) for v in best[1]],
                            centre=[float(v) for v in best[3]],
                            rect680=[float(v) for v in best[2]],
                            dist_px=best[0], min_clear680=best[4],
                            own_gap680=best[5])
        placed[boat] = best[2]
        placed_exit[boat] = (np.array(design[boat]["centre"]), design[boat]["R"])
    print(f"pass {it}: worst min_clear680 "
          f"{min(design[b]['min_clear680'] for b in C.BOATS):.1f} "
          f"max dist {max(design[b]['dist_px'] for b in C.BOATS):.0f}")

out = {b: {"off": design[b]["off"], "s": design[b]["s"],
           "anchor": [float(v) for v in design[b]["anchor"]],
           "centre": design[b]["centre"], "rect680": design[b]["rect680"],
           "dist_px": design[b]["dist_px"], "min_clear680": design[b]["min_clear680"],
           "own_gap680": design[b]["own_gap680"]} for b in C.BOATS}
json.dump(out, open(os.path.join(C.HERE, "design.json"), "w"), indent=1)
for b in C.BOATS:
    d = out[b]
    print(b, "off", [round(v, 3) for v in d["off"]], "s", round(d["s"], 3),
          "centre", [round(v, 3) for v in d["centre"]],
          "rect", [round(v) for v in d["rect680"]],
          "dist", round(d["dist_px"]), "own_gap", round(d["own_gap680"], 1),
          "min_clear", round(d["min_clear680"], 1))
print("DESIGN DONE")
