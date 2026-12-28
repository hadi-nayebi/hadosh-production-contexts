"""Check 120 synthetic delivery patterns against the approved text, without Blender.

python3 test_clock09.py /path/to/approved.json
The supplied cue file is read in memory. No speech or picture is generated.
"""
import argparse
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent/'filmwork/kit'))
import clock09

def frame(t):
    return 1+round(30*t)

def require(ok,message):
    if not ok:
        raise ValueError(message)

def trial(lock,rate,pause,variation):
    base=clock09.read('staging')
    calc=clock09.read('examples')['calculation']
    previous=-.32
    n=0
    cues=[]
    markers=[]
    for (key,f),cue in zip(base['markers'],lock['cues'],strict=True):
        require(key==cue['id'],'Wrong script order')
        words=[]
        start=max((f-1)/30,previous+(.08 if key in ('B085.1','B086') else .60))
        if key=='B086.5':
            start=max(start,previous+66/30)
        if key=='B085.1':
            require(not cue['text'],'The language discovery must remain silent')
            previous=start+5.
        else:
            t=start
            for word in cue['text'].split():
                if key=='B086.4' and word.lower()=='now':
                    t+=pause
                n+=1
                a=round(t*48000)/48000
                t+=60/rate*(1+variation*math.sin(n*13.129+pause))
                previous=round((t-.038)*48000)/48000
                words.append(dict(word=word,start=a,end=previous))
        markers.append([key,frame(start)])
        cues.append(dict(cue,words=words,start=start,end=previous))
    end=max(base['frame_end'],math.ceil(30*(previous+.76)))
    timings=dict(performance='measured',fps=30,frames=end,samples=end*1600,cues=cues)
    files=dict(approved=lock,render=dict(base,frame_end=end,markers=markers),timing=timings)
    read=clock09.read
    def source(name):
        return files[name] if name in files else read(name)
    with patch.object(clock09,'read',side_effect=source):
        knots=clock09.points()
    at=clock09.curve(knots)
    for x,y in knots:
        require(abs(at(x)-y)<1.e-6,'Marker drift')
    spoken=next(row['words'] for row in cues if row['id']=='B086.4')
    for role,word in [('subtract','calculate'),('isolate','keep'),('add','change')]:
        t=next(w['start'] for w in spoken if w['word'].casefold()==word)
        require(at(frame(calc[role]))==frame(t),'Check '+role)
    require(at(frame(calc['resolve']))==frame(spoken[-1]['end']),'Early translation')
    require(at(frame(calc['hold_until']))-at(frame(calc['sentence']))>=42,'Short reading time')
    require(all(abs(at(f)-end-(f-2700))<1.e-6 for f in range(2670,2702)),'Handoff speed')
    last=0
    for i in range(4,2701*4+1):
        t=at(i/4)
        require(t>last,'Clock reversal or freeze')
        last=t
    return n

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('approved',type=Path)
    args=parser.parse_args()
    lock=json.loads(args.approved.read_text())
    results=[trial(lock,speed,hold,jitter) for speed in range(120,211,10)
             for hold in (0,.4,1.15,2.5) for jitter in (0,.15,.29)]
    require(set(results)=={204},'Check approved wording')
    print(len(results),'simulated readings passed. Check the real take separately.')
