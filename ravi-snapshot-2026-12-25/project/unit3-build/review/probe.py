import sys,os,copy,json,math
import numpy as np
P=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0,P+"/unit3-build"); sys.path.insert(0,P+"/kit")
from check_label_inframe import check_label_inframe, load_dump
import spec_eval
u2=load_dump(P+"/unit2-build/dump","gen")
keys=u2["keys"]; cam=np.asarray(u2["mw"][:,keys.index(u2["camera_key_exact"])],float)
ch=np.asarray(u2["ch"],float); chan={c:i for i,c in enumerate(u2["channels"])}
lens=ch[:,chan["camera|lens"]]; sens=ch[:,chan["camera|sensor_width"]]
print("lens range",lens.min(),lens.max(),"sensor",sens.min(),sens.max())
# camera motion range
pos=cam[:,:,3]; print("cam pos moves", np.linalg.norm(pos-pos[0],axis=1).max())
# 1 projection equality on frames where camera moves; points = label positions
names=["Ink | canoe.002","Ink | yacht","Ink | c. 1600"]
maxd=0
for f in range(0,2748,7):
    M=np.vstack([cam[f],[0,0,0,1]])
    for n in names:
        p=np.asarray(u2["mw"][f,keys.index(n)][:,3],float)
        a=spec_eval.project(M,p,lens=lens[f],sensor=sens[f])
        rel=np.linalg.inv(cam[f][:, :3])@(p-cam[f][:,3]); d=-rel[2]
        fp=lens[f]/sens[f]*1280
        b=np.array([640+fp*rel[0]/d,360-fp*rel[1]/d])
        if a is not None: maxd=max(maxd,np.abs(a-b).max())
print("projection max diff px vs spec_eval.project:",maxd)
base={"margin_px":8,"max_face_angle_deg":5,"max_roll_deg":10,"location_tol_u":0.002,"label_count":3,
 "labels":[{"object":"Ink | canoe.002","half_extents":[1.2,0.5],"face_camera":False,"subject_frames":[1519,2748],"fixed_frames":[2000,2748]},
 {"object":"Ink | yacht","half_extents":[1.2,0.5],"face_camera":False,"subject_frames":[78,436]},
 {"object":"Ink | c. 1600","half_extents":[1.2,0.5],"face_camera":False,"subject_frames":[1755,2748]}]}
ok,pr,st=check_label_inframe(base,u2); print("ref",ok,{k:(v["worst_margin_px"],v["worst_margin_frame"],v["frames_checked"]) for k,v in st.items()})
for m in (36,64,100,150):
    t=copy.deepcopy(base); t["margin_px"]=m; ok,pr,_=check_label_inframe(t,u2); print("margin",m,ok,pr[:3])
for s in (2,4,8):
    t=copy.deepcopy(base)
    for r in t["labels"]: r["half_extents"]=[1.2*s,0.5*s]
    ok,pr,_=check_label_inframe(t,u2); print("extents x",s,ok,pr[:3])
# scale & presence info
for n in names:
    j=keys.index(n); m=np.asarray(u2["mw"][:,j],float); p=np.asarray(u2["pres"][:,j])
    sc=np.linalg.norm(m[:,:,0],axis=1); fr=np.where(p==1)[0]
    print(n,"present",fr.min()+1 if len(fr) else None,fr.max()+1 if len(fr) else None,len(fr),"scale range on present",sc[fr].min(),sc[fr].max())
