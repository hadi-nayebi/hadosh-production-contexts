import wave,numpy as np,json,sys,pathlib
sys.path.insert(0,'wt/system/capture'); import scene_include
def rd(p):
    w=wave.open(p);R=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).mean(1)/32768;return x,R
br,R=rd('browser24.wav'); npd,_=rd('duck_np.wav'); old,_=rd('live_old.wav')
s=scene_include.load(pathlib.Path('wt/system/scenes/section-zero-b001-035.final.json').resolve())
spans=[(c['time'][0],c['time'][1]) for c in s['audio'] if str(c.get('id','')).startswith(('voice','line')) or 'voice' in str(c.get('asset',''))]
print('voice clips',len(spans))
W=0.4
def db(x,a): seg=x[int(a*R):int((a+W)*R)]; return 10*np.log10(np.mean(seg**2)+1e-12)
def busy(a): return any(s0-0.3<a+W and a<s1+0.3 for s0,s1 in spans)
n=min(len(br),len(npd))/R
d=[db(br,a)-db(npd,a) for a in np.arange(1,n-1,W) if db(npd,a)>-70]
print('browser vs numpy stem: median %.2f dB p5 %.2f p95 %.2f (n=%d)'%(np.median(d),np.percentile(d,5),np.percentile(d,95),len(d)))
pz=[];sp=[]
for a in np.arange(1,239.5,W):
    if db(old,a)<-70 or db(br,a)<-70: continue
    (sp if busy(a) else pz).append(db(br,a)-db(old,a))
for k,v in (('pauses',pz),('under speech',sp)):
    v=np.array(v);print(f'0-240 new minus live, {k}: n={len(v)} median {np.median(v):+.2f} dB p90 {np.percentile(v,90):+.2f} max {v.max():+.2f} ; windows louder than live by >1 dB: {np.mean(v>1)*100:.1f}%')
# whole film pause level vs 0-240 pause level
pzw=[db(br,a) for a in np.arange(1,n-1,W) if not busy(a)]
print('music level in pauses (dBFS rms 400ms): 0-240 median %.1f ; 240-end median %.1f ; 240-end p90 %.1f ; live 0-240 pauses median %.1f'%(
 np.median([db(br,a) for a in np.arange(1,239.5,W) if not busy(a)]), np.median([db(br,a) for a in np.arange(240,n-1,W) if not busy(a)]),
 np.percentile([db(br,a) for a in np.arange(240,n-1,W) if not busy(a)],90), np.median([db(old,a) for a in np.arange(1,239.5,W) if not busy(a) and db(old,a)>-70])))
print('louder-than-live windows (0-240):')
for a in np.arange(1,239.5,W):
    if db(old,a)<-70: continue
    d_=db(br,a)-db(old,a)
    if d_>1.5: print(f'  {a:7.1f}s {"speech" if busy(a) else "PAUSE "} new {db(br,a):6.1f} live {db(old,a):6.1f} diff {d_:+5.1f}')
