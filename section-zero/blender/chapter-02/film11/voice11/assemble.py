"""Rebuild Unit 7 voice clips and timing from the chosen takes. Run from any directory with Python, NumPy and FFmpeg. No audio generation or network required."""
from pathlib import Path
import wave,json,hashlib,subprocess,shutil
import numpy as np
base=Path(__file__).resolve().parent
raw=base/'raw'
R=48000
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
takes={q['k']:q for q in read(raw/'metadata.json')}
inherited={int(q['path'][:2]):q for q in read(raw/'source.json')}
lines=read(base/'timing.json')['intervals']
# Estimated low-energy centers inside the unprocessed recordings, and added seconds.
# Place edits between words. Sample rates, pitch and voice speed are unchanged.
edits={
1:[(.90,.5),(1.76,.47),(2.48,.48)],
2:[(1.85,.62)],
3:[(1.93,.44)],
4:[(2.17,.47)],
5:[(.93,.14),(2.62,.84),(3.13,.23)],
6:[(2.90,.39),(4.34,.38)],
7:[(1.52,.60),(3.53,.34)],
8:[(1.78,.74),(3.96,.57)],
9:[(2.23,.35)],
10:[(1.80,.36),(3.40,.56)],
12:[(1.90,.27),(3.50,.69)],
13:[(.94,.22),(1.45,.44),(2.17,.39)],
18:[(2.17,.38),(3.69,.25)],
19:[(2.85,.65),(4.60,.71)],
20:[(.94,.08)],
21:[(1.92,.16),(3.28,.49),(4.25,.44)]
}
onsets=[0,5.5,10.98,15.45,20.3,28,36.03,43.38,52.12,58.46,66,67.8,75.37,81,86,89.85,95.17,100.6,106.8,116.40,121.2,129.5]
def clip(path,pauses):
    # Same active-level normalization, head and tail windows, and soft peak knee as R6.
    buf=subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(path),'-ac','1','-ar',str(R),'-f','s16le','-'])
    a=np.frombuffer(buf,'<i2').astype('f')/32768.
    for centre,duration in reversed(pauses):
        n=round(centre*R)
        w=a[n-3360:n+3360].reshape(-1,480)
        p=n-3360+int(np.argmin((w*w).mean(axis=1)))*480+240
        assert max(abs(a[p-120:p+120]))<.032,(path,centre)
        a[p-240:p]*=np.linspace(1,0,240)
        a[p:p+240]*=np.linspace(0,1,240)
        a=np.insert(a,p,np.zeros(round(R*duration),dtype='f'))
    e=(a[:len(a)//480*480].reshape(-1,480)**2).mean(axis=1)
    ii=np.flatnonzero(e>10**(-42/10))
    level=10*np.log10(e[ii].mean())
    a*=10**((-16.55-level)/20)
    high=abs(a)>.64
    a[high]=np.sign(a[high])*(.64+.129*np.tanh((abs(a[high])-.64)/.129))
    head=int(ii[0]*480); tail=int(ii[-1]+1)*480
    left=max(0,head-4200);right=min(len(a),tail+5400)
    a=a[left:right]
    a[:600]*=np.linspace(0,1,600); a[-900:]*=np.linspace(1,0,900)
    return np.rint(a*32768).astype('<i2'),head-left,right-tail
def build():
    cues=[]
    for i,(spec,t) in enumerate(zip(lines,onsets,strict=True),1):
        src=raw/f'{i:02d}.wav'
        dst=base/src.name
        record=inherited.get(i) or takes[i]
        assert hashfile(src)==record['sha256']
        if i in inherited:
            shutil.copyfile(src,dst)
            head,tail=record['lead_samples'],record['tail_samples']
        else:
            a,head,tail=clip(src,edits.get(i,[]))
            with wave.open(str(dst),'wb') as f:
                f.setparams((1,2,R,0,'NONE','not compressed')); f.writeframes(a.tobytes())
        with wave.open(str(dst),'rb') as f:
            assert (f.getnchannels(),f.getframerate(),f.getsampwidth())==(1,R,2)
            length=f.getnframes()
        start=round(t*R)-head
        end=start+length
        stop=(end-tail)/R
        gap=(onsets[i] if i<len(onsets) else 134)-stop
        print(f'{i:2d} {t:7.3f} {stop:7.3f}  gap {gap:5.3f}   {spec["line"][:25]}')
        cues.append(dict(name=spec['id'],text=spec['line'],path='voice11/'+dst.name,start=start/R,end=end/R,lead_samples=head,tail_samples=tail,sha256=hashfile(dst)))
    assert len(cues)==22
    assert all(b['start']>a['end']for a,b in zip(cues,cues[1:]))
    (base/'takes.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':build()
