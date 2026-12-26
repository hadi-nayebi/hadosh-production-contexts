import numpy as np, json, sys
sys.argv=[sys.argv[0]]; exec(open('envelope_fit.py').read().split("out={}")[0])
def shift(x,d):
    n=len(x)+256; X=np.fft.rfft(np.vstack([x,np.zeros((256,x.shape[1]))]),axis=0)
    f=np.fft.rfftfreq(n); return np.fft.irfft(X*np.exp(-2j*np.pi*f*d)[:,None],n=n,axis=0)
res={}
for u,sc,segs,sh in [(4,'04/u4-score.wav',[(0,None,118.5914375)],23.33423),(3,'03/u3-score.wav',[(0,103.4,135.7333333333)],99.06756)]:
    s=rd(P+'unit1-final/work/snd/'+sc)
    t0,t1,off=segs[0]; a=0; b=len(s) if t1 is None else int(t1*SR); o=int(round(off*SR))
    seg=s[a:b]; r=SRC[a+o:b+o]; A=int(round(sh*SR)); best=None
    for d in np.arange(-1.5,1.51,0.125):
        x=shift(SFX,d)
        # alternate: fit envelope on score-minus-sfx, then sfx gain
        h=np.array([0.345,0.344])
        for it in range(3):
            y=seg.copy(); L=min(len(x),b-A); y[A:A+L]-=x[:L]*h
            g=fit_env(y,r,np.ones(len(y),bool))
            w=(seg-g[:,None]*r)[A:A+L]
            h=np.array([(w[:,c]*x[:L,c]).sum()/(x[:L,c]**2).sum() for c in range(2)])
        e=seg-g[:,None]*r; e[A:A+L]-=x[:L]*h
        win=rms(e[A-SR//10:A+L]); tot=rms(e)
        if best is None or win<best[0]: best=(win,d,h,tot,g,x,L)
    win,d,h,tot,g,x,L=best
    clean=g[:,None]*r
    sos=butter(4,4000,'hp',fs=SR,output='sos') if False else None
    res[u]={'onset_sample':A,'subsample_shift':float(d),'sfx_gain':h.round(5).tolist(),'resid_in_shutter_window_dB':db(win),'resid_whole_segment_dB':db(tot),'score_level_dB':db(rms(seg))}
    print(u,res[u])
    np.save(f'/tmp/cm/g{u}.npy',g)
    full=rd(P+'unit1-final/work/snd/'+sc).copy(); full[a:b]=clean  # unit3: rest replaced later
    wavfile.write(P+f'clean-music/u{u}-clean-part.wav',SR,np.clip(full*2**31,-2**31,2**31-1).astype(np.int32))
json.dump(res,open(P+'clean-music/joint_fit.json','w'),indent=1)
