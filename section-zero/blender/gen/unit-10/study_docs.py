"""Rebuild cue notes, captions and the searchable word directory for this specific review."""
import csv,json,sys,io,re,math
from pathlib import Path
root=Path(__file__).resolve().parent
audio=root/'filmwork/audio'
spec=root/'filmwork/unit10-build/spec'
sys.path.insert(0,str(root/'filmwork/kit'))
import word_sphere as ws
def read(p):return json.loads(p.read_text())
def writecsv(p,rows):
 with p.open('w',newline='',encoding='utf-8')as f:csv.writer(f).writerows(rows)
g=read(spec/'sphere.json')
lex=read(spec/'words.json')
rows=[['Word','Role in this example','Fine tag','Family path','Example','Camera x','Camera y','Camera z','Native branch IDs','Other recorded uses']]
for entry in sorted(lex['words'],key=lambda e:e['word'].casefold()):
 w=entry['word']
 rows.append([w,entry['pos'],entry['tag'],' / '.join(entry['path']),entry['context'],*[round(n,7) for n in ws.direction(g,w)],' / '.join(ws.physical_route(g,w)),' | '.join(z['context']for z in lex['alternatives']if z['id']==entry['id'])])
rows[0][5:8]=['Unit x','Unit y','Unit z']
writecsv(root/'Word-Directory.csv',rows)
assert len(rows)==501
d=audio/'guide'
new=read(audio/'Map/timing.json')['cues']
src=read(audio/'timing.json')['cues']
original=[q for q in src if q['id'] in {k for t,k,w in read(spec/'lines.json') if t<97}]
assert len(original)==17 and len(new)==4 and len({q['id']for q in original})==17
def hms(t):
 m=round(t*1000);return f'{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}'
def mm(t):return f'{int(t//60)}:{t%60:04.1f}'
cues=list(csv.reader(io.StringIO((audio/'BaseCues.csv').read_text())))[:18]
words=[q for q in csv.reader(io.StringIO((audio/'BaseWords.csv').read_text())) if q[0] in {z['id']for z in original}|{'cue'}]
sub=[q for q in (audio/'Base.srt').read_text().strip().split('\n\n') if q.splitlines()[1].split(' --> ')[0]<'00:01:37,000']
beats=[97.,102.25,107.5,110.5,115.]
picture=['At the common center the same camera turns. Only nine grammatical bearings remain visible. Give the first three names to the branches as they are spoken.','Widen past the noun family, idea and invention. The boat line stays bright. The house line shares its beginning before it peels away in teal.','Open the entire sphere. Keep the individual heads at one radius and retain their colors. The number counts distinct words in the teaching sample.','Dim the neighboring families. Give the boat route one more pass through its junctions. Compare it with a straight dashed direction connecting the same endpoints.']
guide=(root/'PriorGuide.md').read_text().split('### 1:37.0')[0].rstrip().replace('## Picture and guide','# Unit 10 · Ride and sphere study\n\n## 10A · Ride to the common center')+'\n\n## 10B · First demonstration of the new map\n\nThese four temporary readings test the reusable object and its camera. They precede the full explanation of the local views.\n'
for i,q in enumerate(new):
 a,b=beats[i:i+2];s,e=97+q['start'],97+q['end']
 k=q['id'];t=q['text'];fr=round(a*30)+1
 assert s>=a and e<=b,(a,s,e,b)
 cues.append([k,fr,round(b*30),a,b,round(s,3),round(e,3),t])
 for j in q['words']:
  u,v=round(j['start']+97,3),round(j['end']+97,3)
  words.append([k,j['word'],u,v,round(u*30)+1,round(u*30)+1-fr])
 guide+=f"\n### {mm(a)}–{mm(b)} · {k}\n\n> {t}\n\n**Picture.** {picture[i]}\n"
 for start,end,line in ([(s,97+q['words'][6]['start'], 'Boat and house start out together.'),(97+q['words'][6]['start'],e,'They’re both inventions. Then they split.')] if i==1 else [(s,e,t.replace('subspace. ','subspace.\n').replace('back. Now','back.\nNow'))]):
  sub.append(f'{len(sub)+1}\n{hms(start)} --> {hms(end)}\n'+line)
(root/'Guide.md').write_text(guide)
(d/'Transcript.txt').write_text('\n\n'.join(q['text'] for q in original+new if q['text'])+'\n')
writecsv(d/'Cues.csv',cues);writecsv(d/'Words.csv',words)
(d/'Direction-Unit-10-Ride-and-Sphere.srt').write_text('\n\n'.join(sub)+'\n')
assert ''.join(q[1] for q in words[1:])==''.join((d/'Transcript.txt').read_text().split())
print('Captions',len(sub),'cues',len(cues)-1,'words',len(words)-1)
