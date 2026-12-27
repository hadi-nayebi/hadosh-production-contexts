#!/usr/bin/env python3
"""Reviewer census + probes for U4-SCENE-SCALE-AUDIT (read-only)."""
import csv, json, math, os, re, sys
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/rev-u4-scene-scale-audit/scratch"))
import audit as A

rows = list(csv.DictReader(open(os.path.join(
    PROJ, "work/u4-scene-scale-audit/scale.csv"))))
print("csv_rows", len(rows))
print("families", dict(sorted(Counter(r["family"] for r in rows).items())))
print("verdicts", dict(sorted(Counter(r["verdict"] for r in rows).items())))
judged = [r for r in rows if r["verdict"] in
          ("PASS", "FAIL-SCALE", "FAIL-SCALE-ANISO", "NAMED-NEW")]
print("judged", len(judged), "named_unjudged", len(rows) - len(judged))
for fam in ("boat", "card", "arrow", "grid", "workshop"):
    fr = [r for r in rows if r["family"] == fam]
    fj = [r for r in fr if r in judged]
    ratio_rows = [r for r in fr if r["ratio_min"]]
    print("family", fam, "keys", len(fr), "judged", len(fj),
          "pass", sum(r["verdict"] == "PASS" for r in fr),
          "fail", sum(r["verdict"].startswith("FAIL") for r in fr),
          "new", sum(r["verdict"] == "NAMED-NEW" for r in fr),
          "ratio_rows", len(ratio_rows),
          "ratio_rows_not_judged", len([r for r in ratio_rows
                                       if r not in judged]))
# card ratio median: printed (all ratio rows, axis values unknown from
# csv min/max only) vs judged rows' min/max bounds
card_j = [r for r in judged if r["family"] == "card" and r["ratio_min"]]
print("card judged ratio rows", len(card_j),
      "ratio_min_med %.4f" % float(np.median(
          [float(r["ratio_min"]) for r in card_j])))
shop = [r for r in rows if r["family"] == "workshop"]
print("workshop ratio_min_range", min(r["ratio_min"] for r in shop if r["ratio_min"]),
      max(r["ratio_max"] for r in shop if r["ratio_max"]))
print("boat rows", [(r["name"], r["verdict"], r["ratio_min"], r["drawn"])
                    for r in rows if r["family"] == "boat"])
heads = [r for r in rows if r["name"].startswith("Arrowhead")]
print("arrowhead rows", len(heads), Counter(r["verdict"] for r in heads),
      "wdim present", sum(bool(r["wdim_max"]) for r in heads),
      [(r["name"], r["verdict"], r["wdim_max"]) for r in heads])
shafts = [r for r in rows if r["name"].startswith("Shaft | ")]
print("shaft rows", len(shafts), Counter(r["verdict"] for r in shafts),
      "wdim present", sum(bool(r["wdim_max"]) for r in shafts))
near = [r["name"] for r in rows if r["family"] == "near-miss"]
log = open(os.path.join(PROJ, "work/u4-scene-scale-audit/run.log")).read()
print("near_miss csv", len(near), "named_in_run_log",
      sum(n in log for n in near),
      "missing_from_log", [n for n in near if n not in log])
# common counterpart: ratio rows incl rigs vs judged only
ratio_rows = [r for r in rows if r["ratio_min"]]
print("ratio_rows_all", len(ratio_rows), "judged_only",
      len([r for r in ratio_rows if r in judged]),
      "rig_or_never", len([r for r in ratio_rows if r not in judged]))

# dump-level: pres never-drawn, nonfinite/tiny drawn frames
meta, mw, pres = A.load_dump(os.path.join(PROJ, "unit4-build/dump"), "v3")
pres_arr = np.asarray(pres)
never = int((pres_arr.max(0) == 0).sum())
print("dump keys", len(meta["keys"]), "pres_never_drawn", never)
nonfin_keys = tiny_keys = 0
for k, name in enumerate(meta["keys"]):
    m = np.asarray(mw[:, k], dtype=np.float64)
    basis = np.linalg.norm(m[:, :, :3], axis=1)
    drawn_pres = pres_arr[:, k] > 0
    if drawn_pres.any() and not np.isfinite(m[drawn_pres]).all():
        nonfin_keys += 1
    if drawn_pres.any() and (basis[drawn_pres].max(1) <= 1e-3).all():
        tiny_keys += 1
print("drawn_nonfinite_keys", nonfin_keys, "drawn_all_tiny_keys", tiny_keys)

# synonym census: family tokens outside their family
BOAT_TOK = re.compile(r"speedboat|houseboat|galleon|cutter|canoe|coracle|"
                      r"hovercraft|kayak|longship|runabout|trireme|yacht|"
                      r"carrack|boat|ship|hull|vessel|fleet", re.I)
outside = [r["name"] for r in rows
           if BOAT_TOK.search(r["name"]) and r["family"] != "boat"]
print("boat_token_outside_boat_family", len(outside))
print("boat_token_outside_by_family",
      dict(Counter(r["family"] for r in rows
                   if BOAT_TOK.search(r["name"]) and r["family"] != "boat")))
for tok, fam in ((r"grid", "grid"), (r"card", "card"),
                 (r"cone|pointer", "arrow")):
    out = [r["name"] for r in rows
           if re.search(tok, r["name"], re.I) and r["family"] != fam]
    print("token", tok, "outside", fam, len(out), out[:8])
# count_outside for spelling evidence: SYN-token names the family
# patterns do not claim as their family (near-miss + other)
syn_out = [r["name"] for r in rows if A.SYN.search(r["name"])
           and r["family"] in ("near-miss", "other")]
print("count_outside", len(syn_out))

# unseen plants through classify+judge
def plant(name, typ, basis, ref, drawn):
    fam = A.classify(name, typ)
    try:
        v = A.judge({"basis": basis, "ref_basis": ref,
                     "drawn": drawn, "typ": typ})
    except Exception as e:  # noqa
        v = "RAISES " + type(e).__name__
    print("plant %-24s family %-9s verdict %s" % (name, fam, v))

plant("Vessel | canoe", "MESH", [2, 2, 2], [1, 1, 1], 100)
plant("Barque | canoe", "MESH", [2, 2, 2], None, 100)
plant("Fleet|Speedboat", "MESH", [2, 2, 2], [1, 1, 1], 100)
plant("FLEET | Speedboat", "MESH", [2, 2, 2], [1, 1, 1], 100)
plant("Fleet | Speedboat#2", "MESH", [2, 2, 2], [1, 1, 1], 100)
plant("ArrowheadX", "MESH", [2, 2, 2], None, 100)
plant("Shafts | canoe", "MESH", [2, 2, 2], None, 100)
plant("Grid | speed.001", "MESH", [2, 2, 2], None, 100)
plant("Cone | canoe", "MESH", [2, 2, 2], None, 100)
plant("Fleet | Speedboat", "MESH", [0, 0, 0], [1, 1, 1], 100)
plant("Fleet | Speedboat", "MESH", [-2, -2, -2], [1, 1, 1], 100)
plant("Fleet | Speedboat", "MESH", [1, 1, 1], ["1", 1, 1], 100)
plant("Fleet | Speedboat", "MESH", [1, 1, 1], [True, 1, 1], 100)
plant("Fleet | Speedboat", "MESH", [True, 1, 1], [1, 1, 1], 100)
print("unit_scale found-token path: judge_unit_scale(1.0) =",
      A.judge_unit_scale(1.0), "(run() passes 1.0 whenever a token"
      " is found, value never read; live found 0)")
