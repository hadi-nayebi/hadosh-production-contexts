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

def test_words():
    """Timing markers with inert filler. No script or voice file required."""
    counts=[13,12,7,5,0,21,4,22,40,33,15,32]
    anchors={
        'B083':{12:'boat'},
        'B086':{17:'bateau',18:'Boot',19:'fune',20:'tekne'},
        'B086.2':{11:'books',12:'laws',13:'websites',14:'subtitles'},
        'B086.3':{14:'one',21:'millions',23:'training',26:'solving',35:'tightens'},
        'B086.4':{4:'language',7:'chatbots',15:'calculators',17:'numbers',
                  20:'now',23:'calculate',27:'keep',30:'change',32:'language.'},
        'B086.5':{3:'2017',4:'Google',14:'translation'},
        'B086.6':{12:'relationship',22:'back'}}
    rows=[]
    for (key,_),count in zip(clock09.read('staging')['markers'],counts,strict=True):
        words=[anchors.get(key,{}).get(i,'x') for i in range(count)]
        rows.append(dict(id=key,text=' '.join(words) or None))
    return dict(cues=rows)

def performance(lock,rate,pause,variation):
    base=clock09.read('staging')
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
            previous=start+33/30
        else:
            t=start
            for word in cue['text'].split():
                if key=='B086.4' and word.lower()=='now':
                    t+=pause
                # Include the narrator's separation of the four spoken examples.
                # Stress the surrounding sentence up to 210 wpm independently.
                # Preserve the sentence break before the return and the measured
                # minimum time needed for ten words and the turn toward English.
                if key=='B086.6' and len(words)==22:
                    t=max(t+.78, words[12]['start']+4.08)
                if key=='B086' and len(words)>17:
                    t+=.21
                n+=1
                a=round(t*48000)/48000
                t+=60/rate*(1+variation*math.sin(n*13.129+pause))
                previous=round((t-.038)*48000)/48000
                words.append(dict(word=word,start=a,end=previous))
        markers.append([key,frame(start)])
        cues.append(dict(cue,words=words,start=start,end=previous))
    end=math.ceil(30*(previous+1.38))
    timings=dict(performance='measured',fps=30,frames=end,samples=end*1600,cues=cues)
    files=dict(approved=lock,render=dict(base,frame_end=end,markers=markers),timing=timings)
    return files,n

def trial(lock,rate,pause,variation):
    files,n=performance(lock,rate,pause,variation)
    cues=files['timing']['cues']
    end=files['timing']['frames']
    calc=clock09.read('examples')['calculation']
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
    examples=clock09.read('examples')
    flights=[at(frame(row['start']+.92))-at(frame(row['start'])) for row in examples['pairs']]
    require(min(flights)>=13.,'Pair moves too quickly '+str(flights))
    layout=clock09.read('map')
    for name,(_,settle,release,_) in layout['local_words'].items():
        on=layout['language'][name][3]+settle
        count=round(at(frame(release)))-round(at(frame(on)))+1
        require(count>=24,'Local translation too brief '+name+' '+str(count))
    source_starts=[at(frame(on)) for name,on in examples['sources']]
    require(at(frame(39.43))-max(source_starts)>=24,'Too little time to read all four sources')
    last=0
    for i in range(4,2701*4+1):
        t=at(i/4)
        require(t>last,'Clock reversal or freeze')
        last=t
    return n

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('approved',nargs='?',type=Path)
    group.add_argument('--synthetic',action='store_true')
    args=parser.parse_args()
    lock=test_words() if args.synthetic else json.loads(args.approved.read_text())
    results=[trial(lock,speed,hold,jitter) for speed in range(120,211,10)
             for hold in (0,.4,1.15,2.5) for jitter in (0,.15,.29)]
    require(set(results)=={204},'Check approved wording')
    print(len(results),'simulated readings passed. Check the real take separately.')
