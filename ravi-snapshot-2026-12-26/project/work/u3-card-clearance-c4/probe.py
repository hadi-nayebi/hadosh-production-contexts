#!/usr/bin/env python3
"""Per-pair G11 detail, U3 C4: GEN dump vs v6 subset in dump-gen-c04.
Replicates gate_u3_gen G11 exactly (bbox rects, settled/moving split at
2 px/frame, clear 8 px), reporting for every hit pair: overlap frames,
worst moving gap, worst settled gap, card speed at worst frame."""
import math, os, re, sys
import numpy as np
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
sys.path.insert(0, os.path.join(PROJ, "kit"))
import gate_u3_gen as G
import spec_eval as E

LO, HI = 2189, 2948
cfg = G.config(); L = G.limits()
BLENDS = [os.path.join(PROJ, "unit3-build/Picture-03-GEN-c04.blend"),
          os.path.join(PROJ, "unit3-build/assets/u3_props.blend")]

def analyse(label):
    meta, mw, pres, col, ch = G.load_dump(
        os.path.join(PROJ, "unit3-build/dump-gen-c04"), label)
    d = G.Dump(meta, mw, pres, col, ch)
    lo, hi = max(LO, d.f0), min(HI, d.f0 + mw.shape[0] - 1)
    sl = slice(lo - d.f0, hi - d.f0 + 1)
    frames = [lo + i for i in range(hi - lo + 1)]
    cam_name = meta.get("camera_key_exact")
    cam = np.asarray(mw[sl, d.idx[cam_name]], dtype=np.float64)
    chans = list(meta.get("channels") or [])
    lens = np.asarray(ch[sl, chans.index("camera|lens")], dtype=np.float64)
    sensor = np.asarray(ch[sl, chans.index("camera|sensor_width")], dtype=np.float64)
    boats = set(cfg.get("boats") or [])
    covers = [(n.split(" | ", 1)[1], n) for n in d.keys
              if n.startswith("Rim | ") and n.split(" | ", 1)[1] in boats]
    points = []
    for n in d.keys:
        m = re.match(r"^(Map pin|Head) \| (?P<k>[^|]+)$", n)
        if m and m.group("k") in boats:
            points.append((m.group("k"),
                           "pin" if m.group(1) == "Map pin" else "head", n))
    bboxes = G.bboxes_from_blends(BLENDS, [n for _, n in covers])
    hits = []
    for ck, cn in covers:
        if not d.drawn(cn)[sl].any():
            continue
        lo3, hi3 = [np.array(v, dtype=np.float64) for v in bboxes[cn]]
        corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                            for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
        cmw = np.asarray(mw[sl, d.idx[cn]], dtype=np.float64)
        cdrawn = d.drawn(cn)[sl]
        rects, centres = {}, {}
        for i in np.where(cdrawn)[0]:
            world = corners @ cmw[i, :, :3].T + cmw[i, :, 3]
            cm = np.vstack([cam[i], [0, 0, 0, 1]])
            px = [E.project(cm, p, lens[i], sensor[i]) for p in world]
            if any(p is None for p in px):
                continue
            px = np.array(px)
            rects[i] = (px[:, 0].min(), px[:, 1].min(),
                        px[:, 0].max(), px[:, 1].max())
            centres[i] = px.mean(axis=0)
        drawn_f = [frames[i] for i in sorted(rects)]
        for pk, kind, pn in points:
            if kind == "pin" and pk == ck:
                continue
            pdrawn = d.drawn(pn)[sl]; porig = d.origins(pn)[sl]
            rows = []
            for i, r in rects.items():
                if not pdrawn[i]:
                    continue
                cm = np.vstack([cam[i], [0, 0, 0, 1]])
                p = E.project(cm, porig[i], lens[i], sensor[i])
                if p is None:
                    continue
                dx = max(r[0] - p[0], p[0] - r[2], 0.0)
                dy = max(r[1] - p[1], p[1] - r[3], 0.0)
                gap = math.hypot(dx, dy)
                if dx == 0.0 and dy == 0.0:
                    gap = -min(p[0] - r[0], r[2] - p[0],
                               p[1] - r[1], r[3] - p[1])
                speed = (float(np.linalg.norm(centres[i] - centres[i - 1]))
                         if i - 1 in centres else 0.0)
                rows.append((frames[i], gap, speed))
            if not rows:
                continue
            moving = [r for r in rows if r[2] > L["moving_px"]]
            settled = [r for r in rows if r[2] <= L["moving_px"]]
            wm = min(moving, key=lambda r: r[1]) if moving else None
            ws = min(settled, key=lambda r: r[1]) if settled else None
            overlap = [r[0] for r in rows if r[1] < 0]
            tight = [r[0] for r in rows if 0 <= r[1] < L["clear_px"]]
            if overlap or (ws and ws[1] < L["clear_px"]) or \
                    (wm and wm[1] < L["clear_px"]):
                hits.append((cn, pn, drawn_f[0], overlap, tight, wm, ws))
    print("== %s: %d hit pairs (overlap or gap<8px) ==" % (label, len(hits)))
    for cn, pn, first, overlap, tight, wm, ws in hits:
        print("%s (first drawn f%d) vs %s" % (cn, first, pn))
        print("  overlap frames: %s" % (G._ranges(overlap) or "none"))
        print("  tight(<8px, no overlap) frames: %s" % (G._ranges(tight) or "none"))
        if wm:
            print("  worst moving: %.1f px at f%d, card speed %.1f px/f"
                  % (wm[1], wm[0], wm[2]))
        if ws:
            print("  worst settled: %.1f px at f%d, card speed %.2f px/f"
                  % (ws[1], ws[0], ws[2]))
    return hits

