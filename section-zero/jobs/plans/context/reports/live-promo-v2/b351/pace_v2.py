import sys,re,subprocess,numpy as np
T="So speed needs its own direction, perpendicular to both. Can you find it?"
def syl(w):
    w=w.lower(); w=re.sub(r'[^a-z]','',w)
    if not w: return 0
    v=re.findall(r'[aeiouy]+',w); n=len(v)
    if w.endswith('e') and not w.endswith(('le','ee')) and n>1: n-=1
    return max(1,n)
N=sum(syl(w) for w in T.split())
for p in sys.argv[1:]:
    pcm=subprocess.run(['ffmpeg','-v','quiet','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    a=np.frombuffer(pcm,np.float32); dur=len(a)/16000
    sd=subprocess.run(['ffmpeg','-v','info','-i',p,'-af','silencedetect=noise=-35dB:d=0.05','-f','null','-'],capture_output=True,text=True).stderr
    sil=sum(float(x) for x in re.findall(r'silence_duration: ([0-9.]+)',sd))
    print(p,'dur',round(dur,3),'speech',round(dur-sil,3),'syl',N,'pace',round(N/(dur-sil),2))
