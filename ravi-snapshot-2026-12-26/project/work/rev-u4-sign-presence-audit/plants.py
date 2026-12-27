import importlib.util, json, os, re
import numpy as np
spec=importlib.util.spec_from_file_location("audit", os.path.join(os.path.dirname(os.path.abspath(__file__)),"audit.py"))
A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
meta,mw,pres,col=A.load_dump(os.path.join(A.PROJ,"unit4-build/dump"),"v3")
keys=meta["keys"]; members,near=A.classify(keys)
# census: any key carrying sign/language/model tokens, any separator/case
broad=[k for k in keys if re.search(r"sign|language|model",k,re.I)]
outside=[k for k in broad if k not in members and k not in near]
print("census keys",len(keys),"broad",len(broad),"members",len(members),"near",len(near),"count_outside",len(outside),outside)
# plane neighbours over ALL frames (builder checked frame 0 only)
pos=np.asarray(mw[:,:,:,3],dtype=np.float64)
inbox=(np.abs(pos[:,:,1]-4.22)<0.3)&(np.abs(pos[:,:,0])<2.5)&(pos[:,:,2]>0.3)
ever=[keys[i] for i in range(len(keys)) if inbox[:,i].any() and keys[i] not in members]
print("plane-ever non-members",len(ever))
for k in ever: print(" plane-ever",k,"frames",int(inbox[:,keys.index(k)].sum()),"named",k in A.NEAR_WHY)
# unseen spelling plants through classify
plants=["Models|body","Models  | body","MODELS | BODY","Sign | panel","B007 | Language Models","B007 | LANGUAGE MODELS.001","Models_body","LANGUAGE_MODELS sign"]
for p in plants:
    m,n=A.classify([p])
    print("plant",repr(p),"member" if m else ("near-miss named" if p in A.NEAR_WHY else "near-miss UNNAMED-WHY (run_u4 rc=1)"))
# NaN plants through member_stats+judge
_,ref,refm=A.reference(); name="Models | body"; kpos,kbasis=ref[name]
for label,mut in [("nan-alpha",lambda mw,col:(mw.__setitem__((slice(None),0,3),np.nan))),
                  ("nan-pos",lambda mw,col: mw.__setitem__((slice(None),0,3),np.nan))]:
    mw2=np.zeros((10,1,3,4)); pres2=np.ones((10,1),dtype=np.uint8); col2=np.ones((10,1,4))
    mw2[:,0,0,0],mw2[:,0,1,1],mw2[:,0,2,2]=kbasis; mw2[:,0,:,3]=kpos
    if label=="nan-alpha": col2[:,0,3]=np.nan
    else: mw2[:,0,0,3]=np.nan
    s=A.member_stats(name,[name],mw2,pres2,col2)
    print("plant",label,"verdict",A.judge(s,ref),"alpha_min",s["alpha_min"],"pos_range",s["pos_range"])
# live nonfinite check on sign members
for n in members:
    s=A.member_stats(n,keys,mw,pres,col)
    print("live",n,"drawn",s["drawn"],"nonfinite",s["nonfinite"])
