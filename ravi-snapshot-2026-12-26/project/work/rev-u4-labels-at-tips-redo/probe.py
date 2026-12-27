#!/usr/bin/env python3
"""REV-U4-LABELS-AT-TIPS-REDO independent probe.
Recompute H(t) from spec-copy arrows.json head_z + boats_map + plan_arrows
(not live spec, not G11 fill entries), compare to builder labels_exact.H;
judge all labels on my H; census fill ops/leaders; unseen plants."""
import json, math, os, sys, hashlib
from collections import Counter
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ("work/u4-labels-at-tips-redo", "work/u4-labels-at-tips", "unit4-build", "kit"):
    sys.path.insert(0, os.path.join(ROOT, p))
import labels_exact as E
import labels_common as C
import gate_u4_gen as G
import arrow_layer as AL

ex = E.Exact(); basis = ex.basis
copy = os.path.join(ROOT, "work/u4-labels-at-tips-redo/spec-copy")
arrows = json.load(open(os.path.join(copy, "arrows.json")))
bmap_file = json.load(open(os.path.join(copy, "boats_map.json")))
cfg = G.config(copy)
import copy as _copy
_ar = _copy.deepcopy(arrows)
for _i in _ar["map_arrows"]["items"]: _i.pop("head_z", None)  # kit change pending (dryrun limit)
plans = {p["id"]: p for p in AL.plan_arrows(_ar, bmap_file, cfg["hub"])}
items = {i["id"]: i for i in arrows["map_arrows"]["items"]}
bmap = {r["boat"]: r for r in bmap_file["boats"]}
hub = np.array(cfg["hub"], float)
frames = np.arange(1, C.NF + 1, dtype=float)
print("spec-copy arrows items", len(items),
      "head_z", sum("head_z" in i for i in items.values()),
      "tip_z", sum("tip_z" in i for i in items.values()))
myH, maxdiff = {}, 0.0
for b in C.BOATS:
    hz_spec = items[b]["head_z"]
    assert hz_spec["interpolation"] == "linear", (b, hz_spec.get("interpolation"))
    hz = np.interp(frames, [k[0] for k in hz_spec["keys"]],
                   [k[1] for k in hz_spec["keys"]])
    gen_xy = basis.world(f"Head | {b}")[:, :2, 3]
    ang = math.radians(bmap[b]["angle_deg"])
    d = np.array([math.cos(ang), math.sin(ang)])
    radial = (gen_xy - hub[:2]) @ d
    perp = (gen_xy - hub[:2]) @ np.array([-d[1], d[0]])
    denom = items[b]["length"] - plans[b]["head_len"]
    q = radial / denom
    H = np.column_stack([hub[0] + d[0] * q * denom,
                         hub[1] + d[1] * q * denom, hz])
    myH[b] = H
    maxdiff = max(maxdiff, float(np.abs(H - ex.H[b]).max()))
    print(b, "head_len %.4f q680 %.4f perpmax %.6f Hdiff %.6f" %
          (plans[b]["head_len"], q[679], np.abs(perp).max(),
           np.abs(H - ex.H[b]).max()))
print("my H (spec-copy) vs builder H max diff %.6f u" % maxdiff)
assert maxdiff < 1e-9

# judge all labels vs my exact Head + Map pin points
design = json.load(open(os.path.join(ROOT, "work/u4-labels-at-tips/design.json")))
def points(heads):
    out = []
    for b in C.BOATS:
        px, valid = C.project(basis.cam, basis.lens, basis.sensor, heads[b])
        out.append((b, "Head", f"Head | {b}", px,
                    valid & basis.drawn(f"Head | {b}")))
        px2, v2 = basis.point_px(f"Map pin | {b}")
        out.append((b, "Map pin", f"Map pin | {b}", px2, v2))
    return out
def judge(pts, rectfn):
    fails, worst_s, worst_m, per = 0, 1e9, 1e9, {}
    for b in C.BOATS:
        rect, centre, valid, speed = rectfn(b)
        pairs = C.judge_rect(rect, valid, speed, pts)
        s, mv = C.worst(pairs); per[b] = (s, mv, pairs)
        worst_s, worst_m = min(worst_s, s), min(worst_m, mv)
        fails += sum(1 for r in pairs.values()
                     if r.get("settled", (9e9,))[0] < 8.0
                     or r.get("moving", (9e9,))[0] < 0.0)
    return fails, worst_s, worst_m, per
