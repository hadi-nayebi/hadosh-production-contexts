"""Unit 6 score residual: what is in u6-score.wav besides the clean recording?"""
import numpy as np, json, sys
sys.argv=[sys.argv[0]]
src=open('../clean-music/envelope_fit.py').read().split("out={}")[0]
exec(src)
s=rd(P+'unit1-final/work/snd/06/u6-score.wav'); N=len(s)
oi=int(round(68.22*SR))
# refine offset
seg=s[SR*5:SR*15].mean(1); best=None
for d in range(-60,61):
    r=SRC[SR*5+oi+d:SR*15+oi+d].mean(1); c=(seg*r).sum()/np.sqrt((seg**2).sum()*(r**2).sum())
    if best is None or c>best[0]: best=(c,d)
oi+=best[1]; r=SRC[oi:oi+N]
print('len_s',N/SR,'offset_s',oi/SR,'corr',best)
res={}
for K_ in (400,96,24):
    globals()['K']=K_
    g=fit_env(s,r,np.ones(N,bool)); e=s-g[:,None]*r
    per=[db(rms(e[i:i+SR])) for i in range(0,N-SR+1,SR)]
    res[f'K{K_}']={'null_dB':db(rms(e)),'worst_s':[ (i,per[i]) for i in np.argsort(per)[-10:][::-1]]}
    print(K_,res[f'K{K_}'])
    if K_==400: g400,e400=g,e
# envelope stats: duck levels, steps
gdb=20*np.log10(np.maximum(g400,1e-9))
print('env dB percentiles', {p:round(float(np.percentile(gdb,p)),2) for p in (1,5,25,50,75,95,99)})
print('env first 3s mean dB per 0.5s',[round(float(gdb[int(i*SR/2):int((i+1)*SR/2)].mean()),1) for i in range(6)])
print('env last 3s mean dB per 0.5s',[round(float(gdb[N-int((6-i)*SR/2):N-int((5-i)*SR/2)].mean()),1) for i in range(6)])
print('env==0 from s', (np.nonzero(g400>1e-4)[0][-1]+1)/SR, 'score rms last2s',db(rms(s[-2*SR:])))
# residual character in flagged seconds: corr with source (gain error), HF ratio, corr with shutter, corr with voice takes
def corr(a,b):
    a=a-a.mean();b=b-b.mean(); return float((a*b).sum()/np.sqrt((a**2).sum()*(b**2).sum()+1e-30))
sh=SFX.mean(1)
for t in (24,25,26,27,28,57,60,64,75,10,40):
    e=e400[t*SR:(t+1)*SR].mean(1); rr=r[t*SR:(t+1)*SR].mean(1)
    hf=np.sqrt((np.diff(e)**2).mean())/ (np.sqrt((e**2).mean())+1e-12)
    hfr=np.sqrt((np.diff(rr)**2).mean())/(np.sqrt((rr**2).mean())+1e-12)
    # best shutter corr in that second
    bc=max((corr(e[i:i+len(sh)],sh) for i in range(0,SR-len(sh),480)),default=0)
    print(f'sec {t}: resid {db(rms(e))} dB, corr_with_source {corr(e,rr):.3f}, HF resid {hf:.3f} vs source {hfr:.3f}, max shutter corr {bc:.3f}, env dB {gdb[t*SR:(t+1)*SR].mean():.1f} range {gdb[t*SR:(t+1)*SR].min():.1f}..{gdb[t*SR:(t+1)*SR].max():.1f}')
# gain step rate: max |dg/dt| locations
dg=np.abs(np.diff(gdb))*SR
idx=np.argsort(dg)[-10:][::-1]
print('fastest env changes dB/s at s',[(round(float(i/SR),2),round(float(dg[i]))) for i in idx])
json.dump(res,open('logs/music_u6.json','w'),indent=1,default=float)

# --- characterise residual further
e=e400
for t in (24,57,60,75):
    seg=e[t*SR:(t+1)*SR]
    # 50ms RMS profile
    prof=[db(rms(seg[i:i+2400])) for i in range(0,SR,2400)]
    # spectrum peaks
    x=seg.mean(1)*np.hanning(SR); sp=np.abs(np.fft.rfft(x)); fr=np.fft.rfftfreq(SR,1/SR)
    pk=np.argsort(sp[10:])[-8:][::-1]+10
    print(f'sec {t} 50ms profile dB',prof)
    print(f'sec {t} spectral peaks Hz',[(int(fr[k]),round(float(20*np.log10(sp[k]/sp.max())),1)) for k in pk],
          'stereo corr',round(corr(seg[:,0],seg[:,1]),3),'L/R dB',db(rms(seg[:,0])),db(rms(seg[:,1])))
# lag correlation residual vs source (delay/reverb?) over flagged span 23-29s
a=e[23*SR:29*SR].mean(1); b=r[21*SR:31*SR].mean(1)
from scipy.signal import fftconvolve
cc=fftconvolve(b,a[::-1],'valid'); lags=np.arange(len(cc))/SR-2
k=np.argmax(np.abs(cc)); print('best lag corr resid vs source',round(float(lags[k]),3),'s norm',round(float(cc[k]/np.sqrt((a**2).sum()*(b**2).sum())),4))
# residual vs voice takes placed at their strip starts
import wave as wv
for bid,start in [('B060',721),('B063',1621),('B064',1861),('B065',2071)]:
    v=rd(P+f'unit1-final/work/snd/06/{bid}.wav').mean(1)
    a0=int((start-1)/30*SR); seg=e[a0:a0+len(v)].mean(1)
    print(bid,'resid-vs-voice corr',round(corr(seg,v),4),'resid dB',db(rms(seg)))

# --- find every tone burst in residual
mono=e400.mean(1); w=480
env=np.sqrt((mono[:len(mono)//w*w].reshape(-1,w)**2).mean(1))
dbv=20*np.log10(env+1e-12)
on=dbv>-70; bursts=[];i=0
while i<len(on):
    if on[i]:
        j=i
        while j<len(on) and (on[j] or (j+1<len(on) and on[j+1])): j+=1
        bursts.append((i*w/SR,j*w/SR)); i=j
    else:i+=1
print('bursts (start_s,end_s,frame,peak_dB,freq_Hz):')
out=[]
for a,b in bursts:
    seg=mono[int(a*SR):int(min(b,a+0.5)*SR)]
    x=seg*np.hanning(len(seg)); sp=np.abs(np.fft.rfft(x)); fr=np.fft.rfftfreq(len(seg),1/SR)
    f=float(fr[10+np.argmax(sp[10:])])
    out.append((round(a,3),round(b,3),round(a*30)+1,round(float(dbv[int(a*SR/w):int(b*SR/w)].max()),1),round(f)))
    print(out[-1])
json.dump(out,open('logs/music_u6_bursts.json','w'))
