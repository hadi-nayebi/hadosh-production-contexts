import os, json, subprocess, numpy as np, soundfile as sf
H=os.path.expanduser('~/workspace/projects/section-zero-blender/')
def read(p):
    x,r=sf.read(H+p,dtype='float64'); assert r==48000,(p,r); return x
bed=read('clean-music/units/u4-clean-bed.wav'); fx=read('clean-music/units/u4-effects.wav')
mix=read('unit4-ravi-v1/work/audio/u4-v1.wav'); rec=read('clean-music/src/workshop-score.f32.wav')
env=np.load(H+'clean-music/units/u4-envelope.npy')
res={}
res['lengths']={k:len(x) for k,x in dict(bed=bed,fx=fx,mix=mix,rec=rec,env=env).items()}
# one run: bed vs recording at 178.640s
off=int(round(178.640*48000))
pred=rec[off:off+len(bed)]*env[:,None] if env.ndim==1 else rec[off:off+len(bed)]*env
err=np.abs(bed-pred)
res['bed_vs_rec_env']=dict(offset=off,max_err=float(err.max()),lsb24=float(err.max()/2**-23),env_min_db=float(20*np.log10(env.min())),env_max_db=float(20*np.log10(env.max())),env_max_step=float(np.abs(np.diff(env)).max()))
# per-second correlation bed vs rec (mono)
bm=bed.mean(1); rm=rec[off:off+len(bed)].mean(1)
cors=[]
for s in range(0,len(bm)-47999,48000):
    a,b=bm[s:s+48000],rm[s:s+48000]; cors.append(float(np.corrcoef(a,b)[0,1]))
res['per_sec_corr_min']=min(cors)
# shutter in fx: nonzero span, onset, matched filter vs clean shutter in bed and mix
nz=np.where(np.abs(fx).max(1)>1e-9)[0]
res['fx_nonzero']=[int(nz.min()),int(nz.max())]
peak=np.abs(fx).max(); on=np.where(np.abs(fx).max(1)>0.1*peak)[0].min()
res['fx_onset_sample']=int(on); res['fx_onset_frame']=float(on/1600+1); res['fx_peak']=float(peak)
sh=read('clean-music/shutter-clean-original.wav')
def ncc(x,templ):
    x=x.mean(1); t=templ.mean(1); t=t-t.mean()
    # correlate via fft
    n=1<<int(np.ceil(np.log2(len(x)+len(t))))
    c=np.fft.irfft(np.fft.rfft(x,n)*np.conj(np.fft.rfft(t,n)),n)[:len(x)]
    # local energy approx via cumulative
    cs=np.concatenate([[0],np.cumsum(x*x)]); e=np.sqrt(np.maximum(cs[len(t):]-cs[:-len(t)],1e-18))
    v=c[:len(e)]/(e*np.linalg.norm(t)+1e-18); i=int(np.argmax(np.abs(v)))
    return dict(sample=i,frame=i/1600+1,ncc=float(v[i]))
res['shutter_in_bed']=ncc(bed,sh); res['shutter_in_mix']=ncc(mix,sh); res['shutter_in_fx']=ncc(fx,sh)
# old spot: orig frame 642ish -> output? baked shutter heard local642 in cut16; in v1 timing cum -17 =>625
res['fx_at_old_spot_max']=float(np.abs(fx[int(624*1600):int(640*1600)]).max())
res['bed_hf_old']=float(20*np.log10(np.sqrt((np.diff(bed[int(624*1600):int(640*1600)],axis=0)**2).mean())+1e-18))
# voice: reconstruct from stems/takes as build did, compare mix-bed-fx
import sys; sys.path.insert(0,H+'kit')
from timing import remap_fn
PAUSES=[(318,10),(655,-27),(760,8),(1160,9),(1272,-9),(1272,-8),(1514,17),(1785,20)]
W=remap_fn(PAUSES); voice=np.zeros((len(mix),2)); placed=[]
strips=json.load(open(H+'work/cut16/opening/sound/u4-strips.json'))['strips']
for st in strips:
    t=read('unit1-final/work/snd/04/'+st['id']+'.wav')
    if t.ndim==2:t=t.mean(1)
    a=(W(st['start'])-1)*1600; t=t[:len(mix)-a]; voice[a:a+len(t)]+=t[:,None]; placed.append([st['id'],st['start'],W(st['start'])])
res['takes']=placed
res['mix_minus_bed_fx_voice_max']=float(np.abs(mix-bed-fx-voice).max())
# bed level 0.5s blocks; voiced blocks
def blocks(x):
    n=len(x)//24000; return 20*np.log10(np.sqrt((x[:n*24000].reshape(n,24000,-1)**2).mean(axis=(1,2)))+1e-18)
bb,vb=blocks(bed),blocks(voice)
res['bed_blocks_min']=float(bb.min()); res['bed_blocks_below55']=[float(i/2) for i in np.where(bb<-55)[0]]
voiced=vb>-45
res['voice_music_db']=dict(median=float(np.median(vb[voiced]-bb[voiced])),p5=float(np.percentile(vb[voiced]-bb[voiced],5)),worst=float((vb[voiced]-bb[voiced]).min()))
# joins: u3 bed tail + u4 head; u4 tail + u5 head (beds)
u3=read('clean-music/units/u3-clean-bed.wav'); u5=read('clean-music/units/u5-clean-bed.wav')
for name,cat in [('3_4',np.vstack([u3[-48000*3:],bed[:48000*3]])),('4_5',np.vstack([bed[-48000*3:],u5[:48000*3]]))]:
    bl=blocks(cat); res['join_'+name]=dict(blocks_db=[round(float(x),2) for x in bl],min=float(bl.min()))
# sample continuity 3->4 in recording terms: u3 ends rec sample? u4 starts off; check bed head vs rec pred already; gain step env
res['env_head_tail_db']=[float(20*np.log10(env[0])),float(20*np.log10(env[-1]))]
# clicks: second difference spikes in mix
sd=np.abs(np.diff(mix.mean(1),2)); idx=np.argsort(sd)[-10:][::-1]
res['click_candidates']=[[float(i/48000),float(sd[i])] for i in idx]
json.dump(res,open(H+'unit4-ravi-v1/review/audio.json','w'),indent=1)
print(json.dumps(res,indent=1))
