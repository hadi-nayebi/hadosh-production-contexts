"""Recreate the final take, script and caption changes in an unpacked R8 tree.
Use the private session audio and the unchanged R7 archive as inputs.
"""
from pathlib import Path
import argparse, json, subprocess, wave
import numpy as np
from ingest09 import SR, captions, take, require, read, digest, script

HERE=Path(__file__).resolve().parent
LINE="Let's see what else we can calculate in English."
MARKS=[3.800,3.977,4.076,4.148,4.344,4.422,4.576,5.002,5.109,5.544]
def save(p,d):
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def closing(base,source):
    old=base/'filmwork/audio'
    spec=HERE.parent/'unit9-build/spec'
    require(old.resolve()!=HERE,'Use a separate R7 source')
    require(digest(old/'timing.json')=='d64536910e3adbdfeb161808e8d317781104a8127fed6bb4b86dfaa674a2ba04','Wrong timeline')
    require(digest(source)=='d12e154c6c31b8553968d071c260c5f8f7d7777c3933ff704b58aabcd061ec90','Wrong recording')
    timing=read(old/'timing.json')
    approved=read(old.parent/'unit9-build/spec/approved.json')
    c=timing['cues'][-1]
    before=old/c['file']
    require(digest(before)=='4258ed1b5705de068476d5ffa9448dd21d8e6d006220b325f782f4459730a12f','Wrong cue')
    with wave.open(str(before),'rb') as f:
        require(f.getparams()[:4]==(1,3,SR,466320),'Unexpected take format')
        raw=np.frombuffer(f.readframes(f.getnframes()),'u1').reshape(-1,3)
    data=np.column_stack((np.zeros(len(raw),dtype='u1'),raw)).copy().view('<i4').ravel()>>8
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(source),'-ac','1','-ar',str(SR),'-f','f64le','-']),'<f8')
    anchor=round(c['words'][22]['start']*SR)
    origin=anchor-round(MARKS[0]*SR)
    a,b=round(3.510*SR),round(5.710*SR)
    pos=origin+a-c['file_start_sample']
    # Level the final read against the preceding sentence. Round only transient peaks.
    v=x[a:b]*10**(.2/20)
    knee,cap=.65,.755
    high=abs(v)>knee
    v[high]=np.sign(v[high])*(knee+(cap-knee)*np.tanh((abs(v[high])-knee)/(cap-knee)))
    w=.5-.5*np.cos(np.linspace(0,np.pi,round(.025*SR)))
    v[:len(w)]=v[:len(w)]*w+data[pos:pos+len(w)]/2**23*(1-w)
    v[-round(.032*SR):]*=.5+.5*np.cos(np.linspace(0,np.pi,round(.032*SR)))
    data[pos:]=0
    data[pos:pos+len(v)]=np.rint(v*2**23).astype('<i4')
    audio=take(HERE/c['file'],data)
    require(audio[:pos*3]==raw[:pos].tobytes(),'Earlier audio changed')
    spans=[(origin+round(m*SR))/SR for m in MARKS]
    c['words']=c['words'][:22]+[dict(word=s,start=l,end=r) for s,l,r in zip(LINE.split(),spans[:-1],spans[1:],strict=True)]
    c['end']=spans[-1]
    c['text']=approved['cues'][-1]['text']=' '.join(z['word'] for z in c['words'])
    require(script(timing)==script(approved),'Approved text mismatch')
    for path in [HERE/'timing.json',spec/'timing.json']:save(path,timing)
    save(spec/'approved.json',approved)
    srt=captions(timing['cues'])
    require(srt.split('\n\n')[:-1]==(base/'Unit-09.srt').read_text().split('\n\n')[:-1],'Earlier captions changed')
    (HERE.parents[1]/'Unit-09.srt').write_text(srt,encoding='utf-8')
    print('Crossfade at',pos+c['file_start_sample'],'anchor',anchor,'peak treatment',high.sum(),'of',len(high),'samples')
    print(srt.split('\n\n')[-1])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('r7',type=Path)
    p.add_argument('recording',type=Path)
    a=p.parse_args()
    closing(a.r7,a.recording)
