import sys;sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/review');from fr import *
import numpy as np, json
acc=[('U5-03 SIZE badge',137,(118,150)),('U5-20 galleon history',639,(622,650)),('U5-21 cutter+speedboat speed',661,(645,672)),
('U5-27 hearth/heart glow is.',1031,(1012,1050)),('U5-45 Boatness',2447,(2430,2460)),('U5-46 ness',2500,(2485,2512)),
('U5-47 kind',2554,(2540,2566)),('U5-47b kindness',2580,(2566,2592)),('U5-48 dark',2608,(2594,2620)),('U5-48b darkness',2629,(2616,2641)),('U5-49 boat',2662,(2640,2675))]
res=[]
for name,wf,(a,b) in acc:
    n=b-a+1
    V=v1(o2n(a),n).astype(np.int16); C=c16(a,n).astype(np.int16)
    np.save('win_%d.npy'%wf, V.astype(np.uint8)); np.save('winc_%d.npy'%wf, C.astype(np.uint8))
    d=np.abs(V-C).max(-1); m=(d>25).any(0)
    ys,xs=np.where(m)
    if len(xs)==0: res.append({'name':name,'note':'no diff'});print(name,'nodiff');continue
    bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    cv=[float(np.abs(V[i]-V[0]).max(-1)[m].mean()) for i in range(n)]
    cc=[float(np.abs(C[i]-C[0]).max(-1)[m].mean()) for i in range(n)]
    pk=int(np.argmax(cv)); reach=next(i for i in range(n) if cv[i]>=0.95*cv[pk])
    pkc=int(np.argmax(cc)); reachc=next(i for i in range(n) if cc[i]>=0.95*cc[pkc])
    r={'name':name,'word_orig':wf,'word_out':o2n(wf),'bbox':bbox,'mask_px':int(m.sum()),
      'v1_reach95_out':o2n(a)+reach,'v1_offset_vs_word':reach-(wf-a),
      'c16_reach95_orig':a+reachc,'c16_offset_vs_word':reachc-(wf-a),
      'curve_v1':[round(x,1) for x in cv],'curve_c16':[round(x,1) for x in cc]}
    res.append(r); print(name,'v1 off',r['v1_offset_vs_word'],'c16 off',r['c16_offset_vs_word'],bbox,int(m.sum()),flush=True)
json.dump(res,open('pic_timing.json','w'),indent=1)
