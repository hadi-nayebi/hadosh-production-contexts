# voice-over-music during speech, 0..T: renders non-music clips (gain, fades) and compares 400 ms RMS windows to the music stem
import sys,json,pathlib,subprocess,wave,numpy as np
sp=pathlib.Path(sys.argv[1]).resolve(); mus=sys.argv[2]; T=float(sys.argv[3]); R=24000
sys.path.insert(0,str(sp.parent.parent.parent/'system/capture')); import scene_include
spec=scene_include.load(sp); N=int(T*R); V=np.zeros(N)
for c in spec['audio']:
    if c.get('asset')=='workshop-score' or c['time'][0]>=T: continue
    src=sp.parent/spec['assets'][c['asset']]['src']; ta,tb=c['time']; tb=min(tb,T)
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(c.get('sourceStart',0)),'-i',str(src),'-t',str(tb-ta),'-ac','1','-ar',str(R),'-f','f32le','-']),np.float32)
    i=int(ta*R); n=min(len(x),N-i); V[i:i+n]+=x[:n]*c.get('gain',1)
w=wave.open(mus); M=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).mean(1)/32768
assert w.getframerate()==R; M=M[:N]
W=int(0.4*R); r=[]
for i in range(0,N-W,W//2):
    v=10*np.log10(np.mean(V[i:i+W]**2)+1e-12); m=10*np.log10(np.mean(M[i:i+W]**2)+1e-12)
    if v>-45: r.append(v-m)
r=np.array(r); print(f"speech windows {len(r)}: voice-music p5 {np.percentile(r,5):.1f} p10 {np.percentile(r,10):.1f} median {np.median(r):.1f} dB; share <12 dB {np.mean(r<12)*100:.1f}%")
