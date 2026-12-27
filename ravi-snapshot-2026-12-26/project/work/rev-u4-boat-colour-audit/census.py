import json, os, re, sys, csv
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ,"work/u4-boat-colour-audit"))
import audit as A
dump=json.load(open(os.path.join(PROJ,"unit4-build/dump/dump-v3.json")))
meta=json.load(open(os.path.join(PROJ,"unit4-build/dump/v3.json")))
mats,objs=dump["materials"],dump["objects"]
print("materials",len(mats),"objects",len(objs))
# boat-object materials recount
bom=set(); boat_objs=[]
for o in objs:
    if A.BOAT_WORD.search(o["name"]):
        boat_objs.append(o["name"])
        for m in o.get("materials") or []: bom.add(m)
print("boat-word objects",len(boat_objs),"boat-object materials",len(bom))
# names with map/fleet/boat-ish tokens outside anchored patterns
pat=re.compile(r"map|fleet|boat|canoe|cutter|house|speed|yacht|galleon|kayak|trireme|longship|carrack|coracle|runabout|hovercraft",re.I)
outside=[n for n in sorted(mats) if pat.search(n) and not A.MAP_PAT.match(n) and not A.FLEET_PAT.match(n)]
print("map/fleet/boat-token materials outside anchored patterns count_outside",len(outside))
for n in outside: print(" OUTSIDE",n,"users",[o["name"] for o in objs if n in (o.get("materials") or [])][:4])
# suffix/plural variants in live names
for label,rx in [("plural boat",re.compile(r"\b("+"|".join(A.BOATS)+r")s\b",re.I)),
                 (".001 suffix",re.compile(r"\.\d+$")),("#2 suffix",re.compile(r"#\d+$")),
                 ("underscore boat",re.compile(r"_("+"|".join(A.BOATS)+r")\b",re.I))]:
    hits=[n for n in sorted(mats) if rx.search(n)]
    print(label,len(hits),hits[:6])
# fleet Body channels present? name hex vs channel existence
chans=meta["channels"]
for n in sorted(mats):
    if A.FLEET_PAT.match(n):
        c='look|mat|%s|nodes["Body"].inputs[0].default_value|0'%n
        print("FLEET",n,"body_channel",c in chans,"users",[o["name"] for o in objs if n in (o.get("materials") or [])])
# tablet colours live
rows=list(csv.DictReader(open(os.path.join(PROJ,"work/u4-boat-colour-audit/materials.csv"))))
for r in rows:
    if r["role"]=="tablet": print("TABLETROW",r["material"],r["states"],r["colours"],"drawn",r["drawn_span"])
for r in rows:
    if r["category"]=="boat-map" and r["boat"] in ("houseboat","speedboat","cutter") and r["role"]=="edge":
        print("EDGE",r["material"],r["states"],"drawn",r["drawn_span"])
# glow rows
for r in rows:
    if "glow" in r["material"]: print("GLOW",r["material"],r["states"],r["colours"],r["reasons"])
