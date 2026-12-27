# Proof-only audio (NOT a deliverable): v6 voice stem with 10 f of its own room tone inserted after f2944 (G6),
# plus the v2 music bed as one continuous slice. Mixed voice+bed like v2 (no extra gain). Clip = frames 2820..3105.
import subprocess, numpy as np, sys
SR=48000; SPF=1600
def rd(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout
    return np.frombuffer(raw,'f4').reshape(-1,2).copy()
A='/home/hatch/workspace/projects/section-zero-blender/'
v=rd(A+'unit5-ravi-v2/work/audio/u5-v2-voice.wav'); b=rd(A+'clean-music/units/u5-clean-bed.wav')
cut=2944*SPF; tone=v[2938*SPF+400:2938*SPF+400+10*SPF].copy()
x=np.arange(len(tone))[:,None]; fx=480
tone[:fx]*=np.sqrt(x[:fx]/fx); tone[-fx:]*=np.sqrt((fx-x[:fx][::-1])/fx)
v2=np.concatenate([v[:cut],tone,v[cut:]])
s0=2819*SPF; n=(3105-2819)*SPF
vv=v2[s0:s0+n]; bb=b[s0:s0+n]
if len(bb)<n: bb=np.concatenate([bb,np.zeros((n-len(bb),2),'f4')])
m=vv+bb
open(sys.argv[1],'wb').write(m.astype('f4').tobytes())
print('proof audio', len(m)/SR)
