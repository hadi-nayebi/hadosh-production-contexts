import json, os, re, sys
import numpy as np
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ,"work/u4-occlusion-audit"))
import audit as A
meta,mw,pres,col,ch=A.load_dump(os.path.join(PROJ,"unit4-build/dump"),"v3")
keys,types=meta["keys"],meta["types"]
cam_inv,lens,sensor=A.camera(meta,mw,ch)
drawn=A.drawn_mask(mw,pres,col)
geom=json.load(open(os.path.join(PROJ,"unit4-build/dump/geom-v3.json")))
def bbox(k):
    g=geom["meshes"].get(re.sub(r"#\d+$","",k))
    return (g["evaluated"]["bbox_min"],g["evaluated"]["bbox_max"]) if g else None
roles={k:A.classify(k,types[k])[0] for k in keys}
targets=[k for k in keys if roles[k].startswith("target") and drawn[:,keys.index(k)].any()]
occs=[k for k in keys if roles[k].startswith("occluder") and drawn[:,keys.index(k)].any()]
extra=["History | Depth notch","History | Depth notch.001","History | Depth notch.002",
       "Models | body","Models | panel"]
def trect_of(t):
    if roles[t] in ("target-card","target-leader"):
        return A.rects_depths(bbox(t),mw[:,keys.index(t)],np.arange(len(drawn)),cam_inv,lens,sensor)
    px,dep=A.origin_px(mw[:,keys.index(t)],np.arange(len(drawn)),cam_inv,lens,sensor)
    rect=np.stack([px[:,0],px[:,1],px[:,0]+1e-6,px[:,1]+1e-6],axis=1)
    return rect,dep,dep>A.DEPTH_MIN,None
# 1) extra unjudged mesh occluders vs all targets
for o in extra:
    if not bbox(o): print("extra no bbox",o); continue
    orect,odep,ofront,opx=A.rects_depths(bbox(o),mw[:,keys.index(o)],np.arange(len(drawn)),cam_inv,lens,sensor)
    tot=[]
    for t in targets:
        tr,td,tf,_=trect_of(t)
        rows,ref=A.episodes_for(t,roles[t],tr,td,tf,drawn[:,keys.index(t)],o,"extra",orect,odep,ofront,drawn[:,keys.index(o)],1,opx)
        tot+=rows
    print("extra occluder",o,"drawn",int(drawn[:,keys.index(o)].sum()),"episodes",len(tot),
          [(r['target'],r['first'],r['last'],r['max_cover'],r['verdict']) for r in tot])
# 2) mean-depth masking: overlap+hull cover>=0.25 sustained>=30 where occluder MIN corner depth < target mean <= occluder mean
def corner_depths(k):
    lo,hi=[np.array(v,float) for v in bbox(k)]
    corners=np.array([[x,y,z] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])
    m=np.asarray(mw[:,keys.index(k)],float)
    world=np.einsum("cj,fij->fci",corners,m[:,:,:3])+m[:,None,:,3]
    rel=np.einsum("fij,fcj->fci",cam_inv[:,:3,:3],world)+cam_inv[:,None,:3,3]
    return -rel[...,2]
masked=[]
for o in occs:
    orect,odep,ofront,opx=A.rects_depths(bbox(o),mw[:,keys.index(o)],np.arange(len(drawn)),cam_inv,lens,sensor)
    omin=corner_depths(o).min(1)
    for t in targets:
        tr,td,tf,_=trect_of(t)
        both=drawn[:,keys.index(t)]&drawn[:,keys.index(o)]&tf&ofront
        cand=both&(omin<td)&(odep>=td)
        if not cand.any(): continue
        # judge those frames with depth forced nearer: cover from hull
        rows,_=A.episodes_for(t,roles[t],tr,td,tf,drawn[:,keys.index(t)],o,roles[o],orect,
                              np.where(cand,td-1,odep),ofront,drawn[:,keys.index(o)],1,opx)
        # keep only episodes overlapping cand frames with cover>=.25
        for r in rows:
            if r['max_cover']>=0.25 and cand[r['first']-1:r['last']].any():
                masked.append((t,o,r['first'],r['last'],r['frames'],r['max_cover']))
print("mean-depth masked cover>=0.25 episodes",len(masked))
for m in masked[:20]: print(" masked",m)
# 3) front-mask exclusions while drawn
for role in ("target-card","target-leader","occluder-boat","occluder-grid"):
    tot=0
    for k in [x for x in keys if roles[x]==role]:
        if not bbox(k): continue
        _,_,front,_=A.rects_depths(bbox(k),mw[:,keys.index(k)],np.arange(len(drawn)),cam_inv,lens,sensor)
        tot+=int((drawn[:,keys.index(k)]&~front).sum())
    print("drawn-but-not-front frames",role,tot)
# 4) pairs arithmetic
print("targets drawn",len(targets),"occluders drawn",len(occs),"product",len(targets)*len(occs))
