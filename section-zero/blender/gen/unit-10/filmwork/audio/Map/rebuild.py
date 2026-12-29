#!/usr/bin/env python3
"""Rebuild and verify this temporary voice-only study with Python 3.11 and FFmpeg."""
import argparse, hashlib, io, json, subprocess as sp, wave
from pathlib import Path
P = Path(__file__).resolve().parent
def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def ff(*args, data=None):
    return sp.check_output(['ffmpeg','-v','error','-nostdin','-filter_threads','1','-threads','1',*args],input=data)

def rebuild(edit):
    hz, frames = edit['sample_rate'], edit['frames']
    require(hz==48000 and frames==540 and edit['fps']==30,'Timing')
    n=frames*1600
    source=edit['source']
    path=P/source['file']
    require(path.resolve().parent==P and sha(path.read_bytes())==source['sha256'],'Original file')
    raw=ff('-i',path,'-f','s16le','-')
    require(len(raw)==4*n and sha(raw)==source['pcm_s16le_sha256'],'Original PCM')
    mix=bytearray(6*n)
    doc=dict(status=edit['status'],frames=frames,duration=18,fps=30,samples=n,sample_rate=hz,cues=[])
    past=0
    for e in edit['cues']:
        a,b=e['source_samples']
        pos=e['timeline_sample']
        size=b-a
        require(0<=a<b<=n and size>=1200 and past<=pos<pos+size<=n,'Splice '+e['id'])
        past=pos+size
        # Average the source channels, shape both edges and match the existing voice limiter.
        fx=('pan=mono|c0=0.5*c0+0.5*c1,'
            f'afade=t=in:ss=0:ns=480,afade=t=out:ss={size-720}:ns=720,'
            f'volume={e["gain_db"]}dB,alimiter=limit=0.755:attack=5:release=55:level=0:latency=1,'
            'pan=stereo|c0=c0|c1=c0')
        pcm=ff('-f','s16le','-ar','48000','-ac','2','-i','-','-af',fx,'-f','s24le','-',data=raw[a*4:b*4])
        require(len(pcm)==size*6,'Rendered take length')
        mix[pos*6:past*6]=pcm
        words=[]
        prev=pos
        for word,(s,t) in zip(e['text'].split(),e['word_source_seconds'],strict=True):
            i,j=pos+round(s*hz)-a,pos+round(t*hz)-a
            require(prev<=i<j<=past,word+' marker placement')
            words.append(dict(word=word,start=i/hz,end=j/hz,frame=i//1600+1))
            prev=j
        doc['cues'].append(dict(id=e['id'],text=e['text'],start=words[0]['start'],end=words[-1]['end'],
                                window=e['window'],file_start_sample=pos,file_end_sample=past,words=words))
    out=io.BytesIO()
    with wave.open(out,'wb') as w:
        w.setparams((2,3,hz,0,'NONE','not compressed'))
        w.writeframes(mix)
    doc['wav_sha256']=sha(out.getvalue())
    return {'Dialogue.wav':out.getvalue(),'timing.json':(json.dumps(doc,indent=1)+'\n').encode()}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Replace generated Dialogue.wav and timing.json')
    args=parser.parse_args()
    for name,data in rebuild(json.loads((P/'edit.json').read_text())).items():
        path=P/name
        if args.write: path.write_bytes(data)
        require(sha(path.read_bytes())==sha(data),name+' differs')
        print(sha(data),name)