gen = analyse("gen")
v6 = analyse("v6")
print("GEN overlap pairs:", sorted((c, p) for c, p, *_ in gen
      if any(True for _ in [1]) and _[1]))
print("v6 overlap pairs:", sorted((c, p) for c, p, *_ in v6 if _[1]))

# --- landing series for the one settled-class hit ---
def series(label, cn, pn, f_lo, f_hi):
    meta, mw, pres, col, ch = G.load_dump(
        os.path.join(PROJ, "unit3-build/dump-gen-c04"), label)
    d = G.Dump(meta, mw, pres, col, ch)
    sl = slice(LO - d.f0, HI - d.f0 + 1)
    frames = [LO + i for i in range(HI - LO + 1)]
    cam = np.asarray(mw[sl, d.idx[meta["camera_key_exact"]]], dtype=np.float64)
    chans = list(meta.get("channels") or [])
    lens = np.asarray(ch[sl, chans.index("camera|lens")], dtype=np.float64)
    sensor = np.asarray(ch[sl, chans.index("camera|sensor_width")], dtype=np.float64)
    bb = G.bboxes_from_blends(BLENDS, [cn])[cn]
    lo3, hi3 = [np.array(v, dtype=np.float64) for v in bb]
    corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                        for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
    cmw = np.asarray(mw[sl, d.idx[cn]], dtype=np.float64)
    porig = d.origins(pn)[sl]
    prev = None
    print("series %s %s vs %s" % (label, cn, pn))
    for i, f in enumerate(frames):
        if not (f_lo <= f <= f_hi or f in (2700, 2948)):
            # still need prev centre for speed at f_lo
            if f >= f_lo:
                pass
            else:
                world = corners @ cmw[i, :, :3].T + cmw[i, :, 3]
                cm = np.vstack([cam[i], [0, 0, 0, 1]])
                px = np.array([E.project(cm, p, lens[i], sensor[i]) for p in world])
                prev = px.mean(axis=0)
                continue
        world = corners @ cmw[i, :, :3].T + cmw[i, :, 3]
        cm = np.vstack([cam[i], [0, 0, 0, 1]])
        px = np.array([E.project(cm, p, lens[i], sensor[i]) for p in world])
        r = (px[:, 0].min(), px[:, 1].min(), px[:, 0].max(), px[:, 1].max())
        centre = px.mean(axis=0)
        speed = float(np.linalg.norm(centre - prev)) if prev is not None else 0.0
        prev = centre
        p = E.project(cm, porig[i], lens[i], sensor[i])
        dx = max(r[0] - p[0], p[0] - r[2], 0.0)
        dy = max(r[1] - p[1], p[1] - r[3], 0.0)
        gap = math.hypot(dx, dy)
        if dx == 0.0 and dy == 0.0:
            gap = -min(p[0] - r[0], r[2] - p[0], p[1] - r[1], r[3] - p[1])
        print("  f%d gap %.1f px card speed %.2f px/f rect w %.0f h %.0f"
              % (f, gap, speed, r[2] - r[0], r[3] - r[1]))

series("gen", "Rim | speedboat", "Map pin | hovercraft", 2578, 2600)
