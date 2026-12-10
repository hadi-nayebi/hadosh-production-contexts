import cv2,numpy as np,json
from functools import lru_cache
O=np.array([687.95,489.2])
@lru_cache(maxsize=64)
def C(n): return cv2.imread('cutpng/%05d.png'%n).astype(np.float32)
def samp(img,a,b,n=60):
    t=np.linspace(0,1,n); pts=a[None]+(b-a)[None]*t[:,None]
    xs=np.round(pts[:,0]).astype(int); ys=np.round(pts[:,1]).astype(int)
    return img[ys,xs]
def lineprof(a,b,pre,post,frames,n=60):
    a=np.array(a,float);b=np.array(b,float)
    P=samp(C(pre),a,b,n);Q=samp(C(post),a,b,n);D=Q-P;dd=(D*D).sum(1);ok=dd>400
    out=[]
    for f in frames:
        r=((samp(C(f),a,b,n)-P)*D).sum(1)/np.maximum(dd,1)
        r=r[ok]
        # extent: fraction of samples from start with r>0.5 (contiguous allowing 2 gaps)
        e=0;gap=0
        for i,x in enumerate(r):
            if x>0.5: e=i+1;gap=0
            else:
                gap+=1
                if gap>3: break
        out.append([f,round(e/len(r),3),round(float(np.median(r)),3)])
    return out
def regalpha(box,pre,post,frames):
    x,y,w,h=box
    P=C(pre)[y:y+h,x:x+w].ravel();Q=C(post)[y:y+h,x:x+w].ravel();D=Q-P;dd=float(D@D)
    return [[f,round(float((C(f)[y:y+h,x:x+w].ravel()-P)@D/max(dd,1)),3)] for f in frames]
R={}
pins={'canoe': [507, 397], 'kayak': [456, 396], 'galleon': [907, 358], 'yacht': [937, 537], 'runabout': [459, 532], 'coracle': [408, 331], 'longship': [731, 336], 'carrack': [877, 305], 'trireme': [806, 316], 'speedboat': [761, 567], 'houseboat': [782, 569], 'hovercraft': [918, 596]}
R['pins']=pins
def towards(p,d=14): p=np.array(p,float);u=(p-O)/np.linalg.norm(p-O); return O+u*d
# A. old elements fade: galleon hull/sails region, yacht hull, kayak boat body
R['old_galleon']=regalpha((880,250,70,60),5811,5845,range(5811,5846))
R['old_yacht']=regalpha((860,470,60,25),5811,5845,range(5811,5846))
R['old_kayak']=regalpha((290,410,50,14),5811,5845,range(5811,5846))
R['labels_A']=regalpha((294,262,230,52),5811,5816,range(5809,5820))
R['labels_size']=regalpha((1065,446,85,43),5811,5816,range(5809,5820))
R['labels_recent']=regalpha((290,548,309,53),5811,5816,range(5809,5820))
# C. capsules
cap=lambda k,pre,post,fr: lineprof(towards(pins[k],6),towards(pins[k],np.linalg.norm(np.array(pins[k])-O)+4),pre,post,fr)
R['cap_canoe1']=cap('canoe',5910,5990,range(5910,5932))
R['cap_kayak1']=cap('kayak',5928,5990,range(5928,5950))
R['cap_fade1_canoe']=regalpha((560,420,40,20),5990,6110,range(6040,6100))  # region on canoe capsule mid
R['cap_canoe2']=cap('canoe',6082,6150,range(6082,6102))
R['cap_hover']=cap('hovercraft',6100,6150,range(6100,6122))
R['cap_fade2']=lineprof(towards(pins['hovercraft'],30),towards(pins['hovercraft'],200),6230,6258,range(6230,6262))
R['cap_fade2_canoe']=regalpha((560,420,40,20),6236,6258,range(6232,6260))
# flash
R['flash_mean']=[[f,round(float(C(f).mean()),2)] for f in range(6255,6300)]
# E chip recolor
R['house_teal']=regalpha((746,573,160,34),6540,6620,range(6540,6625))
R['speed_amber']=regalpha((558,531,158,35),6545,6620,range(6545,6625))
# F colored rays
R['ray_house']=lineprof(towards(pins['houseboat'],6),towards(pins['houseboat'],np.linalg.norm(np.array(pins['houseboat'])-O)+6),6575,6640,range(6575,6600))
R['ray_speed']=lineprof(towards(pins['speedboat'],6),towards(pins['speedboat'],np.linalg.norm(np.array(pins['speedboat'])-O)+6),6593,6640,range(6593,6620))
R['halo_fade']=regalpha((715,520,20,20),6615,6720,range(6615,6720))
R['rings_fade']=regalpha((770,560,25,20),6615,6720,range(6615,6720))
R['guides']=regalpha((735,480,12,80),6770,6800,range(6770,6870))
R['guide_h']=regalpha((690,563,60,8),6795,6801,range(6790,6870))
R['ring_speed']=regalpha((752,558,18,18),6770,6790,range(6770,6880))
json.dump(R,open('m/m6.json','w'))
for k,v in R.items():
    if k=='pins': continue
    print(k, ' '.join('%d:%s'%(r[0],r[1]) for r in v))
