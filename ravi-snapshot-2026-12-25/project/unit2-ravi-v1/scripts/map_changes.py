"""Map every detected video change (film13, Unit 2) to an animated fcurve change in Picture-02.blend."""
import json, numpy as np
cnt=np.load('work/film13_u2_cnt.npy'); mean=np.load('work/film13_u2_mean.npy')
d=json.load(open('work/scene.json')); a=json.load(open('work/anim.json'))
anim=set()
for fc in a['fcurves']:
    for lo,hi in fc['intervals']:
        anim.update(range(lo+1,hi+1))   # frame f differs from f-1
N=len(cnt)
# local frame f = index f-1 ; index 0 = diff vs Unit 1 last frame (the cut)
vid=[i+1 for i in range(N) if cnt[i]>20]
unexpl=[f for f in vid if f not in anim and f!=1]
silent=[f for f in sorted(anim) if 1<f<=N and cnt[f-1]<=3]
def runs(fs):
    r=[]
    for f in fs:
        if r and f-r[-1][1]<=1: r[-1][1]=f
        else: r.append([f,f])
    return r
print('video-changed frames',len(vid),'animated frames',len(anim))
print('UNEXPLAINED video-change runs:',runs(unexpl)[:40], 'max cnt', [int(cnt[f-1]) for f in unexpl][:40])
print('animated but no visible change runs:',runs(silent)[:60])
# still stretches > 2.5 s (75 frames) with cnt<=20
still=[i+1 for i in range(N) if cnt[i]<=20]
st=[r for r in runs(still) if r[1]-r[0]+1>=75]
print('STILL >2.5s:',[(a,b,round((b-a+1)/30,2)) for a,b in st])
json.dump(dict(unexplained=runs(unexpl),silent=runs(silent),still=st),open('logs/change_map.json','w'))
