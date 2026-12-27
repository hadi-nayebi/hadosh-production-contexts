import json, os, re, sys
import numpy as np
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-workshop-look-audit"))
sys.path.insert(0, os.path.join(PROJ, "kit"))
import audit as A
import blend_census

ref_names, meta3, ref = A.reference()
ref_set = set(ref_names)
inv = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
members = {o["name"] for o in inv["objects"] if any(c[0] in A.KEEP for c in o["collections"])}
meta, mw, pres, col, ch = A.load_dump(os.path.join(PROJ, "unit4-build/dump"), "v3")
keys = meta["keys"]
judged, near, other = A.classify(keys, members | ref_set)
inst = [k for k in judged if re.search(r"#\d+$", k)]
print("judged", len(judged), "instance keys", len(inst))
print("instance keys:", ", ".join(sorted(inst)))
# are instance keys drawn? stats vs base member
diff = []
for k in sorted(inst):
    s = A.stats(k, keys, mw, pres)
    b = A.base_name(k)
    sb = A.stats(b, keys, mw, pres) if b in keys else None
    same = sb is not None and s["drawn"] == sb["drawn"] and float(np.linalg.norm(s["pos"]-sb["pos"])) < 1e-4
    if not same:
        diff.append((k, s["drawn"], sb["drawn"] if sb else None,
                     round(float(np.linalg.norm(s["pos"]-sb["pos"])),4) if sb else None))
print("instance keys differing from base (drawn/pos):", len(diff), diff)
# extra members drawn?
extra = sorted(members - ref_set)
print("extra drawn:", [(n, A.stats(n, keys, mw, pres)["drawn"]) for n in extra])
# common members never drawn in ref
common = sorted(members & ref_set)
print("common ref_drawn 0:", [n for n in common if ref[n]["drawn"] == 0])
print("common drawn 0 but ref drawn>0 (ABSENT):", [n for n in common if A.stats(n,keys,mw,pres)["drawn"]==0 and ref[n]["drawn"]>0])
# synonym census over other
SYN = re.compile(r"fill|rim|spot|area|point|emission|bulb|candle|torch|neon|\bled\b|ambient|illumin|shade|lantern", re.I)
syn = [k for k in other if SYN.search(k)]
print("synonym keys in other:", len(syn), ", ".join(sorted(syn)))
# unseen plants through classify+judge
plants_keys = ["Window wash.001", "window_wash", "Window Wash", "Oiled floorboard#2",
               "Oiled floorboard.001", "Key light", "Fill", "Set rest | Ceramic tray#2"]
j2, n2, o2 = A.classify(plants_keys, members | ref_set)
print("plants judged", j2, "near", n2, "other", o2)
# judge holes: flat-axis growth, animated+moved, both-absent
base = {"name":"x","frames":60,"drawn":60,"nonfinite":0,"pos":np.zeros(3),
        "pos_range":0.0,"axes":np.array([1.0,1.0,0.0]),"basis_range":0.0}
p = dict(base); p["axes"] = np.array([1.0,1.0,0.5])
print("plant flat-axis growth judge:", A.judge(p, base))
p = dict(base); p["pos"] = np.array([2.0,0,0]); p["pos_range"] = 0.5
print("plant animated+moved judge:", A.judge(p, base))
p = dict(base); p["drawn"] = 0; r = dict(base); r["drawn"] = 0
print("plant both-absent judge:", A.judge(p, r))
p = dict(base); p["drawn"] = 30
print("plant half-drawn static judge:", A.judge(p, base))
print("count_outside", len(syn))
