"""Verify R8 against its actual dialogue, not a list of nominal cue positions.

Run beside the mix in the private scene archive:
    python3 -B test_pacing09.py [--r7 /path/to/original/R7/folder]
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys

from ingest09 import HERE, IDS, SR, SPF, SPEC, captions, digest, read, require, sample, script
from pickup09 import FRAMES, TARGETS

def ms(timestamp):
    h,m,s,f=map(int,re.split('[:,]',timestamp))
    return (((h*60+m)*60+s)*1000+f)

def run(base=None):
    root=HERE.parents[1]
    spec=HERE.parent/SPEC
    time=read(HERE/'timing.json')
    require(time==read(spec/'timing.json') and time['performance']=='measured','Unsynchronized clocks')
    require(time['frames']==FRAMES and time['samples']==FRAMES*SPF and time['sample_rate']==SR, 'Duration')
    rows=time['cues']
    lock=script(read(spec/'approved.json'))
    require(lock==script(time) and lock['B086'].endswith('bateau, Boot, fune, tekne.'),'Wrong script')
    marks=[[c['id'],round(c['start']*30)+1] for c in rows]
    plan=read(spec/'render.json')
    require(marks==plan['markers']==[list(p) for p in zip(IDS,TARGETS,strict=True)] and
            plan['frame_end']==FRAMES,'Render marks')
    require(sample(rows[4]['end']-rows[4]['start'])==33*SPF,'Map rest')
    require(sample(rows[10]['start']-rows[9]['end'])>=66*SPF,'Calculator hold')
    subtitles=(root/'Unit-09.srt').read_text()
    require(subtitles==captions(rows),'Stale SRT')
    prev=0
    words=[]
    for i,block in enumerate(subtitles.strip().split('\n\n'),1):
        seq,span,*lines=block.splitlines()
        a,b=map(ms,span.split(' --> '))
        require(int(seq)==i and 0<len(lines)<=2 and max(map(len,lines))<=42,'Line length')
        require(prev<=a and b-a>=1000 and b<=time['duration']*1000,'Flash or overlap')
        require(len(' '.join(lines))*1000 <= (b-a)*21, 'Fast caption')
        words.extend(' '.join(lines).split())
        prev=b
    require(' '.join(words)==' '.join(lock.values()),'Caption words changed')
    subprocess.run([sys.executable,'-B',str(HERE/'remix.py')],check=True)
    res=subprocess.run(['ffmpeg','-nostdin','-v','info','-i',str(HERE/'Dialogue.wav'),
                        '-af','silencedetect=noise=-55dB:d=1.0','-f','null','-'],
                       check=True,capture_output=True,text=True)
    durations=list(map(float,re.findall(r'silence_duration: ([\d.]+)',res.stderr)))
    for d,(a,b) in zip(durations,[(1.1,1.3),(1.25,1.6),(1.,1.3),(1.1,1.4),(2.16,2.21),(1.48,1.56)],strict=True):
        require(a<=d<=b,'Unexpected pause '+str(d))
    mix=read(HERE/'mix09.json')
    require(mix['music']['last_sample_exclusive']==22107462+FRAMES*SPF and
            mix['music']['playback_rate']==1 and mix['mix_sha256']==digest(HERE/'Unit-09.wav'),
            'Score or mix changed')
    from closing09 import LINE
    closing=rows[-1]
    require(" ".join(x["word"] for x in closing["words"][22:])==LINE and
            " ".join(lines)==LINE, "Invitation differs from approved read")
    require(round(closing["words"][22]["start"]*30)+1==2296, "Locked camera anchor changed")
    if base:
        import wave
        old=base/'filmwork'/'audio'
        require(digest(old/'timing.json')=='d64536910e3adbdfeb161808e8d317781104a8127fed6bb4b86dfaa674a2ba04','Wrong R7 version')
        before=read(old/'timing.json')['cues']
        require(before[:-1]==rows[:-1] and before[-1]['words'][:22]==closing['words'][:22],'Earlier transcript or timing changed')
        require(read(old/'mix09.json')['music']==mix['music'] and digest(old/'music09.flac')==digest(HERE/'music09.flac'),'Score changed')
        require((base/'Unit-09.srt').read_text().split('\n\n')[:-1]==subtitles.split('\n\n')[:-1], 'Earlier captions changed')
        for c in rows:
            if c['text']:
                changed=digest(old/c['file'])!=digest(HERE/c['file'])
                require(changed==(c['id']=='B086.6'),'Unexpected take change')
        for name in ['Dialogue.wav','Unit-09.wav']:
            with wave.open(str(old/name),'rb') as a, wave.open(str(HERE/name),'rb') as b:
                require(a.getparams()==b.getparams(),'Audio format changed')
                require(a.readframes(3658784)==b.readframes(3658784),'Earlier audio changed')
                a.setpos(3782624)
                b.setpos(3782624)
                require(a.readframes(time['samples'])==b.readframes(time['samples']),'Closing score tail changed')
    print('R8 words',len(words),'captions',i,'gaps',durations,'samples',time['samples'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--r7',type=Path)
    run(p.parse_args().r7)
