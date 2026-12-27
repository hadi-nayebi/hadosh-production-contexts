import json, numpy as np
P='/home/hatch/workspace/projects/section-zero-blender/'
def L(lab,d):
    h=json.load(open(P+d+'/%s.json'%lab)); k={n:i for i,n in enumerate(h['keys'])}
    return k, np.memmap(P+d+'/%s.mw.f32'%lab,np.float32,'r',shape=tuple(h['shapes']['mw.f32']))
k3,m3=L('v3','unit4-build/dump'); k5,m5=L('v5','unit4-build/dump-v5')
def steps(m,k,n):
    t=np.asarray(m[:,k[n]][:,[3,7,11]],float); return np.r_[0,np.linalg.norm(np.diff(t,axis=0),axis=1)]
for lab,m,k in (('v3',m3,k3),('v5',m5,k5)):
    s=steps(m,k,'Word | speedboat')
    print(lab,'speedboat word steps f12-20',np.round(s[11:20],4))
    bad=[f for f in range(13,61) if s[f-1]>0.03 and s[f-1]>2*s[f-2] and s[f-1]>2*s[f]]
    print(lab,'REFV5-2 criterion violations f13-60',bad)
for lab,m,k in (('v3',m3,k3),('v5',m5,k5)):
    t=np.asarray(m[707:791,k['B040 | Photograph']][:,[3,7,11]],float)
    print(lab,'photo f708 t',np.round(t[0],3),'range over f708-791',np.round(np.ptp(t,axis=0),5))
for lab,m,k in (('v3',m3,k3),('v5',m5,k5)):
    s=steps(m,k,'Word | speedboat'); a=np.abs(np.diff(s[12:60]))
    print(lab,'max |step change| f13-60 %.4f at f%d'%(a.max(),13+int(a.argmax())+1))
