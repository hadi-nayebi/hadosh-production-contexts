import numpy as np, json
from scipy.io import wavfile
R='/home/hatch/workspace/projects/section-zero-blender/'
def rd(p):
    try:
        r,x=wavfile.read(p,mmap=True)
    except ValueError:
        r,x=wavfile.read(p)
    return r,x
sr,fb=rd(R+'cut16-build/work/film-bed.wav'); _,fv=rd(R+'cut16-build/work/film-voice.wav')
s0=int(round(338.5666667*sr)); n=int(102.5*sr)
def f(x): 
    x=np.asarray(x,dtype=np.float64)
    return x/2147483648.0 if np.abs(x).max()>4 else x
cb=f(fb[s0:s0+n]); cv=f(fv[s0:s0+n])
_,vb=rd(R+'clean-music/units/u5-clean-bed.wav'); _,vv=rd(R+'unit5-ravi-v1/work/audio/u5-v1-voice.wav')
vb=f(vb);vv=f(vv)
# sanity: cut16 voice equals v1 voice before first pause
L=int(27*sr); out={'voice_match_first27s_maxdiff':float(np.abs(cv[:L]-vv[:L]).max())}
H=sr//2
def db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-12)
def blocks(b,v): return [(i*0.5,db(b[i*H:(i+1)*H]),db(v[i*H:(i+1)*H])) for i in range(len(b)//H)]
c=blocks(cb,cv); w=blocks(vb,vv)
def stats(bl):
    vo=[x for x in bl if x[2]>-45]; vm=np.array([x[2]-x[1] for x in vo])
    i=int(np.argmin(vm))
    return {'median':float(np.median(vm)),'p5':float(np.percentile(vm,5)),'min':float(vm.min()),'min_at_s':vo[i][0],'n_below_10dB':int((vm<10).sum()),'music_min_voiced':float(min(x[1] for x in vo)),'music_low_runs':[x[0] for x in bl if x[1]<-55]}
out['cut16']=stats(c); out['v1']=stats(w)
# 10 closest v1 blocks with cut16 equivalent (map time)
def tmap(t): return t-(0.2 if t>27.4 else 0)-(0.1333 if t>48.0 else 0)
cd={x[0]:x for x in c}
vo=[x for x in w if x[2]>-45]; vo.sort(key=lambda x:x[2]-x[1])
rows=[]
for x in vo[:10]:
    t2=round(tmap(x[0])*2)/2; y=cd.get(t2)
    rows.append({'v1_t':x[0],'v1_voice_minus_music':round(x[2]-x[1],1),'voice_db':round(x[2],1),'music_db':round(x[1],1),'cut16_t':t2,'cut16_voice_minus_music':round(y[2]-y[1],1) if y else None,'cut16_music_db':round(y[1],1) if y else None})
out['closest_v1_blocks']=rows
# music louder than cut16 by >=3 dB
raised=[x[0] for x in w if (round(tmap(x[0])*2)/2) in cd and x[1]-cd[round(tmap(x[0])*2)/2][1]>=3]
out['music_raised_3dB_blocks_s']=raised
json.dump(out,open('aud2.json','w'),indent=1); print(json.dumps(out,indent=1))

# exact alignment: map cut16 bed onto v1 timeline (insert repeats of bed at pause points)
cbm=np.concatenate([cb[:1313600],cb[1313600-9600:1313600],cb[1313600:2313600-9600],cb[2313600-9600-6400:2313600-9600],cb[2313600-9600:]])[:len(vb)]
cvm=np.concatenate([cv[:1313600],np.zeros((9600,2)),cv[1313600:2313600-9600],np.zeros((6400,2)),cv[2313600-9600:]])[:len(vv)]
o={'voice_mapped_maxdiff_vs_v1voice':float(np.abs(cvm-vv[:len(cvm)]).max())}
w=blocks(vb,vv); c=blocks(cbm,vv)
pairs=[(a[0],a[2],a[1],b[1]) for a,b in zip(w,c) if a[2]>-45]
d_v1=np.array([p[1]-p[2] for p in pairs]); d_c=np.array([p[1]-p[3] for p in pairs])
o['v1']={'median':float(np.median(d_v1)),'p5':float(np.percentile(d_v1,5)),'min':float(d_v1.min())}
o['cut16_same_voice']={'median':float(np.median(d_c)),'p5':float(np.percentile(d_c,5)),'min':float(d_c.min())}
worse=[(p[0],round(p[1],1),round(p[1]-p[2],1),round(p[1]-p[3],1)) for p in pairs if (p[1]-p[2])<10 and (p[2]-p[3])>3]
o['blocks_v1_ratio_below_10dB_and_3dB_worse_than_cut16 (t,voice_db,v1_ratio,cut16_ratio)']=worse
# loud-voice blocks only (voice > -30 dB, i.e. not word tails)
lv=[(p[0],round(p[1]-p[2],1)) for p in pairs if p[1]>-30 and p[1]-p[2]<12]
o['voice_above_-30dB_with_ratio_below_12dB']=lv
out['exact']=o; json.dump(out,open('aud2.json','w'),indent=1); print(json.dumps(o,indent=1))
