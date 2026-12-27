import csv, json, re, sys, os
from collections import Counter
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
rows=list(csv.DictReader(open(f"{PROJ}/work/u4-camera-framing-audit/objects.csv")))
meta=json.load(open(f"{PROJ}/unit4-build/dump/v3.json"))
print("types in dump:", Counter(meta["types"].values()))
print("csv status:", Counter(r["status"] for r in rows))
print("csv type x status:", Counter((r["type"],r["status"]) for r in rows))
print("dup objects:", [k for k,c in Counter(r["object"] for r in rows).items() if c>1])
# near-miss names for summary groups: objects containing group words but not matched
groups=[("Rim",r"^Rim \| "),("Head",r"^Head \| "),("Map pin",r"^Map pin \| "),("Glaze",r"^Glaze \| "),
("grid/axis",r"(?i)grid|axis|spindle|principal measure|pivot"),("B037Parallel",r"^B037 \| Parallel"),
("Shutter",r"^Shutter"),("register",r"^B045|register|Indicator"),("photo",r"^B040|viewfinder|Photo"),
("leader",r"(?i)leader|tether|thread"),("arrow",r"(?i)arrow"),("Tag",r"^Tag \| "),("Model/Fleet",r"^(Model|Fleet) \| ")]
for name,pat in groups:
    sel=[r for r in rows if re.search(pat,r["object"])]
    print(name, Counter(r["status"] for r in sel), [r["object"] for r in sel if r["status"]!="judged"][:8])
# B037 / B040 / B045 / B036 prefixes all statuses
for p in ("B036","B037","B040","B045","B048","Fleet","Model","Leader","Thread","Arrow"):
    sel=[r for r in rows if p.lower() in r["object"].lower()]
    print("contains",p,len(sel),Counter(r["status"] for r in sel))
# judged rows with no worst margin (all partial/behind?) and judged_frames 0
j=[r for r in rows if r["status"]=="judged"]
print("judged no worst margin:",sum(1 for r in j if not r["worst_margin_px"]),
      "judged_frames=0:",sum(1 for r in j if r["judged_frames"]=="0"))
print("judged ever out/tight/partial/behind:",
      sum(1 for r in j if r["out_frames"]),sum(1 for r in j if r["tight_frames"]),
      sum(1 for r in j if r["partial_frames"]),sum(1 for r in j if r["behind_frames"]))
# tight boundary sanity from csv: tight-only worst margins all >=0?
print("tight-only min worst:",min(float(r["worst_margin_px"]) for r in j if r["tight_frames"] and not r["out_frames"]))
# FONT prefixes
fonts=[r for r in rows if r["status"].startswith("unjudged-font")]
print("FONT prefixes:",Counter(r["object"].split(" | ")[0] for r in fonts))
# EMPTY rigs: any with geometry-bearing children claim? just prefixes
rigs=[r for r in rows if r["status"]=="unjudged-rig"]
print("rig prefixes:",Counter(r["object"].split(" | ")[0] for r in rigs).most_common(15))
