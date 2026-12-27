import json, numpy as np, os
P="/home/hatch/workspace/projects/section-zero-blender"
def load(label,dir_):
 m=json.load(open(f"{P}/{dir_}/{label}.json")); K=m['keys']; nf=m['n_frames']
 mw=np.memmap(f"{P}/{dir_}/{label}.mw.f32",dtype='<f4',mode='r').reshape(nf,len(K),12)
 pres=np.memmap(f"{P}/{dir_}/{label}.pres.u8",dtype='u1',mode='r').reshape(nf,len(K))
 col=np.memmap(f"{P}/{dir_}/{label}.col.f32",dtype='<f4',mode='r').reshape(nf,len(K),4)
 return m,K,mw,pres,col
m,K,mw,pres,col=load('gen','unit4-build/dump-gen-c01')
idx={k:i for i,k in enumerate(K)}
def ranges(name,lim=680):
 if name not in idx: return "ABSENT"
 f=np.where(pres[:lim,idx[name]]>0)[0]+1
 if len(f)==0: return "never"
 br=np.split(f,np.where(np.diff(f)>1)[0]+1)
 return ",".join(f"{b[0]}-{b[-1]}" if len(b)>1 else str(b[0]) for b in br)
def scale(name):
 a=np.array(mw[:,idx[name],:9]).reshape(-1,3,3); return np.linalg.norm(a,axis=2) # rows?
# mw layout check via camera origin cols 9-11 presumably
for pat in ["B023","Leader","Copper","Focus ring","Spindle","SPEED","Sign","LANGUAGE","Tablet","tablet","CRT","Speed grid","Origin grid","Right angle"]:
 names=[k for k in K if pat.lower() in k.lower()]
 print(pat, len(names))
 for n in names[:25]: print(" ",n,ranges(n))
# sign members: search
print("sign-like",[k for k in K if 'sign' in k.lower() or 'language' in k.lower()])
# growth apex: Rim/Word cards with scale rise in 1-680
print("\nGROWTH Rim/Word entrances (scale 0.1->0.95, apex z frame vs full frame)")
for n in K:
 if not (n.startswith("Rim |") or n.startswith("Word |")): continue
 s=scale(n)[:,0]; z=np.array(mw[:,idx[n],11]); pr=pres[:,idx[n]]>0
 # entrances: pres start
 starts=[f for f in range(680) if pr[f] and (f==0 or not pr[f-1])]
 for st in starts:
  seg=s[st:st+60]
  if len(seg)==0 or seg.max()<0.5: continue
  full=st+int(np.argmax(seg>=0.95*seg.max())) if (seg>=0.95*seg.max()).any() else -1
  apex=st+int(np.argmax(z[st:st+40]))
  print(n,f"start{st+1} s0={s[st]:.3f} full_f{full+1} apexz_f{apex+1} zrange={z[st:st+40].max()-z[st]:.3f} bounce_min_after_full={s[full:full+25].min() if full>=0 else 0:.3f} smax={seg.max():.3f}")
# arrowheads scale
print("\nHEADS")
for n in K:
 if 'head' in n.lower() and ('|' in n):
  s=scale(n); print(n,ranges(n),"scale_med_drawn",np.round(np.median(s[pres[:680,idx[n]]>0],axis=0),4) if (pres[:680,idx[n]]>0).any() else None)
# tablets colour vs focus: sample houseboat/speedboat tablet col alpha/rgb at frames
print("\nTABLET col f1,100,200,300,450,600")
for n in K:
 if 'tablet' in n.lower():
  print(n,ranges(n),[tuple(np.round(col[f-1,idx[n]],3)) for f in (1,100,200,300,450,600)])
# v3 comparison origins for G11 pairs
m3,K3,mw3,pres3,col3=load('v3','unit4-build/dump-gen-c01')
idx3={k:i for i,k in enumerate(K3)}
print("\nG11 origins GEN vs V3 (world xyz) f154,215,293,581,602,613")
for n in ["Rim | houseboat","Head | trireme","Head | carrack","Head | galleon","Rim | speedboat","Map pin | yacht","Map pin | galleon"]:
 for lab,mm,ii in [('gen',mw,idx),('v3',mw3,idx3)]:
  if n in ii: print(n,lab,{f:tuple(np.round(mm[f-1,ii[n],9:12],3)) for f in (154,215,293,581,602,613)})
  else: print(n,lab,"ABSENT",[k for k in (K if lab=='gen' else K3) if n.split('|')[1].strip() in k][:5])
