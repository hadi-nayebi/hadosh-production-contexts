import numpy as np, json
from scipy.io import wavfile
P='/home/hatch/workspace/projects/section-zero-blender/'
L=lambda f: wavfile.read(f,mmap=True)[1]
rec=L(P+'clean-music/src/workshop-score.f32.wav'); bed=L('bed6.wav').astype(np.float64); bed5=L('bed5.wav')
mA=L('mixA.wav').astype(np.float64); mB=L('mixB.wav').astype(np.float64); vo=L('voice.wav').astype(np.float64)
cv=L('c16voice.wav').astype(np.float64); cm=L('c16mix.wav').astype(np.float64)
pA=L('mp4A.wav'); pB=L('mp4B.wav')
R={}
N=len(bed); R['len']=[N,N/1600, len(mA),len(mB),len(vo),len(pB)]
# offset of c16 voice: find k so that vo[:600000]==cv[k:k+600000]
seg=vo[100000:400000,0]
best=None
for k in range(0,6401,1):
    e=np.abs(cv[100000+k:400000+k,0]-seg).max()
    if best is None or e<best[1]: best=(k,e)
k=best[0]; R['c16_voice_offset']=best
# voice identity: v1 voice vs c16 with edits
c=cv[k:,:]
ins,il,rem,rl=620800,27200,2580800,17600
pred=np.concatenate([c[:ins],np.zeros((il,2)),c[ins:rem],c[rem+rl:]])[:N]
d=np.abs(vo-pred[:len(vo)]); R['voice_maxdiff']=float(d.max()); R['insert_is_zero']=float(np.abs(vo[ins:ins+il]).max())
cutpiece=c[rem:rem+rl]; R['removed_rms_db']=float(20*np.log10(np.sqrt((cutpiece**2).mean())+1e-12)); R['removed_peak_db']=float(20*np.log10(np.abs(cutpiece).max()))
# speech gaps from voice envelope (10ms rms)
def env(x,w=480):
    m=(x**2).mean(1); n=len(m)//w; return 10*np.log10(m[:n*w].reshape(n,w).mean(1)+1e-14)
ev=env(vo); thr=-45
on=ev>thr; gaps=[]; i=0
while i<len(on):
    if not on[i]:
        j=i
        while j<len(on) and not on[j]: j+=1
        if (j-i)*0.01>=0.5: gaps.append((round(i*0.01,2),round(j*0.01,2),round((j-i)*0.01,2)))
        i=j
    else: i+=1
R['voice_gaps_v1']=gaps
ec=env(c); on=ec>thr; g2=[];i=0
while i<len(on):
    if not on[i]:
        j=i
        while j<len(on) and not on[j]: j+=1
        if (j-i)*0.01>=0.5: g2.append((round(i*0.01,2),round(j*0.01,2),round((j-i)*0.01,2)))
        i=j
    else: i+=1
R['voice_gaps_c16']=g2
# mix = voice + bed
R['mixB_minus_voice_bed']=float(np.abs(mB-vo-bed).max())
musA=mA-vo; R['A_music_len']=len(musA)
# bed vs recording: one run from 7785864 ; own blockwise gain fit
p0=7785864; r=rec[p0:p0+N].astype(np.float64)
w=400; nb=N//w
rb=r[:nb*w].reshape(nb,w,2); bb=bed[:nb*w].reshape(nb,w,2)
g=(rb*bb).sum((1,2))/((rb*rb).sum((1,2))+1e-20)
res=bb-rb*g[:,None,None]
R['bed_fit_resid_max']=float(np.abs(res).max()); R['bed_fit_resid_db']=float(20*np.log10(np.sqrt((res**2).mean())/np.sqrt((bb**2).mean())))
gdb=20*np.log10(np.abs(g)+1e-12)
R['gain_db_min_max']=[float(gdb[:-int(4*48000/w)].min()),float(gdb.max())]
R['gain_max_jump_db_per_block']=float(np.abs(np.diff(gdb[:-int(4*48000/w)])).max())
# per-second correlation
cs=[]
for s in range(int(N/48000)):
    a=bed[s*48000:(s+1)*48000,0]; b=r[s*48000:(s+1)*48000,0]
    if np.abs(a).max()>1e-6: cs.append(float(np.corrcoef(a,b)[0,1]))
R['persec_corr_min']=min(cs)
# envelope levels: under voice vs gaps (block 0.1s)
blk=4800; nbb=N//blk
gv=20*np.log10(np.sqrt((bed[:nbb*blk].reshape(nbb,blk,2)**2).mean((1,2)))/np.sqrt((r[:nbb*blk].reshape(nbb,blk,2)**2).mean((1,2))+1e-20)+1e-12)
vl=env(vo,blk)[:nbb]
R['duck_under_voice_median_db']=float(np.median(gv[(vl>-40)&(np.arange(nbb)<nbb-40)])); R['duck_gap_median_db']=float(np.median(gv[(vl<-60)&(np.arange(nbb)<nbb-40)]))
R['gain_first_0.1s_db']=float(gv[0])
# 5->6 contiguity: bed5 end
b5=bed5.astype(np.float64); R['u5_len']=len(b5); R['u5_end_sample']=2849864+len(b5)
# level last 4 s per 0.5 s (bed, dBFS)
lv=lambda x: float(20*np.log10(np.sqrt((x**2).mean())+1e-12))
R['last4s_bed_db']=[round(lv(bed[N-int((4-i*0.5)*48000):N-int((3.5-i*0.5)*48000)]),1) for i in range(8)]
R['last_sample_bed']=float(np.abs(bed[-10:]).max())
# join_music style 0.5s blocks of bed under voice: min
hb=24000; nh=N//hb
bl=np.array([lv(bed[i*hb:(i+1)*hb]) for i in range(nh)]); vh=np.array([lv(vo[i*hb:(i+1)*hb]) for i in range(nh)])
R['bed_0.5s_below_-55']=[(round(i*0.5,1),round(bl[i],1)) for i in range(nh) if bl[i]<-55]
R['bed_0.5s_lowest_voiced']=sorted([(round(bl[i],1),i*0.5) for i in range(nh) if vh[i]>-40])[:4]
# join across 5->6: bed5 last 4s and bed6 first 4s
R['join_5_6_levels']=[round(lv(b5[len(b5)-int((4-i*0.5)*48000):len(b5)-int((3.5-i*0.5)*48000)]),1) for i in range(8)]+[round(lv(bed[i*hb:(i+1)*hb]),1) for i in range(8)]
R['join_first_sample_pred_err']=float(np.abs(bed[0]-r[0]*g[0]).max())
# mp4 vs mix
for n,p,m in (('B',pB,mB),('A',pA,mA)):
    x=p[:,0].astype(np.float64); y=m[:,0]
    lags=range(-3000,3001,1)
    seg=slice(500000,1500000)
    cc=[np.dot(x[500000+l:1500000+l],y[seg]) for l in range(-50,51)]
    R['mp4_lag_'+n]=int(np.argmax(cc)-50); R['mp4_corr_'+n]=float(np.corrcoef(x[seg],y[seg])[0,1]); R['mp4_len_'+n]=len(p)
json.dump(R,open('../audio_core.json','w'),indent=1)
for k_,v in R.items(): print(k_,v)
np.save('gain.npy',g)