after = lambda b: C.design_rect(basis, b, design[b]["off"], design[b]["s"])
f, ws, wm, per = judge(points(myH), after)
print("MY exact AFTER failing %d worst settled %.1f worst moving %.1f" % (f, ws, wm))
for b in C.BOATS:
    print(" ", b, "settled %.1f moving %.1f" % per[b][:2])
hov = per["hovercraft"][2]["Head | hovercraft"]
print("hovercraft vs own head", {k: (round(v[0], 1), v[1]) for k, v in hov.items()})
assert f == 0 and ws >= 8.0 and wm >= 0.0
assert round(hov["settled"][0], 1) == 19.8

# census: fill ops, leaders in copy, derived vs design, live sha now
fill = json.load(open(os.path.join(ROOT, "unit4-build/spec-rows-labels-tips-fill.json")))
ops = Counter(e["op"] for e in fill["entries"])
print("fill job", fill["job"], "entries", len(fill["entries"]), "ops", dict(ops))
claimed = {"replace_channel", "set_layout_loc_xy", "remove_leaders_item", "add_difference"}
print("ops outside claimed", sorted(set(ops) - claimed), "count_outside",
      sum(n for o, n in ops.items() if o not in claimed))
lead = json.load(open(os.path.join(copy, "leaders.json")))
print("copy leaders items", len(lead["items"]), "more_items", len(lead["more_items"]),
      [i["id"] for i in lead["items"]])
assert all(fill["derived"][b]["off"] == [round(v, 6) for v in design[b]["off"]]
           and fill["derived"][b]["scale"] == round(design[b]["s"], 6)
           for b in C.BOATS)
print("derived off/scale == design 13/13")
sha = {}
for line in open(os.path.join(ROOT, "work/u4-labels-at-tips-redo/live-spec-sha-after.txt")):
    h, n = line.split(); sha[n] = h
drift = []
for n, h in sha.items():
    p = os.path.join(ROOT, "unit4-build/spec", n)
    now = hashlib.sha256(open(p, "rb").read()).hexdigest()
    if now != h: drift.append(n)
print("live spec drift vs builder after-sha:", drift)

# unseen plant 1: smoothstep (not linear) head_z interpolation between keys
smoothH = {}
for b in C.BOATS:
    ks = items[b]["head_z"]["keys"]
    hz = np.interp(frames, [k[0] for k in ks], [k[1] for k in ks])
    # smoothstep remap within each key span
    out = hz.copy()
    for (f0, z0), (f1, z1) in zip(ks, ks[1:]):
        m = (frames > f0) & (frames < f1)
        t = (frames[m] - f0) / (f1 - f0)
        out[m] = z0 + (z1 - z0) * (t * t * (3 - 2 * t))
    smoothH[b] = myH[b].copy(); smoothH[b][:, 2] = out
f2, ws2, wm2, _ = judge(points(smoothH), after)
print("UNSEEN smoothstep head_z: failing %d worst settled %.1f moving %.1f "
      "(declared linear is the judged geometry; smoothstep is not built)" % (f2, ws2, wm2))
# unseen plant 2: yacht label shifted onto own exact head (builder planted houseboat)
off = np.array(design["yacht"]["off"], float)
planted = off + (myH["yacht"][679] - np.array(design["yacht"]["centre"]))
f3, ws3, wm3, per3 = judge(points(myH),
    lambda b: C.design_rect(basis, b, planted, design[b]["s"]) if b == "yacht" else after(b))
print("UNSEEN planted yacht-on-own-head: failing %d yacht own-head settled %.1f"
      % (f3, per3["yacht"][2]["Head | yacht"]["settled"][0]))
assert f3 >= 1 and per3["yacht"][2]["Head | yacht"]["settled"][0] < 0
# unseen spelling plant: op variant in census counter
plant_ops = Counter([e["op"] for e in fill["entries"]] + ["remove_leader_item"])
print("UNSEEN op spelling remove_leader_item outside claimed:",
      sorted(set(plant_ops) - claimed))
assert set(plant_ops) - claimed == {"remove_leader_item"}
print("PROBE OK")
