"""Sample-exact in-point for each restart: maximise normalised correlation of the crossfade second (outgoing vs incoming), +-20 ms."""
import numpy as np, soundfile as sf, json
R=48000; x,_=sf.read('src/workshop-score.f32.wav',dtype='float64'); m=x.mean(1); XF=R
def fine(q,p0):
    a=m[q:q+XF]; best=None
    for d in range(-960,961):
        b=m[p0+d:p0+d+XF]; c=float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()))
        if best is None or c>best[0]: best=(c,p0+d)
    return best
q1=int(round(137.8*R)); c1,p3=fine(q1,int(round(109.56*R)))
q2=p3+4084*1600; c2,p4=fine(q2,int(round(5.68*R)))
# alternative plan P2 check (restart at 4->5): p3'=38.97
c1b,p3b=fine(q1,int(round(38.97*R)))
res=dict(q1=q1,p3=p3,p3_s=p3/R,corr1=round(c1,3),q2=q2,q2_s=q2/R,p4=p4,p4_s=p4/R,corr2=round(c2,3),altP2_p3=p3b,altP2_corr1=round(c1b,3))
# baseline: same-position correlation of the music with itself 1 bar(~4.7 s) later, for scale
print(json.dumps(res)); json.dump(res,open('logs/align_fine.json','w'),indent=1)
