#!/usr/bin/env python3
"""Reviewer census + unseen plants for REV-U4-LIGHTING-SHADOW-AUDIT."""
import json, math, os, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_copy as A

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
keys, types = meta["keys"], meta["types"]
light, emissive, near, other = A.classify(keys, types)
print("census keys", len(keys), "light", len(light), "emissive", len(emissive),
      "near", len(near), "other", len(other))

# synonym emissive/light tokens outside the builder's EMISSIVE+BROAD sets
SYN = re.compile(r"bulb|lantern|candle|flame|torch|neon|luminous|"
                 r"incandescent|filament|ember|phosphor|led\b|beacon|"
                 r"flood|spotlight|headlamp|flashlight|sconce|chandelier",
                 re.I)
outside = [k for k in other if SYN.search(k)]
print("synonym count_outside", len(outside), sorted(outside))
judged_syn = [k for k in emissive + near if SYN.search(k)]
print("synonym inside judged/near", len(judged_syn), sorted(judged_syn))

# duplicate names in inventories (dict-by-name collapse check)
for label, path in [("u4", "unit4-build/dump/dump-v3.json"),
                    ("u3", "unit3-build/dump/dump-v9.json")]:
    inv = json.load(open(os.path.join(PROJ, path)))
    names = [o["name"] for o in inv["objects"]]
    dup = [n for n, c in Counter(names).items() if c > 1]
    print(label, "inventory objects", len(names), "unique names",
          len(set(names)), "duplicate names", len(dup), sorted(dup)[:10])
    # light-type objects in inventory vs dump keys
    lt = [o["name"] for o in inv["objects"] if o["type"] == "LIGHT"]
    print(label, "inventory LIGHT objects", lt)

# unseen plants through classify+judge together
plant_keys = ["Window wash", "Lantern | porch", "Bulb | glass",
              "Candle | desk", "Floodlight", "Spot | key",
              "Sun.001", "AREA | wash"]
plant_types = {"Window wash": "LIGHT", "Sun.001": "LIGHT",
               "AREA | wash": "LIGHT"}
for k in plant_keys:
    plant_types.setdefault(k, "MESH")
pl, pe, pn, po = A.classify(plant_keys, plant_types)
print("plant classify light", pl, "emissive", pe, "near", pn, "other", po)

# judge plants the builder did not contain
print("plant matrix_spread nan", A.judge_light(A.good_rec(
    matrix_spread=float("nan"))))
print("plant matrix_spread inf", A.judge_light(A.good_rec(
    matrix_spread=float("inf"))))
print("plant moved sun pos", A.judge_light(A.good_rec(
    pos=(100.0, 100.0, 100.0))))
print("plant energy bool-ish string", end=" ")
try:
    print(A.judge_light(A.good_rec(energy=("2.87", "2.87"))))
except Exception as e:
    print("RAISES", type(e).__name__, e)
print("plant shadow int 1", A.judge_light(A.good_rec(shadow=1)))
print("plant type lowercase sun", A.judge_light(A.good_rec(type="sun")))

# spot re-derive: shadow counts + fleet/leader diffs from raw inventory
inv4 = {o["name"]: o for o in json.load(open(os.path.join(
    PROJ, "unit4-build/dump/dump-v3.json")))["objects"]}
inv3 = {o["name"]: o for o in json.load(open(os.path.join(
    PROJ, "unit3-build/dump/dump-v9.json")))["objects"]}
print("u4 shadow true", sum(o["cycles_vis"]["shadow"]
      for o in inv4.values()), "false",
      sum(not o["cycles_vis"]["shadow"] for o in inv4.values()))
for n in ("Fleet | Houseboat", "Fleet | Speedboat",
          "Leader thread | carrack", "Leader thread | houseboat",
          "Window wash"):
    print("spot", n, "u3 shadow",
          inv3[n]["cycles_vis"]["shadow"] if n in inv3 else None,
          "u4 shadow", inv4[n]["cycles_vis"]["shadow"])
common = set(inv4) & set(inv3)
diff = [n for n in common if inv4[n]["cycles_vis"]["shadow"]
        != inv3[n]["cycles_vis"]["shadow"]]
print("spot common", len(common), "diffs", len(diff))
