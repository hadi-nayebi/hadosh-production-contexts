import numpy as np, json, subprocess as sp
from scipy.io import wavfile
class sf:
    @staticmethod
    def read(p,dtype=None):
        r,x=wavfile.read(p)
        if x.dtype==np.int32: x=x/2147483648.0
        elif x.dtype==np.int16: x=x/32768.0
        return x.astype(np.float64),r
R='/home/hatch/workspace/projects/section-zero-blender/'
rec,sr=sf.read(R+'clean-music/src/workshop-score.f32.wav',dtype='float64')
bed,sr2=sf.read(R+'clean-music/units/u5-clean-bed.wav',dtype='float64')
mix,_=sf.read(R+'unit5-ravi-v1/work/audio/u5-v1-mix.wav',dtype='float64')
voc,_=sf.read(R+'unit5-ravi-v1/work/audio/u5-v1-voice.wav',dtype='float64')
out={'sr':[sr,sr2],'len_s':{'bed':len(bed)/sr,'mix':len(mix)/sr,'voice':len(voc)/sr,'frames_s':3085/30}}
P=2849864
seg=rec[P:P+len(bed)]
# independent envelope: per 10 ms block least-squares gain bed = g*rec
B=480;n=len(bed)//B
g=np.zeros(n);res=np.zeros(n)
for i in range(n):
    a=seg[i*B:(i+1)*B].ravel();b=bed[i*B:(i+1)*B].ravel()
    d=a@a; g[i]=(a@b)/d if d>0 else 0
    r=b-g[i]*a; res[i]=np.sqrt((r**2).mean())
xf=int(sr*1.0)//B
out['gain_db_range_after_xf']=[float(20*np.log10(g[xf+1:].min())),float(20*np.log10(g[xf+1:].max()))]
rms_bed=np.array([np.sqrt((bed[i*B:(i+1)*B]**2).mean()) for i in range(n)])
rr=res[xf+1:]/np.maximum(rms_bed[xf+1:],1e-9)
out['resid_rel_db_max_after_xf']=float(20*np.log10(rr.max()+1e-12))
out['resid_abs_db_max_after_xf']=float(20*np.log10(res[xf+1:].max()+1e-12))
# per-second correlation with rec at fixed offset
cc=[]
for s in range(1,int(len(bed)/sr)):
    a=seg[s*sr:(s+1)*sr,0];b=bed[s*sr:(s+1)*sr,0]
    cc.append(float(np.corrcoef(a,b)[0,1]))
out['min_corr_per_s']=min(cc); out['min_corr_at_s']=int(np.argmin(cc))+1
# gain step per 10ms
out['max_gain_step_db_10ms']=float(np.abs(np.diff(20*np.log10(np.maximum(g[xf+1:],1e-9)))).max())
# mix = voice+bed
L=min(len(mix),len(voc),len(bed))
out['mix_minus_voice_bed_max']=float(np.abs(mix[:L]-voc[:L]-bed[:L]).max())
# levels per 0.5 s
H=sr//2
def db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-12)
blocks=[]
for i in range(len(bed)//H):
    blocks.append((i*0.5,db(bed[i*H:(i+1)*H]),db(voc[i*H:(i+1)*H])))
voiced=[b for b in blocks if b[2]>-45]
out['bed_min_db_voiced']=min(b[1] for b in voiced)
low=[b[0] for b in voiced if b[1]<-55]
out['voiced_blocks_below_-55']=low
# runs of consecutive low
runs=[];cur=[]
for b in blocks:
    if b[1]<-55: cur.append(b[0])
    else:
        if cur: runs.append((cur[0],len(cur)*0.5)); cur=[]
if cur: runs.append((cur[0],len(cur)*0.5))
out['bed_low_runs_any']=runs
vm=[b[2]-b[1] for b in voiced]
out['voice_minus_music_db']={'median':float(np.median(vm)),'p5':float(np.percentile(vm,5)),'min':float(min(vm)),'min_at':voiced[int(np.argmin(vm))][0]}
json.dump(out,open('aud.json','w'),indent=1)
np.save('aud_blocks_v1.npy',np.array(blocks))
print(json.dumps(out,indent=1))

env=np.load(R+'clean-music/units/u5-envelope.npy')
o2={'env_shape':list(env.shape)}
e=env if env.ndim==1 else env[:,0]
if len(e)==len(bed):
    xs=int(sr*1.0)
    r=bed[xs:]-seg[xs:]*e[xs:,None]
    o2['envelope_fit_max_err_after_xf']=float(np.abs(r).max())
    o2['envelope_fit_max_err_LSB24']=float(np.abs(r).max()*2**23)
    o2['env_max_step_per_sample']=float(np.abs(np.diff(e[xs:])).max())
    o2['env_db_range']=[float(20*np.log10(e[xs:].min())),float(20*np.log10(e[xs:].max()))]
    # is my blockwise gain consistent with env?
    em=np.array([e[i*B:(i+1)*B].mean() for i in range(n)])
    o2['blockgain_vs_env_max_db']=float(np.abs(20*np.log10(np.maximum(g[xf+1:],1e-9)/em[xf+1:])).max())
# first second: crossfade from U4 run
X=11659535
a=rec[X:X+sr]; b=rec[P:P+sr]
A=np.c_[a[:,0],b[:,0]]
o2['xf_check_note']='first 1 s = gout*rec[U4 run] + gin*rec[P]; fitted per 10 ms'
gs=[]
for i in range(sr//B):
    M=np.c_[a[i*B:(i+1)*B].ravel(),b[i*B:(i+1)*B].ravel()]
    c,res_,_,_=np.linalg.lstsq(M,bed[i*B:(i+1)*B].ravel(),rcond=None)
    gs.append(c.tolist())
o2['xf_gains_first_last']=[gs[0],gs[len(gs)//2],gs[-1]]
out.update(o2); json.dump(out,open('aud.json','w'),indent=1); print(json.dumps(o2,indent=1))
