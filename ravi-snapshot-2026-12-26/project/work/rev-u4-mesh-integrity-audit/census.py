import csv, json, os, sys
from collections import Counter, defaultdict
P=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(P,"work/u4-mesh-integrity-audit"))
import audit
dump=json.load(open(f"{P}/unit4-build/dump/dump-v3.json")); geom=json.load(open(f"{P}/unit4-build/dump/geom-v3.json")); sdna=json.load(open(f"{P}/unit4-build/dump/sdna-v3.json"))
kinds=Counter((o.get("data") or {}).get("kind") for o in dump["objects"])
print("kinds",dict(kinds),"count_outside",sum(n for k,n in kinds.items() if k not in audit.KINDS))
rows=list(csv.DictReader(open(f"{P}/work/u4-mesh-integrity-audit/meshes.csv")))
print("csv_rows",len(rows),"verdicts",dict(Counter(r["verdict"] for r in rows)),"shared",sum(int(r["shared"]) for r in rows),"flat",sum(int(r["flat"]) for r in rows),"shape_keys",sum(int(r["shape_keys"]) for r in rows),"never_drawn",sum(1 for r in rows if int(r["drawn_refs"])==0),"drawn_gt_refs",sum(1 for r in rows if int(r["drawn_refs"])>int(r["refs"])),"verts_lt_3",sum(1 for r in rows if int(r["verts"])<3),"attrs",dict(Counter(r["attrs"] for r in rows)))
# independent distinct mesh census + geom totpoly + shared geom agreement + drawn coverage
inv={r["object"]:int(r["drawn"]) for r in csv.DictReader(open(f"{P}/work/u4-drawn-inventory-audit/inventory.csv"))}
mesh_objs=[o for o in dump["objects"] if (o.get("data") or {}).get("kind")=="MESH"]
print("mesh_objects",len(mesh_objs),"distinct",len({o['data']['name'] for o in mesh_objs}),"counts_meshes",dump["counts"]["meshes"],"missing_drawn",sum(1 for o in mesh_objs if o["name"] not in inv))
print("geom_keys_sample",sorted(geom["meshes"][mesh_objs[0]["name"]].keys()))
print("geom_totpoly_present",sum(1 for o in mesh_objs if "totpoly" in geom["meshes"][o["name"]]),"geom_totpoly_agree",sum(1 for o in mesh_objs if geom["meshes"][o["name"]].get("totpoly")==o["data"]["faces"]))
by=defaultdict(list)
for o in mesh_objs: by[o["data"]["name"]].append(o)
shared={n:os_ for n,os_ in by.items() if len(os_)>1}
print("shared_names",len(shared),"shared_geom_base_disagree",sum(1 for n,os_ in shared.items() if len({json.dumps(geom['meshes'][o['name']]['base'],sort_keys=True) for o in os_})>1),"shared_attrs_disagree",sum(1 for n,os_ in shared.items() if len({tuple(o['data'].get('attrs') or ()) for o in os_})>1),"shared_shapekeys_disagree",sum(1 for n,os_ in shared.items() if len({bool(geom['meshes'][o['name']].get('shape_keys')) for o in os_})>1))
print("bbox_unrecorded_u4",sum(1 for o in mesh_objs if geom["meshes"][o["name"]].get("base") is None))
# unseen plants
base=dict(kind="MESH",name="Plant",verts=56,faces=30,users=1,refs=1,drawn_refs=1,bbox_min=[-0.125,-0.085,-0.01],bbox_max=[0.125,0.085,0.01],dims=[0.25,0.17,0.02])
for label,over in [("trailing-space kind",dict(kind="MESH ")),("joined kind",dict(kind="MESH_DATA")),("hyphen kind",dict(kind="MESH-DATA")),("drawn>refs",dict(drawn_refs=5)),("verts2 faces10",dict(verts=2,faces=10)),("whitespace name",dict(name=" ")),("bbox none u4-shape",dict(bbox_min=None,bbox_max=None,dims=None)),("users0 refs0",dict(users=0,refs=0,drawn_refs=0)),("huge verts",dict(verts=10**9))]:
    rec=dict(base,**over); print("plant",label,"class",audit.classify(rec),"verdict",audit.judge(rec))
for label,over in [("list kind",dict(kind=["MESH"])),("dict kind",dict(kind={"k":1}))]:
    rec=dict(base,**over)
    try: print("plant",label,"verdict",audit.judge(rec))
    except Exception as e: print("plant",label,"RAISES",type(e).__name__,e)
