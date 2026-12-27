"""Word card position differences v3 vs v5 per run (U4-REF-V5-DIFF)."""
import json, numpy as np
P='/home/hatch/workspace/projects/section-zero-blender/'
def L(lab,d):
    h=json.load(open(P+d+'/%s.json'%lab)); k={n:i for i,n in enumerate(h['keys'])}
    return k, np.memmap(P+d+'/%s.mw.f32'%lab,np.float32,'r',shape=tuple(h['shapes']['mw.f32']))
k3,m3=L('v3','unit4-build/dump'); k5,m5=L('v5','unit4-build/dump-v5')
for n,runs in (('Word | speedboat',[(14,60),(61,224),(324,539)]),('Word | houseboat',[(147,591)])):
    a=np.asarray(m3[:,k3[n]][:, [3,7,11]],float); b=np.asarray(m5[:,k5[n]][:, [3,7,11]],float)
    d=np.linalg.norm(a-b,axis=1)
    for s,e in runs:
        seg=d[s-1:e]; print('%s f%d-%d max %.4f u at f%d mean %.4f u'%(n,s,e,seg.max(),s+int(seg.argmax()),seg.mean()))
    sb=np.linalg.norm(np.diff(b,axis=0),axis=1); sa=np.linalg.norm(np.diff(a,axis=0),axis=1)
    print('%s max step v3 %.4f at f%d | v5 %.4f at f%d'%(n,sa.max(),int(sa.argmax())+2,sb.max(),int(sb.argmax())+2))
print('WORDS OK')
