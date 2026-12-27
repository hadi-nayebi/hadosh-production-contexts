#!/usr/bin/env python3
"""Explore tilt-geometry variants + offset search (replica Judge, head pos replaced)."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ("unit4-build", "kit", "unit3-build", "work/u4-c1-g11-fix"):
    sys.path.insert(0, os.path.join(ROOT, p))
import gate_u4_gen as G
import arrow_layer as AL
import prove_g11 as P

NF = 680
cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, bboxes = P.load()
SPEC = os.path.join(ROOT, "unit4-build/spec")
arrows = json.load(open(os.path.join(SPEC, "arrows.json")))
bmap = {r["boat"]: r for r in json.load(open(os.path.join(SPEC, "boats_map.json")))["boats"]}
items = {i["id"]: i for i in arrows["map_arrows"]["items"]}
PLAN = {p["id"]: p for p in AL.plan_arrows(arrows, json.load(open(os.path.join(SPEC, "boats_map.json"))),
                                           [0.1, -0.58, 0.1442])}
for b in cfg["boats"]:
    print("plan", b, "length %.4f head_len %.4f overlap %s" % (items[b]["length"], PLAN[b]["head_len"], items[b]["overlap"]))
# v3 settled relationships f613
for b in cfg["boats"]:
    hz = vmw[612, vd.idx[f"Head | {b}"], 2, 3]
    pz = vmw[612, vd.idx[f"Map pin | {b}"], 2, 3] if f"Map pin | {b}" in vd.idx else float("nan")
    wz = vmw[612, vd.idx[f"Word | {b}"], 2, 3] if f"Word | {b}" in vd.idx else float("nan")
    print("v3 f613", b, "head_z %.3f pin_z %.3f word_z %.3f" % (hz, pz, wz))

# fitted tip_z keys from old fill (linear interp)
fill = json.load(open(os.path.join(ROOT, "unit4-build/spec-g11-fill.json")))
tipz_old = {}
for e in fill["entries"]:
    if e["op"] == "set_arrows_item_field":
        k = e["value"]["keys"]
        tipz_old[e["select"]["id"]] = np.interp(np.arange(1, NF + 1), [x[0] for x in k], [x[1] for x in k])

def head_pos(tip_z_map):
    out = {}
    for b in cfg["boats"]:
        hub = np.array(mw[:NF, d.idx[f"Vector | {b}"], :3, 3], dtype=np.float64)
        gen = np.array(mw[:NF, d.idx[f"Head | {b}"], :3, 3], dtype=np.float64)
        ang = math.radians(bmap[b]["angle_deg"]); length = items[b]["length"]; hl = PLAN[b]["head_len"]
        dirxy = np.array([math.cos(ang), math.sin(ang)])
        tip = np.zeros((NF, 3))
        tip[:, 0] = hub[:, 0] + dirxy[0] * length
        tip[:, 1] = hub[:, 1] + dirxy[1] * length
        tip[:, 2] = tip_z_map[b]
        v = tip - hub; L = np.linalg.norm(v, axis=1)
        rel = gen - hub
        q = (rel[:, 0] * dirxy[0] + rel[:, 1] * dirxy[1]) / (length - hl)
        print(" q range", b, round(float(q.min()), 4), round(float(q.max()), 4), "q613", round(float(q[612]), 4))
        out[b] = hub + (q * (L - hl))[:, None] * (v / L[:, None])
    return out

def corrected(tip_z_map):
    corr = {}
    for b in cfg["boats"]:
        hub_z = float(mw[612, d.idx[f"Vector | {b}"], 2, 3]); length = items[b]["length"]; hl = PLAN[b]["head_len"]
        tz = tip_z_map[b].copy()
        for _ in range(8):
            L = np.sqrt(length ** 2 + (tz - hub_z) ** 2)
            tz = hub_z + (tip_z_map[b] - hub_z) * L / np.maximum(L - hl, 1e-9)
        corr[b] = tz
    return corr

def judge_with(pos):
    j = P.Judge(cfg, meta, mw, ch, d, bboxes)
    chans = list(meta["channels"])
    lens = np.asarray(ch[:NF, chans.index("camera|lens")], dtype=np.float64)
    sensor = np.asarray(ch[:NF, chans.index("camera|sensor_width")], dtype=np.float64)
    newpts = []
    for pk, kind, pn, px, valid in j.points:
        if kind == "Head":
            px, v2 = P.project(j.cam, lens, sensor, pos[pk])
            valid = valid & v2
        newpts.append((pk, kind, pn, px, valid))
    j.points = newpts
    return j

def search(j, boat, span=0.60):
    best = None
    for step, sp, cx, cy in ((0.02, span, 0.0, 0.0), (0.005, 0.03, None, None), (0.001, 0.008, None, None)):
        if cx is None:
            if best is None: break
            cx, cy = best[1], best[2]
        n = int(sp / step)
        for ix in range(-n, n + 1):
            for iy in range(-n, n + 1):
                off = (cx + ix * step, cy + iy * step)
                s, mv, margin, _ = j.score(boat, off)
                if s >= 10.0 and mv >= 8.0 and margin >= 4.0:
                    cand = (math.hypot(*off), off[0], off[1], s, mv, margin)
                    if best is None or cand[0] < best[0] - 1e-12:
                        best = cand
        print(" search", boat, "step", step, "best", best)
    return best

for label, tz in (("OLD tip_z=v3headz", tipz_old), ("CORRECTED head_z=v3headz", corrected(tipz_old))):
    print("===", label)
    pos = head_pos(tz)
    j = judge_with(pos)
    for boat, old in (("houseboat", (0.0, -0.011)), ("speedboat", (0.211, -0.093))):
        print(label, boat, "old off score", [round(x, 1) for x in j.score(boat, old)[:3]])
        print(label, boat, "zero score", [round(x, 1) for x in j.score(boat, (0.0, 0.0))[:3]])
        search(j, boat)
print("EXPLORE DONE")
