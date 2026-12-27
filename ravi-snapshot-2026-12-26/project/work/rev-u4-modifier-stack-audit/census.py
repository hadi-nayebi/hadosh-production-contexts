import csv, json, math, os, sys
from collections import Counter
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ,"work/u4-modifier-stack-audit"))
import audit
rows=list(csv.DictReader(open(os.path.join(PROJ,"work/u4-modifier-stack-audit/modifiers.csv"))))
print("csv_rows",len(rows))
print("verdicts",dict(Counter(r["verdict"] for r in rows)))
print("types",dict(Counter(r["type"] for r in rows)),"modes",dict(Counter(r["mode"] for r in rows)),"flags_field",dict(Counter(r["flag"] for r in rows)))
print("names",dict(Counter(r["name"] for r in rows)))
print("agree",Counter(r["agree"] for r in rows),"animated",Counter(r["animated"] for r in rows))
objs={}
for r in rows: objs.setdefault(r["object"],[]).append(r)
print("objects",len(objs),"stacks",Counter(tuple(x["type"] for x in sorted(v,key=lambda z:int(z["index"]))) for v in objs.values()))
print("never_objects",sum(1 for v in objs.values() if int(v[0]["drawn"])==0),"drawn_objects",sum(1 for v in objs.values() if int(v[0]["drawn"])>0))
bev=[r for r in rows if r["type"]=="BEVEL"]; wn=[r for r in rows if r["type"]=="WEIGHTED_NORMAL"]
print("bevel_value_distinct",len({r["value"] for r in bev}),"res",Counter(r["res"] for r in bev),"profile",Counter(r["profile"] for r in bev),"spread",Counter(r["spread"] for r in bev),"angle_distinct",len({r["bevel_angle"] for r in bev}))
print("wn",Counter(r["wn_mode"] for r in wn),Counter(r["wn_flag"] for r in wn),Counter(r["weight"] for r in wn),Counter(r["thresh"] for r in wn))
print("defgrp_nonempty",sum(bool(r["defgrp"]) for r in rows),"node_group",sum(bool(r["node_group"]) for r in rows),"target",sum(bool(r["target"]) for r in rows))
# dump universe vs csv identity
dump=json.load(open(os.path.join(PROJ,"unit4-build/dump/dump-v3.json")))
dmods=[(o["name"],i,m[0],m[1]) for o in dump["objects"] for i,m in enumerate(o["modifiers"])]
cmods=[(r["object"],int(r["index"]),r["type"],r["name"]) for r in rows]
print("dump_objects",len(dump["objects"]),"dump_modifiers",len(dmods),"identity_match",sorted(dmods)==sorted(cmods))
print("dump_types_outside_known",sum(1 for _,_,t,_ in dmods if t not in audit.KNOWN),"known_set_size",len(audit.KNOWN))
# raw SDNA universe vs dump
raw=audit.sdna_modifiers("unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend","unit4-build/dump")
rawm={k:v for k,v in raw.items() if v}
print("raw_objects_total",len(raw),"raw_modifier_objects",len(rawm),"raw_modifiers",sum(len(v) for v in rawm.values()),
      "raw_vs_dump_set_equal",set(rawm)=={o["name"] for o in dump["objects"] if o["modifiers"]})
# nonfinite mw frames among modifier objects (drawn basis hides them?)
import numpy as np
meta=json.load(open(os.path.join(PROJ,"unit4-build/dump/v3.json"))); nf,nk=meta["shapes"]["pres.u8"]
pres=np.memmap(os.path.join(PROJ,"unit4-build/dump/v3.pres.u8"),dtype=np.uint8,mode="r").reshape(nf,nk)
mw=np.memmap(os.path.join(PROJ,"unit4-build/dump/v3.mw.f32"),dtype="<f4",mode="r").reshape(nf,nk,3,4)
keys=meta["keys"]; modset=set(objs)
nf_rows=0; nf_pres=0
for i,k in enumerate(keys):
    if k in modset:
        bad=~np.isfinite(mw[:,i]).all(axis=(1,2))
        nf_rows+=int(bad.sum()); nf_pres+=int((bad&(pres[:,i]>0)).sum())
print("modifier_object_nonfinite_mw_frames",nf_rows,"of_which_pres",nf_pres)
# reviewer plants builder did not contain
def P(label,rec): print("plant",label,"class",audit.classify(rec),"verdict",audit.judge(rec),"flags",audit.flags(rec))
P("titlecase Bevel",audit.base(type="Bevel"))
P("trailing-space BEVEL",audit.base(type="BEVEL "))
P("hyphen WEIGHTED-NORMAL",audit.base(type="WEIGHTED-NORMAL",name="Surface normals",index=1,weight=50,thresh=0.01))
P("joined WEIGHTEDNORMAL",audit.base(type="WEIGHTEDNORMAL",name="Surface normals",index=1,weight=50,thresh=0.01))
P("name diverge",audit.base(name="Roundover.001"))
P("animated flag",audit.base(animated=True))
P("node_group ref",audit.base(node_group="GN"))
P("editmode off mode3",audit.base(mode=3))
P("unknown mode bit mode23",audit.base(mode=23))
P("weight negative",audit.base(type="WEIGHTED_NORMAL",name="Surface normals",index=1,weight=-5,thresh=0.01))
P("weight huge",audit.base(type="WEIGHTED_NORMAL",name="Surface normals",index=1,weight=100000,thresh=99.0))
P("missing profile/angle/spread",{k:v for k,v in audit.base().items()})
r=audit.base(); del r["value"]; P("missing value",r)
P("drawn negative",audit.base(drawn=-1))
P("mode float",audit.base(mode=7.0))
