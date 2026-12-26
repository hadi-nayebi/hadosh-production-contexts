"""Recover the volume envelope g(t) such that score = g(t)*source (+ shutter sfx), prove by null test,
then write a CLEAN score = g(t)*source (no shutter) and the clean shutter sample.
Envelope: piecewise-linear, knots every K samples, least squares (tridiagonal normal equations), fitted
OUTSIDE the shutter window; inside the window knots come from the same fit (smoothness term) and are
checked by fitting the sfx sample on the remainder."""
import numpy as np, json, sys, wave
from scipy.io import wavfile
from scipy.linalg import solve_banded
P='/home/hatch/workspace/projects/section-zero-blender/'
SR=48000; K=400
def rd(p):
    sr,x=wavfile.read(p); assert sr==SR
    if x.dtype==np.int32: x=x/2**31
    elif x.dtype==np.int16: x=x/2**15
    x=np.asarray(x,'float64'); return x if x.ndim==2 else np.stack([x,x],1)
def rd24(p):
    w=wave.open(p); n=w.getnframes(); ch=w.getnchannels(); b=w.readframes(n)
    a=np.frombuffer(b,np.uint8).reshape(-1,3).astype(np.int32)
    v=(a[:,0]|(a[:,1]<<8)|(a[:,2]<<16)); v=np.where(v>=2**23,v-2**24,v)/2**23
    return v.reshape(-1,ch)
def db(x): return round(20*np.log10(max(float(x),1e-15)),1)
def rms(x): return np.sqrt((x**2).mean()) if x.size else 0.0
SRC=rd(P+'clean-music/src/workshop-score.f32.wav')
SFX=rd24(P+'clean-music/src/camera-shutter-sfx.wav')
def fit_env(s,r,mask,lam=1e-9):
    N=len(s); nk=N//K+2
    n=np.arange(N); k=n//K; f=(n%K)/K; w0=1-f; w1=f
    m=mask.astype(float)
    rr=(r**2).sum(1)*m; sr=(s*r).sum(1)*m
    diag=np.zeros(nk); off=np.zeros(nk-1); b=np.zeros(nk)
    np.add.at(diag,k,w0*w0*rr); np.add.at(diag,k+1,w1*w1*rr); np.add.at(off,k,w0*w1*rr)
    np.add.at(b,k,w0*sr); np.add.at(b,k+1,w1*sr)
    # second-difference smoothness, small, scaled to typical rr per knot
    L=lam*max(diag.mean(),1e-12)*1e6
    ab=np.zeros((5,nk)); ab[2]=diag; ab[1,1:]=off; ab[3,:-1]=off
    # add L*(D2^T D2): pentadiagonal [1,-4,6,-4,1]
    D=np.zeros((5,nk))
    for i in range(nk-2):  # rows of D2: e_i -2e_{i+1} + e_{i+2}
        idx=[i,i+1,i+2]; vals=[1,-2,1]
        for a_,va in zip(idx,vals):
            for b_,vb in zip(idx,vals):
                D[2+a_-b_,b_]+=va*vb
    ab=ab+L*D
    G=solve_banded((2,2),ab,b)
    g=G[k]*w0+G[k+1]*w1
    return g
out={}
CFG={4:dict(score='04/u4-score.wav',segs=[(0,None,118.5914375)],sh=23.33423),
     3:dict(score='03/u3-score.wav',segs=[(0,103.4,135.7333333333),(104.6,None,-19.5752291667)],sh=99.06756)}
for u in [int(a) for a in sys.argv[1:]] or [4,3]:
    c=CFG[u]; s=rd(P+'unit1-final/work/snd/'+c['score']); N=len(s)
    rep={'unit':u,'samples':N,'segments':[]}
    clean=np.zeros_like(s); covered=np.zeros(N,bool)
    a_sh=int(round(c['sh']*SR)); b_sh=a_sh+len(SFX)
    for t0,t1,off in c['segs']:
        a=int(t0*SR); b=N if t1 is None else int(t1*SR); o=int(round(off*SR))
        seg=s[a:b]; r=SRC[a+o:b+o]
        mask=np.ones(b-a,bool)
        lo,hi=max(a_sh-a,0),min(b_sh-a,b-a)
        if lo<hi: mask[max(lo-200,0):hi+200]=False
        g=fit_env(seg,r,mask)
        est=g[:,None]*r; e=seg-est
        res_out=rms(e[mask]); lvl=rms(seg[mask])
        sg={'t0':t0,'t1':t1,'src_offset_s':off,'level_dB':db(lvl),'null_resid_outside_shutter_dB':db(res_out),
            'null_rel_dB':db(res_out/lvl) if lvl else None,'max_abs_err':float(np.abs(e[mask]).max())}
        if lo<hi:
            w=e[lo:hi]; x=SFX[:hi-lo]
            h=[(w[:,ch]*x[:,ch]).sum()/(x[:,ch]**2).sum() for ch in range(2)]
            e2=w-x*np.array(h)
            sg.update({'shutter_onset_s':c['sh'],'sfx_gain':[round(v,5) for v in h],
                'sfx_gain_dB':[db(v) for v in h],'shutter_window_level_dB':db(rms(w)),
                'resid_after_removing_sfx_dB':db(rms(e2)),'music_in_window_dB':db(rms(est[lo:hi]))})
        rep['segments'].append(sg)
        clean[a:b]=est; covered[a:b]=True
    rep['uncovered_s']=float((~covered).sum()/SR)
    # hf transient check in clean at shutter
    from scipy.signal import butter,sosfilt
    sos=butter(4,4000,'hp',fs=SR,output='sos')
    def hfmax(x,a,b): h=sosfilt(sos,x[a:b].mean(1)); return db(max(rms(h[i:i+1600]) for i in range(0,len(h)-1600,1600)))
    rep['hf_max_dB_published_at_shutter']=hfmax(s,a_sh-SR//5,a_sh+SR//2)
    rep['hf_max_dB_clean_at_shutter']=hfmax(clean,a_sh-SR//5,a_sh+SR//2)
    rep['hf_clean_neighbourhood_dB']=hfmax(clean,a_sh-3*SR,a_sh-SR)
    wavfile.write(P+f'clean-music/u{u}-score-clean-candidate.wav',SR,np.clip(clean*2**31,-2**31,2**31-1).astype(np.int32))
    out[u]=rep; print(json.dumps(rep,indent=1))
json.dump(out,open(P+'clean-music/envelope_fit.json','w'),indent=1)
