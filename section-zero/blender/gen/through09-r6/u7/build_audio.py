from pathlib import Path
from collections import OrderedDict
import hashlib,json,textwrap,math
ad=Path('src/audio-work');prior=Path('staging/r8audio')
def read(p):return json.loads(p.read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def stamp(t):
 m,ms=divmod(round(1000*t),1000)
 return f'00:{m//60:02d}:{m%60:02d},{ms:03d}'
q=read(prior/'cues07.json');orig=read(prior/'speech.json')
voice=ad/'Unit-07-voice.wav';music=ad/'pickup/score.s16le';mix=ad/'Unit-07.wav'
q.update(sha256=sha(mix),notes='Exact phrase and beat edits on a 48 kHz clock. B066 through B074 retain the approved word alignment. Later word positions are approximate visual anchors only. Frame numbers start at 1.')
s=dict(title=orig['title'],voice='Direction narration with the retained R8 opening through B074 and the new R9 performance from B078.',rate=48000,fps=30,preroll=orig['preroll'],file=voice.name,sha256=sha(voice),music=dict(path='pickup/score.s16le',sha256=sha(music),description='Retained R8 stereo bed, signed 16-bit little-endian, 48 kHz, exactly two channels.'),beats=[])
edits=read(ad/'phrases07.json')
ids=list(dict.fromkeys(k['id'] for k in edits))
assert ids==[x['id'] for x in q['beats'][16:]]
new_phrases={key:[x for x in edits if x['id']==key] for key in ids}
anchors={'B078':[('Size',72.95),('age',73.38),('speed',73.86)],'B078.1':[('water',78.48),('glass',79.37)],'B081':[('axis',81.6),('common',83.22)],'B081.1':[('Water',84.45),('wood',84.96),('stone',85.49)],'B081.2':[('Boats',87.60),('houses',88.03),('bricks',88.68)],'B081.3':[('Size',90.90),('age',91.31),('speed',91.85)],'B082':[('Patrol',94),('sport',94.53),('transport',95.05)],'B079':[('same map',100.58),('concept space',102.91)]}
sub=(prior/'Unit-07.srt').read_text().strip().split('\n\n')[:26]
def caption(t):
 if t.startswith('Size, age, and speed started'):return t.replace(' started','\nstarted')
 if t.startswith('What if'):return t.replace(' what','\nwhat')
 if t.startswith("We've"):return t.replace(' and activities','\nand activities')
 if t.startswith('Patrol,'):return t.replace(' are things','\nare things')
 if t.startswith('Boats,'):return t.replace(' are things','\nare things')
 return t
for i,h in enumerate(edits):
 a=h['start'];b=h['end'];c=edits[i+1]['start'] if i+1<len(edits) else 105.16
 text=caption(h['text'])
 if i==2:
  text+=' '+edits[3]['text']
  b=edits[3]['end'];c=edits[4]['start']
 elif i==3:continue
 limit=min(c-.07,max(b,a+max(1.25,len(text)/18.1)))
 assert len(text.splitlines())<=2 and max(map(len,text.splitlines()))<=42,(text,max(map(len,text.splitlines())))
 sub.append(f'{len(sub)+1}\n{stamp(a)} --> {stamp(limit)}\n{text}')
for i,(p,r) in enumerate(zip(q['beats'],orig['beats'],strict=True)):
 key=p['id'];text=r['text'];p0=p['start_sample'];p1=p['end_sample_exclusive']
 if key in new_phrases:
  slots=new_phrases[key]
  text=' '.join(x['text'] for x in slots)
  p0=slots[0]['programme_start_sample'];p1=slots[-1]['programme_start_sample']+slots[-1]['source_end_sample']-slots[-1]['source_start_sample']
  words=[dict(word=w,start=t,frame=round(t*48000)//1600+1,approximate=True) for w,t in anchors[key]]
  p.update(start=round(p0/48000,6),end=round(p1/48000,6),start_frame=p0//1600+1,end_frame=(p1+1599)//1600,start_sample=p0,end_sample_exclusive=p1,words=words)
 s['beats'].append(dict(id=key,text=text,path=voice.name,source_start_sample=p0,samples=p1-p0))
for i,(rec,b) in enumerate(zip(q['beats'],s['beats'],strict=True)):
 nxt=q['beats'][i+1]['start_sample'] if i<23 else 5056000
 gap=nxt-rec['end_sample_exclusive']
 assert gap>=0 and rec['start_frame']==rec['start_sample']//1600+1
 rec['after_s']=round(gap/48000,8);b['after']=gap/48000
assert q['beats'][-1]['end']==103.517625
assert ' '.join(' '.join(q.splitlines()[2:]) for q in sub)==' '.join(q['text'] for q in s['beats'])
(ad/'Unit-07.srt').write_text('\n\n'.join(sub)+'\n')
(ad/'Unit-07.txt').write_text('\n\n'.join(x['text'] for x in s['beats'])+'\n')
put(ad/'speech.json',s);put(ad/'cues07.json',q)
