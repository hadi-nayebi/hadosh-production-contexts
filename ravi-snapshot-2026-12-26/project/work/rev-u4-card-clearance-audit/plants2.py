import json, os, sys
import numpy as np
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0,os.path.join(PROJ,"unit3-build")); sys.path.insert(0,os.path.join(PROJ,"kit"))
import gate_u3_gen as G
meta=json.load(open(os.path.join(PROJ,"unit4-build/dump/v3.json")))
m,mw,pres,col,ch=G.load_dump(os.path.join(PROJ,"unit4-build/dump"),"v3")
d=G.Dump(m,mw,pres,col,ch)
blend=os.path.join(PROJ,"unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend")
bb=G.bboxes_from_blends([blend],["Rim","Rim | slip"])
print("bare Rim bbox",bb.get("Rim"),"slip bbox",bb.get("Rim | slip"))
for n in ("Rim","Rim | slip"):
    org=d.origins(n); print(n,"origin f1",org[0],"f1000",org[999],"f1962",org[-1],
          "max move",float(np.abs(org-org[0]).max()))
boats=sorted({k.split("| ")[1] for k in meta["keys"] if k.startswith("Head | ")})
for b in boats:
    a=mw[:,d.idx["Rim | "+b]]; g=mw[:,d.idx["Glaze | "+b]]
    print(b,"Glaze-vs-Rim world matrix max diff %.2e"%float(np.abs(a-g).max()))
# clear plates pres
cp=[k for k in meta["keys"] if k.startswith("Clear plate")]
print("clear plates",len(cp),"pres max",max(float(pres[:,d.idx[k]].max()) for k in cp))
