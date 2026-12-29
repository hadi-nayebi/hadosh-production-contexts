"""Make a non-release performance guide. Keep all inputs and outputs private.

Automatic word marks locate the camera cues. Inspect the uncertainty list
and listen before preparing the scored master with sound_r3.py. Never
invent a gap inside voiced material. If a phrase runs on, keep it intact.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, math, wave
import numpy as np
import sound_r3 as r

def arrange(lines, runs):
    from sound_r3 import samples as S, require
    pieces, clips, cues, missed = [], [], [], []
    previous = cursor = 0
    for number,(x, rows) in enumerate(runs,1):
        shift=cursor
        left=0
        for j,spans in enumerate(rows):
            n=len(cues)
            start,end=spans[0][1],spans[-1][2]
            rest=r.rest(n,lines[n-1]['line'] if n else '')
            wait=max(0,previous+rest-start-shift)
            if n in (1,2):
                wait=max(wait,S(8.6 if n==1 else 9.6)-start-shift)
            cut=0
            if j and wait:
                try:
                    cut=r.split_at(x,rows[j-1][-1][2],start)
                except ValueError:
                    missed.append(lines[n]['id'])
                    wait=0
            if wait:
                if j:
                    pieces.append(x[left:cut])
                    clips.append(dict(take=number,source=[left,cut],at=left+shift))
                    left=cut
                pieces.append(np.zeros(wait,dtype='<f4'))
                shift+=wait
            words=[dict(word=w,start=(a+shift)/r.SR,end=(b+shift)/r.SR) for w,a,b in spans]
            cues.append(dict(id=lines[n]['id'],take=number,words=words,
                start=words[0]['start'],end=words[-1]['end'],insertedSamples=wait))
            previous=end+shift
        pieces.append(x[left:])
        clips.append(dict(take=number,source=[left,len(x)],at=left+shift))
        cursor=len(x)+shift
    require(len(cues)==83 and len(runs)==9,'Incomplete review')
    # A continuous opening sentence can need more time for the preceding pan.
    pad=max(0,S(8.6)-S(cues[1]['start']),S(9.6)-S(cues[2]['start']))
    if pad:
        pieces.insert(0,np.zeros(pad,dtype='<f4'))
        for clip in clips: clip['at']+=pad
        for cue in cues:
            for item in [cue,*cue['words']]:
                for k in ('start','end'): item[k]=(S(item[k])+pad)/r.SR
        cues[0]['insertedSamples']+=pad
        previous+=pad
        cursor+=pad
    total=math.ceil(max(cursor,previous+S(1.6))/r.SPF)
    pieces.append(np.zeros(total*r.SPF-cursor,dtype='<f4'))
    audio=np.concatenate(pieces)
    require(len(audio)==total*r.SPF,'Wrong review duration')
    for n,(original,_) in enumerate(runs,1):
        done=0
        for c in (c for c in clips if c['take']==n):
            a,b=c['source']
            i=c['at']
            require(a==done and a<b and np.array_equal(audio[i:i+b-a],original[a:b]),
                    'Source sample discontinuity')
            done=b
        require(done==len(original),'Missing take tail')
    return audio,cues,clips,missed

def read_inputs(lines,takes,marks):
    runs,sources=[],[]
    k=0
    for number,end in enumerate(r.ENDS,1):
        path=takes/f'{number:02}.wav'
        row=r.load(marks/f'{number:02}.review.json')
        sha=r.digest(path)
        r.require(row['mode']=='unverified_ctc_review' and sha==row['master_sha256'],
                  'Wrong source for timing suggestions')
        with wave.open(str(path),'rb') as wav:
            r.require(wav.getnchannels()==1 and wav.getsampwidth() in (2,3),'Expected mono PCM')
            count=round(wav.getnframes()*r.SR/wav.getframerate())
        raw=r.ff('-i',path.resolve(),'-map','0:a:0','-ar',r.SR,'-ac',1,'-f','f32le','-')
        x=np.frombuffer(raw,'<f4')
        r.require(abs(len(x)-count)<=1 and np.isfinite(x).all(),'Decode length')
        parts=[]
        it=iter(row['words'])
        stop=0
        for item in lines[k:end]:
            spans=[]
            for word in item['line'].split():
                mark=next(it,None)
                r.require(mark and word==mark['word'],'Word differs from the lock')
                a,b=r.samples(mark['start']),r.samples(mark['end'])
                r.require(stop<=a<b<=len(x) and np.max(abs(x[a:b]))>=.002,'Unsupported word')
                spans.append((word,a,b))
                stop=b
            parts.append(spans)
        r.require(next(it,None) is None,'Extra timing marks')
        runs.append((x,parts))
        sources.append(dict(take=number,sha256=sha,inspectEdges=row['inspect_edges'],
                       inspectWords=[j+1 for j,w in enumerate(row['words']) if w['flags']],
                       agreement=row['agreement'],sourceSamples=len(x)))
        k=end
    return runs,sources

def fixture():
    # Nonverbal calibration signals in nine variable-length blocks. A single
    # joined phrase deliberately has no zero crossing wide enough to cut.
    lines,runs=[],[]
    index=0
    for end in r.ENDS:
        chunks,rows=[],[]
        at=0
        while index<end:
            word='Pulse'
            lines.append(dict(id=f'D10.{index+1:03}',line=word))
            gap=0 if index==4 else r.samples(.14)
            chunks.append(np.zeros(gap,dtype='<f4'))
            at+=gap
            size=r.samples(2.2+.67*math.sin(index*.83))
            x=.06*np.sin(np.arange(size)*(.035+.001*index))
            chunks.append(x.astype('<f4'))
            rows.append([(word,at,at+size)])
            at+=size
            index+=1
        chunks.append(np.zeros(r.samples(.10),dtype='<f4'))
        runs.append((np.concatenate(chunks),rows))
    return lines,runs,[]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--fixture',action='store_true')
    for f in ('lock','takes','marks'):p.add_argument('--'+f,type=Path)
    a=p.parse_args()
    if a.output.exists():raise FileExistsError(a.output)
    if a.fixture:
        r.require(not (a.lock or a.takes or a.marks),'Do not mix test and project inputs')
        lines,runs,sources=fixture()
    else:
        r.require(a.lock and a.takes and a.marks,'Provide the lock, takes and review marks')
        lines=r.script(a.lock)
        runs,sources=read_inputs(lines,a.takes,a.marks)
    track,cues,clips,missed=arrange(lines,runs)
    if a.fixture:r.require(missed==['D10.005'],'Joined phrase was split')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=a.output.parent) as tmp:
        dest=Path(tmp)/'ready'
        dest.mkdir()
        levels=r.mix(dest,track,cues)
        frames=len(track)//r.SPF
        r.write(dest/'sources.json',dict(takes=sources,clips=clips,continuousJoins=missed,rate=1))
        r.write(dest/'speech.json',dict(mode='synthetic' if a.fixture else 'automatic timing review',
            approval=False,fps=r.FPS,totalFrames=frames,sampleRate=r.SR,paragraphs=cues,
            rawLockBlob=None if a.fixture else r.BLOB,levels=levels,mixSHA256=r.digest(dest/'mix.wav')))
        dest.rename(a.output)
    print('Preserved all samples from 9 inputs,',frames,'frames,',len(missed),'continuous phrase joins')

if __name__=='__main__':
    main()
