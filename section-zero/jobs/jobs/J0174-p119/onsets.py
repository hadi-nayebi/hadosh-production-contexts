import json,subprocess,numpy as np,sys,os
D=os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt/system/scenes/assets/audio/voice/placeholder-ravi/')
A=json.load(open('align.json')); hop=0.005
def env(f):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    n=int(48000*hop); w=int(48000*0.02)
    return np.array([np.sqrt(np.mean(a[max(0,i*n-w//2):i*n+w//2]**2)+1e-12) for i in range(len(a)//n)])
def onset(clip,word,k=0):
    E=env(D+clip+'_voice.wav'); ws=[w for w in A[clip] if w[0].lower().strip('.,?').startswith(word)]
    w,s,e=ws[k]; i0=max(0,int((s-0.12)/hop)); i1=int((s+0.12)/hop); ie=int((e+0.05)/hop)
    v=i0+int(np.argmin(E[i0:i1])); pk=E[v:ie].max(); lo=E[v]
    j=v+int(np.argmax(E[v:ie]>lo+0.3*(pk-lo)))
    return round(j*hop,3), s
for clip,word,k in [('B082a','ball',0),('B082c','ball',0)]:
    print(clip,word,onset(clip,word,k))
