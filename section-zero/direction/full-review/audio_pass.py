"""Assemble the three releases and replace revised narration over their original score."""
from pathlib import Path
import re, json, subprocess as sp, numpy as np
from scipy.signal import correlate, resample_poly
from scipy.io import wavfile

D=Path(__file__).resolve().parent
S=48000
SPEC=json.loads((D/'spec.json').read_text())
def tc(v):
    a,b=v.split(':')
    return int(a)*60+float(b)
def frame(v): return round(tc(v)*30)
B={int(k):(frame(v['start']),frame(v['end'])) for k,v in SPEC['beats'].items()}
SOURCE=[('opening',0,9137),('recent',0,4539),('prior',4551,13195)]
N=sum(b-a for _,a,b in SOURCE)
SEL={int(k):v for k,v in SPEC['newScript'].items()}
VOICE_IN={1:.10,7:.20,10:.13,11:.26,18:.20,30:.19,49:.22,51:.23,52:.21,62:.20,68:.16,69:.20,70:.20,79:.22,83:.26,84:.20,85:.23,86:.18,87:.25,88:.40,90:.30,91:.27}
def run(args): return sp.check_output(['ffmpeg','-v','error','-nostdin',*map(str,args)])
def pcm(f,start=0,end=None,mono=False,af=None):
    args=['-i',f]+([] if end is None else ['-t',f'{end-start:.8f}'])
    if start: args=['-ss',f'{start:.8f}']+args
    if af: args+=['-af',af]
    return np.frombuffer(run([*args,'-vn','-ac','1' if mono else '2','-ar',S,'-f','f32le','-']),'<f4').reshape(-1,1 if mono else 2).copy()
def channel_fit(full,old):
    side=(old[:,0]-old[:,1]).astype(np.float64)
    if np.std(side)<.00005:
        return np.zeros_like(old),0.,0
    def sub(x):return resample_poly(x,1,8)
    r=sub(side)
    target=full[:,0]-full[:,1]
    cache=channel_fit.cache
    if cache is None:
        target6=sub(target)
        channel_fit.cache=(target6, np.r_[0,np.cumsum(target6.astype('f8')**2)])
    target6, energy=channel_fit.cache
    powers=np.maximum(1e-9,energy[len(r):]-energy[:-len(r)])
    corr=correlate(target6,r,mode='valid',method='fft')/np.sqrt(powers*np.sum(r*r))
    candidates=np.argpartition(corr,-3)[-3:]
    idx=max((int(n)*8+j for n in candidates for j in range(-8,9) if 0<=n*8+j<=len(target)-len(side)),
       key=lambda q: float(target[q:q+len(side)]@side)/max(.001,np.linalg.norm(target[q:q+len(side)])))
    fit=target[idx:idx+len(side)]
    gain=(fit@side)/max(1e-10,fit@fit)
    strength=(fit@side)/max(1e-10,np.linalg.norm(fit)*np.linalg.norm(side))
    center=full[idx:idx+len(side)].mean(1)*gain if strength>.38 else np.zeros_like(side)
    return np.column_stack((center+side*.5,center-side*.5)).astype('f4'),float(strength),idx
channel_fit.cache=None

