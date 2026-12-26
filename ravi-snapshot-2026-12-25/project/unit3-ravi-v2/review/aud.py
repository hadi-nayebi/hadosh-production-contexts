import numpy as np, json
from scipy.io import wavfile
from scipy.signal import fftconvolve
R='/home/hatch/workspace/projects/section-zero-blender/'
def L(p):
    sr,x=wavfile.read(p)
    x=np.asarray(x)
    if x.dtype==np.int32: x=(x/2147483648.0).astype(np.float32)
    elif x.dtype==np.int16: x=(x/32768.0).astype(np.float32)
    else: x=x.astype(np.float32)
    if x.ndim==1: x=x[:,None]
    return sr,x
out={}
sr,mix2=L(R+'unit3-ravi-v2/work/audio/u3-v2.wav'); _,bed2=L(R+'clean-music/units/u3-clean-bed.wav')
_,mix1=L(R+'unit3-ravi-v1/work/audio/u3-v1.wav'); _,bed1=L(R+'unit3-ravi-v1/work/audio/u3-v1-music-bed.wav')
_,sh=L(R+'clean-music/units/shutter-x0346.wav')
N=len(mix2); out['n']=[len(mix2),len(bed2),len(mix1),len(bed1)]
voice1=mix1-bed1          # v1 voice (v1 mix had shutter baked in bed1)
resid=mix2-bed2-voice1     # should be shutter only
r=resid.mean(1); s=sh.mean(1)
e=np.abs(r); k=np.argmax(e); out['resid_peak_sample']=int(k); out['resid_peak']=float(e[k])
# energy of residual outside +/-1s of shutter
st=np.nonzero(e>1e-4)[0]; out['resid_nonzero_first_last']=[int(st[0]),int(st[-1])] if len(st) else None
# matched filter of clean shutter on v2 mix
def ncc(sig,t):
    c=fftconvolve(sig,t[::-1],mode='valid'); en=np.sqrt(fftconvolve(sig**2,np.ones(len(t)),mode='valid'))*np.linalg.norm(t)+1e-12
    return c/en
tm=s[np.nonzero(np.abs(s)>1e-4)[0][0]:]
tm=tm[:int(0.25*sr)]
c=ncc(mix2.mean(1),tm); i=int(np.argmax(c)); out['mix_ncc_best']=[i,float(c[i])]
c2=c.copy(); c2[max(0,i-sr):i+sr]=0; j=int(np.argmax(c2)); out['mix_ncc_second']=[j,float(c2[j]),round(j/sr*30+1,1)]
cb=ncc(bed2.mean(1),tm); out['bed_ncc_max']=float(cb.max())
cv1=ncc(mix1.mean(1),tm); q=int(np.argmax(cv1)); out['v1_ncc_best']=[q,float(cv1[q]),round(q/sr*30+1,1)]
# audible onset: first sample of template where |x| >= 0.1*peak, offset in sh file
a=np.abs(s); on=int(np.nonzero(a>=0.1*a.max())[0][0]); first_nz=int(np.nonzero(a>1e-4)[0][0])
# placement of sh file in mix: where resid starts
place=out['resid_nonzero_first_last'][0]-first_nz if st.size else None
out['sh_onset_offset']=on; out['sh_first_nz']=first_nz
onset_sample=i+(on-first_nz)
out['onset_sample']=onset_sample; out['onset_frame_1based']=round(onset_sample/sr*30+1,2)
# music levels per 0.5 s (bed), voice levels
def blk(x,n=sr//2):
    m=len(x)//n; y=x[:m*n].reshape(m,n,-1); return 10*np.log10((y**2).mean((1,2))+1e-20)
lb2=blk(bed2); lb1=blk(bed1); lv=blk(voice1)
voiced=lv>-40
out['bed2_min_db']=float(lb2.min()); out['bed2_blocks_below_-55']=[round(i*0.5,1) for i in np.nonzero(lb2<-55)[0]]
runs=[];cur=[]
for i,v in enumerate(lb2<-55):
    if v: cur.append(i)
    else:
        if len(cur)>=2: runs.append([cur[0]*0.5,len(cur)*0.5])
        cur=[]
out['bed2_runs_ge1s_below_-55']=runs
vmr2=lv[voiced]-lb2[voiced]; vmr1=lv[voiced]-lb1[voiced]
out['vmr_voiced_median_v1_v2']=[float(np.median(vmr1)),float(np.median(vmr2))]
out['vmr_voiced_min_v1_v2']=[float(vmr1.min()),float(vmr2.min())]
out['vmr_voiced_p5_v1_v2']=[float(np.percentile(vmr1,5)),float(np.percentile(vmr2,5))]
# stretches where v2 bed louder than v1 bed by >=3 dB
up=np.nonzero(lb2-lb1>=3)[0]
out['raised_blocks_s']=[[round(i*0.5,1),round(float(lb1[i]),1),round(float(lb2[i]),1),round(float(lv[i]),1),bool(voiced[i])] for i in up]
out['raised_total_s']=len(up)*0.5
w=[i for i in up if voiced[i]]
out['raised_voiced_vmr_min']=float(min(lv[i]-lb2[i] for i in w)) if w else None
# continuity: bed vs recording at constant lag, per 1s window normalized corr
_,rec=L(R+'clean-music/src/workshop-score.f32.wav')
IN=2040335; cors=[]
for t in range(1,N//sr):
    a_=bed2[t*sr:(t+1)*sr].mean(1); b_=rec[IN+t*sr:IN+(t+1)*sr].mean(1)
    cors.append(float(np.dot(a_,b_)/(np.linalg.norm(a_)*np.linalg.norm(b_)+1e-12)))
out['run_corr_min']=min(cors); out['run_corr_min_at_s']=int(np.argmin(cors))+1
# envelope ratio null: bed/rec smooth? use envelope file
env=np.load(R+'clean-music/units/u3-envelope.npy',mmap_mode='r')
seg=slice(sr,N)
e_=env[seg]; e_=e_ if e_.ndim==2 else e_[:,None]
nul=bed2[seg]-rec[IN+sr:IN+N]*e_
out['null_after_xfade_max']=float(np.abs(nul).max())
out['env_min_max_db']=[float(20*np.log10(np.min(env)+1e-12)),float(20*np.log10(np.max(env)))]
# max per-sample step in envelope (hidden jump in gain)
ed=np.abs(np.diff(np.asarray(env[:,0] if env.ndim==2 else env,dtype=np.float64))); out['env_max_step']=float(ed.max())
# clicks: second-difference outliers in mix
d2=np.abs(np.diff(mix2.mean(1),2)); thr=np.median(d2)*60
out['click_candidates_s']=[round(x/sr,4) for x in np.nonzero(d2>max(thr,0.05))[0][:20]]
json.dump(out,open('aud.json','w'),indent=1); print(json.dumps(out,indent=0)[:3500])
