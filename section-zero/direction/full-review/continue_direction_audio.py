"""Replace approved Direction reads over their recovered original music."""
from pathlib import Path
from itertools import zip_longest
import json
import av
import numpy as np
from scipy.io import wavfile
from dryfit import read_audio, subtract, source_refs, spec
from repair_848 import RATE, AAC, pcm, ff

ROOT=Path(__file__).resolve().parent
ORIGINAL=ROOT/'Section-Zero-Direction-Approved-Picture-Review.mp4'
BEATS=((30,),(68,69,70),(87,88,89))
ONSET={30:.27,68:.17,69:.21,70:.21,87:.30,88:.45,89:1.28}
FINAL_WORD={30:'way',68:'last',69:'age',70:'clusters',87:'too',88:'direction',89:'idea'}

def normalize(s):
    return ''.join(c for c in s.lower() if c.isalpha())

def level(x):
    active=np.abs(x)>=max(.008,np.max(np.abs(x))*.10)
    return np.sqrt(np.mean(x[active]**2))

def voice(n,asr):
    file=ROOT/'cont-takes'/f'{n}.wav'
    dry=read_audio(file).mean(1).copy()
    words=asr[str(n)]
    end=next(i for i,x in reversed(list(enumerate(words))) if normalize(x['word'])==FINAL_WORD[n])
    tail={30:.03,87:.00,89:.015}.get(n,.080)
    stop=words[end]['end']+tail
    if end+1<len(words):
        stop=min(stop,max(words[end]['end'],words[end+1]['start']-.015))
    a,b=0,min(len(dry),round(stop*RATE))
    nfade=220
    dry=dry[a:b]
    dry[:nfade]*=np.linspace(0,1,nfade)
    dry[-nfade:]*=np.linspace(1,0,nfade)
    onset=ONSET[n]
    beat=spec[str(n)]
    assert onset+len(dry)/RATE<=beat['end']-beat['start']-.12,(n,len(dry)/RATE,onset)
    cues=[dict(word=w['word'],start=beat['start']+onset+w['start'],
             end=beat['start']+onset+w['end']) for w in words[:end+1]]
    return dry,cues

def mix(timeline):
    asr=json.loads((ROOT/'cont-asr.json').read_text())
    out=[]
    cue_table={}
    for part in BEATS:
        a=int(np.floor(spec[str(part[0])]['start']*RATE/AAC))*AAC
        b=int(np.ceil(spec[str(part[-1])]['end']*RATE/AAC))*AAC
        old=pcm(ORIGINAL,a,b)
        revised=old.copy()
        for n in part:
            beat=spec[str(n)]
            lo,hi=[round(beat[k]*RATE)-a for k in ('start','end')]
            room=revised[lo:hi]
            raw=read_audio(source_refs[n]).mean(1)
            shift,corr,gain=subtract(room,raw[:,None])
            assert corr>.970 and .58<gain<1.26,(n,shift,corr,gain)
            # Remove only the registered old voice, leaving the original stereo score.
            left=max(0,shift)
            right=min(len(room),shift+len(raw))
            stem=raw[left-shift:right-shift]
            edge=np.ones(len(stem))
            edge[:120]=np.linspace(0,1,120)
            edge[-120:]=np.linspace(1,0,120)
            cancel=(stem*edge*gain).astype('f4')
            room[left:right]-=cancel[:,None]
            residual=room[left:right].mean(1)
            print('old stem',n,round(corr,4),'residual RMS',round(float(np.std(residual)),4),flush=True)
            # When the old take's encode leaves a small center residue, bound it
            # only during its original utterance. The stereo difference is retained.
            if np.std(residual)>.0075:
                from scipy.ndimage import uniform_filter1d
                side=np.abs(room[left:right,0]-room[left:right,1])*.5
                center_rms=np.sqrt(uniform_filter1d(residual**2,2048,mode='nearest'))
                side_rms=np.sqrt(uniform_filter1d(side**2,2048,mode='nearest'))
                limit=np.maximum(.0055,2.8*side_rms)
                mask=np.minimum(1,limit/np.maximum(.0001,center_rms))
                room[left:right]-=(residual*(1-mask))[:,None]
            take,cues=voice(n,asr)
            wanted=np.clip(level(cancel),.054,.136)
            take=take*min(.76/max(.01,np.max(abs(take))),wanted/level(take))
            aa=round(ONSET[n]*RATE)
            room[aa:aa+len(take)]+=take[:,None]
            cue_table[n]=cues
        # Use unchanged audio at the packet edges of each edit.
        margin=384
        taper=np.linspace(0,1,margin)[:,None]
        revised[:margin]=old[:margin]*(1-taper)+revised[:margin]*taper
        revised[-margin:]=old[-margin:]*taper+revised[-margin:]*(1-taper)
        assert np.max(np.abs(revised))<.98
        source=ROOT/f'cont-audio-{part[0]}.wav'
        wavfile.write(source,RATE,revised.astype('f4'))
        target=source.with_suffix('.m4a')
        ff('-y','-i',source,'-c:a','aac','-b:a','256k',target)
        out.append((a,b,target))
    timeline.write_text(json.dumps(cue_table,indent=2))
    return out

def commit_audio(source,patches,target):
    with av.open(source) as src,av.open(target,'w',options={'movflags':'+faststart'}) as out:
        video,audio=src.streams.video[0],src.streams.audio[0]
        streams=[out.add_stream_from_template(x) for x in (video,audio)]
        mapping={}
        for a,b,path in patches:
            with av.open(path) as fresh:
                st=fresh.streams.audio[0]
                assert st.codec_context.extradata==audio.codec_context.extradata
                for p in fresh.demux(st):
                    if p.pts is None or not 0<=p.pts<b-a:continue
                    p.pts+=a
                    p.dts+=a
                    mapping[p.pts]=p
        assert len(mapping)==sum((b-a)//AAC for a,b,_ in patches)
        for p in src.demux(video,audio):
            if p.dts is None:continue
            i=int(p.stream.index==audio.index)
            if i and p.pts in mapping:
                duration=p.duration
                p=mapping.pop(p.pts)
                p.duration=duration
            p.stream=streams[i]
            out.mux(p)
        assert not mapping
    for k in ('video','audio'):
        with av.open(source) as a,av.open(target) as b:
            ast,bst=[getattr(p.streams,k)[0] for p in (a,b)]
            for p,q in zip_longest(a.demux(ast),b.demux(bst)):
                assert p is not None and q is not None
                assert (p.pts,p.dts,p.duration)==(q.pts,q.dts,q.duration)
                if p.pts is None:continue
                if k=='video' or not any(lo<=p.pts<hi for lo,hi,_ in patches):
                    assert bytes(p)==bytes(q)

if __name__=='__main__':
    import sys
    picture=Path(sys.argv[1]) if len(sys.argv)>1 else ORIGINAL
    destination=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'cont-voice-master.mp4'
    commit_audio(picture,mix(ROOT/'cont-cues.json'),destination)