def silence_crop(x):
    w=480
    env=np.sqrt(np.mean(x[:len(x)//w*w].reshape(-1,w)**2,axis=1))
    tone=np.flatnonzero(env>max(.002,env.max()*.035))
    if not len(tone): raise ValueError('Empty speech')
    return max(0,tone[0]*w-2160),min(len(x),(tone[-1]+1)*w+3360)
def amplitude(x):
    v=np.abs(x)
    return float(np.sqrt(np.mean(x[v>.10*v.max()]**2)))
def soundtrack():
    seq=[]
    for name,a,b in SOURCE:
        v=pcm(D/'in'/f'{name}.mp4',a/30,b/30)
        need=(b-a)*1600
        seq.append(np.pad(v,((0,max(0,need-len(v))),(0,0)))[:need])
    audio=np.concatenate(seq)
    score=pcm(D/'earlier/score.mp3',af='highpass=f=48,equalizer=f=1600:t=o:w=1.5:g=-2')
    boundary=sorted(SEL)
    # Combine adjacent audio slots so no residual hard join survives between takes.
    groups=[]
    for k in boundary:
        if groups and k==groups[-1][-1]+1:groups[-1].append(k)
        else:groups.append([k])
    rows={}
    transcription=json.loads((D/'recognition.json').read_text()) if (D/'recognition.json').exists() else {}
    inserts=[]
    for g in groups:
        x0=B[g[0]][0]*1600
        x1=B[g[-1]][1]*1600
        old=audio[x0:x1].copy()
        bed,quality,where=channel_fit(score,old)
        print('bed',g,round(quality,3),round(where/S,3),flush=True)
        # The side-only fallback leaves the original quiet stereo bed intact
        # when a filtered bed excerpt cannot be confidently registered.
        if quality<.58:
            bed=(old-old.mean(axis=1,keepdims=True))*.80
        reference=np.clip(amplitude(old.mean(1)),.062,.16)
        pad=min(1800,len(bed)//12)
        w=np.linspace(0,1,pad)[:,None]
        bed[:pad]=old[:pad]*(1-w)+bed[:pad]*w
        bed[-pad:]=bed[-pad:]*(1-w)+old[-pad:]*w
        for k in g:
            lo,hi=B[k]
            raw=pcm(D/'voice'/f'{k}.wav',mono=True)[:,0]
            a,b=silence_crop(raw)
            if str(k) in transcription:
                words=transcription[str(k)]
                expected=re.sub(r'[^a-z0-9]','',SEL[k].lower().split()[-1])
                terminal={expected} | ({'yot','yacht'} if k==10 else set())
                for wi,word in enumerate(words):
                    if re.sub(r'[^a-z0-9]','',word['word'].lower())in terminal and word['end']>0.74*(b/S):
                        next_word=words[wi+1] if wi+1<len(words) else None
                        guard=(min(word['end']+.105,max(word['end'],next_word['start']-.035))
                               if next_word else word['end']+.12)
                        b=min(b,round(guard*S))
                        break
            delay=VOICE_IN[k]
            take=raw[a:b].copy()
            srcframes=hi-lo
            extra=max(0,int(np.ceil((delay+len(take)/S+.34)*30))-srcframes)
            gain=min(.78/max(.001,np.abs(take).max()),reference/max(.001,amplitude(take)))
            take*=gain
            taper=np.linspace(0,1,600)
            take[:600]*=taper
            take[-600:]*=taper[::-1]
            n=srcframes*1600
            pos=lo*1600-x0
            va=round(delay*S)
            takebed=bed[pos:pos+n].copy()
            if extra:
                tail=takebed[max(0,len(takebed)-24000):]
                seed=np.pad(tail,((0,extra*1600),(0,0)),mode='reflect')[-extra*1600:]
                if len(seed)>1600:
                    fade=np.linspace(0,1,800)[:,None]
                    seed[-800:]=seed[-800:]*(1-fade)+takebed[-800:]*fade
                takebed=np.concatenate((takebed,seed))
            takebed[va:va+len(take)]+=take[:,None]
            inserts.append((lo*1600,hi*1600,takebed))
            rows[k]=dict(line=SEL[k],start=lo/30,seconds=(srcframes+extra)/30,source_seconds=srcframes/30,
                         delay=delay,crop=a/S,frames_added=extra,duration=len(take)/S)
            if str(k) in transcription:
                rows[k]['words']=[dict(word=w['word'],start=delay+w['start']-a/S,end=delay+w['end']-a/S)
                                   for w in transcription[str(k)] if w['end']<=b/S+.02]
    pieces=[]
    end=0
    for a,b,track in inserts:
        pieces.extend((audio[end:a],track))
        end=b
    pieces.append(audio[end:])
    output=np.concatenate(pieces)
    wavfile.write(D/'mix.wav',S,np.int16(np.rint(np.clip(output,-.99,.99)*32767)))
    (D/'mix_clock.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':soundtrack()
