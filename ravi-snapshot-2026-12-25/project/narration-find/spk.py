import numpy as np,subprocess,sys,glob
def ld(p,s=0,t=30):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-i',p,'-t',str(t),'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
def mfcc(x):
    n=512;h=160;w=np.hanning(n)
    fr=np.lib.stride_tricks.sliding_window_view(x,n)[::h]*w
    S=np.abs(np.fft.rfft(fr,axis=1))**2
    f=np.linspace(0,8000,S.shape[1]);mel=lambda f:2595*np.log10(1+f/700)
    m=np.linspace(mel(60),mel(7600),42);hz=700*(10**(m/2595)-1)
    fb=np.array([np.clip(np.minimum((f-hz[i])/(hz[i+1]-hz[i]),(hz[i+2]-f)/(hz[i+2]-hz[i+1])),0,None) for i in range(40)])
    E=np.log(S@fb.T+1e-10); e=E.mean(1); E=E[e>np.percentile(e,40)]
    from numpy.fft import fft
    k=np.arange(40);D=np.cos(np.pi/40*(k[:,None]+0.5)*np.arange(1,20)[None])
    C=E@D; return np.concatenate([C.mean(0),C.std(0)])
import os
U=os.path.expanduser('~/workspace/projects/section-zero-blender/unit6-ravi-v1/work/audio/u6-v1-voice.wav')
P1='repo/codex_direction-blender-opening/section-zero/muse-polish/system/scenes/assets/audio/voice/placeholder-ravi/'
clone=[(U,0),(U,30),('fal-urls/0ab4181a_atRNYPzccMU1kyymyQ7XD_approved-unit-one-voice.mp3',0)]+[(f,0) for f in sorted(glob.glob('drive/arcv4/*.wav'))[:6]]+[(f,0) for f in sorted(glob.glob('fal-urls/0ab4f*.wav'))[:4]]
ph=[(f,0) for f in sorted(glob.glob(P1+'*.wav'))]+[(f,0) for f in sorted(glob.glob('repo/*/**/placeholder-ravi/*.wav',recursive=True))[:8]]
test=[('drive/unit07-narration-exec1211.mp3',0),('drive/unit07-narration-exec1211.mp3',30)]+[(f,0) for f in sorted(glob.glob('repo/codex_direction-decision-records/section-zero/direction/final-editable/assets/narration/B0[6-9]*.wav'))[:5]]+[('/tmp/Unit9.wav',0)]
V=lambda L:np.array([mfcc(ld(f,s)) for f,s in L])
C,Pm,T=V(clone),V(ph),V(test)
mu=np.vstack([C,Pm]).mean(0);sd=np.vstack([C,Pm]).std(0)+1e-6
z=lambda A:(A-mu)/sd
cc,pc=z(C).mean(0),z(Pm).mean(0)
def d(a,b): return np.linalg.norm(a-b)
print('n clone',len(C),'n placeholder',len(Pm))
for name,A in [('clone',C),('placeholder',Pm),('TEST u7 mp3',T)]:
    for v in z(A): print(name, 'dist->clone %.1f  dist->placeholder %.1f'%(d(v,cc),d(v,pc)))
