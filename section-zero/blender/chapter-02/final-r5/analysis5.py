"""Compare precisely defined spans in the previous reading and the current chapter."""
import json,re,csv
from pathlib import Path as P
import r4data as D
r4=json.loads(P('rev/cues4.json').read_text())
r5=json.loads(P('final5/cues.json').read_text())
r3=[dict(name=x['event'],start=int(x['start_sample'])/48000,end=int(x['stop_sample'])/48000,text=x['text']) for x in csv.DictReader(open('r3/sound/cues-A.csv')) if x['kind']=='speech']
def span(s,a,b):
 c=[r for r in s if a<=r['start']<b]
 t=' '.join(r['text']for r in c)
 questions=[v for v in re.split('(?<=[.?!]) +',t)if v.endswith('?')]
 return dict(start=a,stop=b,seconds=round(b-a,2),words=len(t.split()),questions=len(questions),words_in_questions=sum(len(v.split())for v in questions),seconds_in_voice_cues=round(sum(r['end']-r['start']for r in c),2))
m=dict(boat_R3=span(r3,43.3,84.25),clue_R4=span(r4,142.83,185.01),walls_R4=span(r4,185.01,227.34),materials_R4=span(r4,185.01,250.36),scale_R3=span(r3,324.86,386.93),boat=span(r5,43.3,84.25),clue=span(r5,142.83,185.01),walls=span(r5,185.01,229.55),materials=span(r5,185.01,276.34),repeats=span(r5,259.55,267.43),scale=span(r5,372.06,13024/30),full=span(r5,0,13024/30))
for k,v in m.items():print(k,*v.values())
p=P('final5/qa');(p/'reading.json').write_text(json.dumps(m,indent=2));(p/'groups.json').write_text(json.dumps(D.validate(),indent=2))
# Only spoken language goes into the reading copy.
paragraphs=[]
breaks=[0,8,15.5,24,32.9,43.2,51,68,76,85,93.9,99.8,107.9,113.5,124.7,129,138.4,147.9,161.6,172,185,192,197,208.8,213,220,229,236,243,251,259,267,276,285,296,303,311,317,324,335,351,356,366,372,384,390,398,404,410,419,427,435]
for a,b in zip(breaks,breaks[1:]):
 t=' '.join(c['text']for c in r5 if a<=c['start']<b)
 if t:paragraphs.append(t)
assert ' '.join(paragraphs)==' '.join(c['text']for c in r5)
P('final5/Chapter-2.txt').write_text('\n\n'.join(paragraphs)+'\n')
