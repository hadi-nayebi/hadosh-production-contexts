#!/usr/bin/env python3
"""Tilt infeasibility scan + C2/C3 rerun on spec-basis (spec-copy carries head_z)."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REDO = os.path.join(ROOT, "work/u4-c1-g11-fix-redo")
for p in ("unit4-build", "kit", "unit3-build", "work/u4-c1-g11-fix"):
    sys.path.insert(0, os.path.join(ROOT, p))
import gate_u4_gen as G
import prove_g11 as P
sys.path.insert(0, REDO)
import geometry as GEO
GEO.SPEC_COPY = os.path.join(REDO, "spec-basis")
cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, bboxes = GEO.load()
_, arrows, items, bmap, plans = GEO.plan()
fill = json.load(open(os.path.join(ROOT, "unit4-build/spec-g11-fill.json")))
hz = {e["select"]["id"]: e["value"] for e in fill["entries"] if e.get("field") == "head_z"}
frames = np.arange(1, 681, dtype=float)
head_z = {b: np.interp(frames, [k[0] for k in hz[b]["keys"]], [k[1] for k in hz[b]["keys"]])
          for b in cfg["boats"]}
qinfo = GEO.q_of(mw, d, cfg, items, bmap, plans)
qs = {b: qinfo[b][0] for b in cfg["boats"]}
tilt = GEO.tilt_pos(cfg, items, bmap, plans, qs, head_z)
P.CARDS = ["houseboat", "speedboat"]
judge = P.Judge(cfg, meta, mw, ch, d, bboxes)
chans = list(meta["channels"])
lens = np.asarray(ch[:680, chans.index("camera|lens")], dtype=float)
sensor = np.asarray(ch[:680, chans.index("camera|sensor_width")], dtype=float)
pts = []
for pk, kind, pn, px, valid in judge.points:
    if kind == "Head":
        px, v2 = P.project(judge.cam, lens, sensor, tilt[pk]); valid = valid & v2
    pts.append((pk, kind, pn, px, valid))
judge.points = pts
cand, cand_nomargin = [], []
for ix in range(-60, 61):
    for iy in range(-60, 61):
        off = (ix * 0.02, iy * 0.02)
        s, mv, margin, _ = judge.score("houseboat", off)
        if s >= 8 and mv >= 8:
            cand_nomargin.append((math.hypot(*off), off, round(s, 1), round(mv, 1), round(margin, 1)))
            if margin >= 4:
                cand.append(cand_nomargin[-1])
cand.sort(); cand_nomargin.sort()
print("tilt HB constant candidates settled>=8 moving>=8 margin>=4, 0.02 grid +-1.2:", len(cand), cand[:3])
print("tilt HB constant candidates without margin:", len(cand_nomargin), cand_nomargin[:3])
print("tilt candidates with |off|<0.82:", [c for c in cand if c[0] < 0.82][:3])
# C2/C3 script logic on spec-basis
print("--- check_c2c3.py exec with SPEC_COPY=spec-basis ---")
src = open(os.path.join(REDO, "check_c2c3.py")).read()
exec(compile(src, "check_c2c3.py", "exec"), {"__name__": "__main__", "__file__": os.path.join(REDO, "check_c2c3.py")})
print("PROBE2 OK")
