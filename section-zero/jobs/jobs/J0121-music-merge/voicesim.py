"""J0121 measurement only: numpy render of the scene's plain clips (voice + shutter) like audio.js (gain x fades, sourceStart). 48 kHz stereo int16."""
import sys,pathlib,subprocess,numpy as np,wave
sp=pathlib.Path(sys.argv[1]).resolve(); out=sys.argv[2]; R=48000
sys.path.insert(0,str(sp.parent.parent.parent/'system/capture')); import scene_include
s=scene_include.load(sp); dur=s['duration']; Y=np.zeros((int(dur*R)+1,2),np.float32)
cache={}
for c in s['audio']:
    if c.get('asset')=='workshop-score': continue
    src=sp.parent/s['assets'][c['asset']]['src']
    if src not in cache: m_=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-ar',str(R),'-f','f32le','-']),np.float32); ch=int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=channels','-of','csv=p=0',str(src)]).split()[0]); cache[src]=np.repeat(m_[:,None],2,1) if ch==1 else m_.reshape(-1,ch)[:,:2]  # mono -> both channels at full level (Web Audio 'speakers' upmix; ffmpeg -ac 2 would apply -3 dB)
    X=cache[src]; a,b=c['time']; i0=int(round(a*R)); n=int(round((b-a)*R)); j0=int(round(c.get('sourceStart',0)*R))
    seg=X[j0:j0+n].copy(); n=len(seg); t=np.arange(n)/R; d=n/R
    lin=c.get('fadeCurve')=='linear'; sh=(lambda x: np.clip(x,0,1)) if lin else (lambda x: np.sin(np.pi/2*np.clip(x,0,1)))
    e=np.full(n,c.get('gain',1.0),np.float32)
    if c.get('fadeIn'): e*=sh(t/min(c['fadeIn'],d))
    if c.get('fadeOut'): e*=sh((d-t)/min(c['fadeOut'],d))
    m=min(n,len(Y)-i0); Y[i0:i0+m]+=seg[:m]*e[:m,None]
with wave.open(out,'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(Y,-1,1)*32767).astype('<i2').tobytes())
print(out,'clips',len([c for c in s['audio'] if c.get('asset')!='workshop-score']),'peak',float(np.abs(Y).max()))
