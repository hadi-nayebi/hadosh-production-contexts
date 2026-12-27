#!/usr/bin/env python3
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ("unit4-build", "kit", "unit3-build", "work/u4-c1-g11-fix"):
    sys.path.insert(0, os.path.join(ROOT, p))
import arrow_layer as AL
import prove_g11 as P
cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, bboxes = P.load()
SPEC = os.path.join(ROOT, "unit4-build/spec")
arrows = json.load(open(os.path.join(SPEC, "arrows.json")))
bmap = {r["boat"]: r for r in json.load(open(os.path.join(SPEC, "boats_map.json")))["boats"]}
items = {i["id"]: i for i in arrows["map_arrows"]["items"]}
PLAN = {p["id"]: p for p in AL.plan_arrows(arrows, json.load(open(os.path.join(SPEC, "boats_map.json"))), [0.1, -0.58, 0.1442])}
print("v3 names sample", [n for n in vmeta["keys"] if "longship" in n][:20])
for fr in (148, 190, 250, 613):
    print("frame", fr)
    for b in cfg["boats"]:
        hub = vmw[fr-1, vd.idx[f"Vector | {b}"], :3, 3] if f"Vector | {b}" in vd.idx else np.array([0.1,-0.58,0.1442])
        head = vmw[fr-1, vd.idx[f"Head | {b}"], :3, 3]
        rel = head - hub
        ang = math.radians(bmap[b]["angle_deg"]); dirxy = np.array([math.cos(ang), math.sin(ang)])
        radial = rel[0]*dirxy[0] + rel[1]*dirxy[1]
        perp = -rel[0]*dirxy[1] + rel[1]*dirxy[0]
        print(" %s hub %s radial %.3f perp %.3f zrel %.3f length %.3f hl %.3f len-hl %.3f |rel| %.3f" %
              (b, np.round(hub,3), radial, perp, rel[2], items[b]["length"], PLAN[b]["head_len"],
               items[b]["length"]-PLAN[b]["head_len"], np.linalg.norm(rel)))
print("EXPLORE3 DONE")
