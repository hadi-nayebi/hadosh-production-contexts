import json,wave,sys,numpy as np
w=wave.open(sys.argv[1]);R=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).mean(1)/32768
r=json.load(open(sys.argv[2]))['music'];g=r['grid'];E=r['edits']
def db(a,b): s=x[int(a*R):int(b*R)]; return 10*np.log10(np.mean(s**2)+1e-12)
def spec(a,b):
    s=x[int(a*R):int(b*R)]; S=np.abs(np.fft.rfft(s*np.hanning(len(s)))); f=np.fft.rfftfreq(len(s),1/R)
    return 20*np.array([np.log10(S[(f>=lo)&(f<hi)].mean()+1e-9) for lo,hi in [(40,150),(150,400),(400,1000),(1000,2500),(2500,6000),(6000,11000)]])
def metr(t,h): return db(t-2,t-h)-db(t+h,t+2), np.abs(spec(t-2,t-h)-spec(t+h,t+2)).mean()
base=[metr(e['at']+(n-e['bars'][0])*g['bar_s'],0.25) for e in E for n in range(e['bars'][0]+1,e['bars'][1]) if 3<e['at']+(n-e['bars'][0])*g['bar_s']<len(x)/R-3]
bl=np.array(base); print('baseline downbeats n=%d |level| p50 %.2f p90 %.2f dB ; spectral p50 %.2f p90 %.2f dB'%(len(bl),np.median(abs(bl[:,0])),np.percentile(abs(bl[:,0]),90),np.median(bl[:,1]),np.percentile(bl[:,1],90)))
d=np.abs(np.diff(x))
for k,e in enumerate(E[1:],1):
    t=e['at'];h=e['xfade_beats']*g['beat_s']/2;L,Sd=metr(t,h)
    loc=d[int((t-0.05)*R):int((t+0.05)*R)].max();ref=np.percentile(d[int((t-3)*R):int((t+3)*R)],99.9)
    print(f"join {k} at {t:8.3f} bars {E[k-1]['bars'][1]}->{e['bars'][0]} seam {e.get('seam')} xf {e['xfade_beats']}b level {L:+.2f} dB spectral {Sd:.2f} dB click {'YES' if loc>ref*2 else 'no'} grid_err {abs((t-g['downbeat_s'])/g['bar_s']-round((t-g['downbeat_s'])/g['bar_s']))*g['bar_s']*1000:.2f} ms")
