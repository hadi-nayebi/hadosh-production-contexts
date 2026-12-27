import json, os, re, sys
from collections import Counter
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0,"/tmp/rev-color")
import audit
for label,path in [("u4","unit4-build/dump/dump-v3.json"),("u3","unit3-build/dump/dump-v9.json")]:
    d=json.load(open(os.path.join(PROJ,path)))
    objs=d["objects"]; kinds=Counter(o.get("type") for o in objs)
    owners={"MESH","CURVES","POINTCLOUD"}
    non={"CURVE","SURFACE","META","FONT","ARMATURE","LATTICE","EMPTY","LIGHT","LIGHT_PROBE","CAMERA","SPEAKER","VOLUME"}
    print(label,"objects",len(objs),"kinds",dict(sorted(kinds.items(),key=lambda kv:str(kv[0]))),
          "count_outside",sum(n for k,n in kinds.items() if k not in owners|non))
    print(label,"unrecorded_expected",sum(n for k,n in kinds.items() if k in owners),
          "pass_none_expected",sum(n for k,n in kinds.items() if k in non))
    attrs=Counter(a for o in objs for a in ((o.get("data") or {}).get("attrs") or []))
    print(label,"attr_names",dict(sorted(attrs.items())))
    mats=d["materials"]
    nt=Counter(t for m in mats.values() for t in m["nodes"]["types"])
    print(label,"materials",len(mats),"node_types",dict(sorted(nt.items())))
    print(label,"consumer_nodes",{k:nt[k] for k in ["ShaderNodeAttribute","ShaderNodeVertexColor","GeometryNodeInputNamedAttribute","ShaderNodeTexCoord"]},
          "materials_attributes_key",sum(1 for m in mats.values() if "attributes" in m))
    print(label,"object_colors",Counter(tuple(o["color"]) if isinstance(o.get("color"),list) else o.get("color") for o in objs))
    print(label,"top_keys",sorted(d.keys()))
# whole-text synonym census over u4 dump family
for f in ["dump-v3.json","geom-v3.json","sdna-v3.json","extras-v3.json"]:
    txt=open(os.path.join(PROJ,"unit4-build/dump",f)).read()
    hits={p:len(re.findall(p,txt,re.I)) for p in [r"color_?attribute",r"vertex_?colou?r",r"active_?colou?r",r"render_?colou?r",r"byte_?colou?r",r"float_?colou?r",r"ShaderNodeAttribute",r"ShaderNodeVertexColor",r"NamedAttribute"]}
    print("text",f,hits)
src=open(os.path.join(PROJ,"unit1-inventory/inv_method/dump_build.py")).read()
print("extractor reads",{k:src.count(k) for k in ["color_attributes","active_color","render_color","attributes"]})
for i,l in enumerate(src.splitlines(),1):
    if "attrs" in l and "attributes" in l: print("extractor attrs line",i,l.strip())
# unseen plants
base=dict(owner="P",owner_kind="MESH",attr="Tint",domain="CORNER",data_type="FLOAT_COLOR",active=True,render=True,n_elements=10,cmin=0.0,cmax=1.0,consumer="M")
plants=[("doc type INT16_2D",dict(data_type="INT16_2D"),[("Tint",True,True)]),
("doc type FLOAT4X4",dict(data_type="FLOAT4X4"),[("Tint",True,True)]),
("doc domain LAYER",dict(domain="LAYER"),[("Tint",True,True)]),
("curve domain",dict(domain="CURVE"),[("Tint",True,True)]),
("instance domain",dict(domain="INSTANCE"),[("Tint",True,True)]),
("attr on EMPTY",dict(owner_kind="EMPTY"),[("Tint",True,True)]),
("dot-prefixed name",dict(attr=".Tint"),[(".Tint",True,True)]),
("siblings omitted duplicate unknown",{},None),
("huge n_elements",dict(n_elements=10**9),[("Tint",True,True)]),
("zero n_elements",dict(n_elements=0),[("Tint",True,True)]),
("negative float stats",dict(cmin=-5.0,cmax=-1.0),[("Tint",True,True)]),
("nonsense consumer",dict(consumer="no such material"),[("Tint",True,True)]),
("render not active",dict(active=False,render=True),[("Tint",True,True)]),
("GPENCIL old spelling",dict(owner_kind="GPENCIL",attr=None,consumer=None),None),
("SURFACE absent",dict(owner_kind="SURFACE",attr=None,consumer=None),None)]
for label,over,sib in plants:
    rec=dict(base,**over); print("plant",label,"class",audit.classify(rec),"verdict",audit.judge(rec,sib))
print("claimed types",sorted(audit.DATA_TYPES),"claimed domains",sorted(audit.DOMAINS))
