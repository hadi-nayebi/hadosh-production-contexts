"""Verify the musical spacing by removing the five inserted silences. No time stretch."""
from pathlib import Path
import json,wave,sys
import numpy as np
base=Path(__file__).resolve().parent
audio=base.parent/'filmwork/audio'
dest=base.parent/'filmwork/unit8-build/spec'
update=sys.argv[1:]==['--write']
doc=json.loads((base/'R4/timing.json').read_text())
plan={'B082.2':[(67.40,68.20,12),(69.09,69.52,24),(70.48,70.84,12)],
      'B082.6':[(85.28,85.64,18),(86.75,87.16,48)]}
def move(c,key,n):c[key]=round(c[key]+n/48000,8)
events=[]
for c in doc['cues']:
 key=c['id']
 offset=(132 if c['start']>89.12 else 48 if c['start']>=72.7 else 0)*1600
 spans=[]
 if key in plan:
  with wave.open(str(base/'R4'/(key+'.wav')),'rb') as w:
   m=w.getnframes();b=w.readframes(m)
  raw=np.frombuffer(b,dtype=np.uint8).reshape((-1,3)).astype('i4')
  v=((raw[:,0]|raw[:,1]<<8|raw[:,2]<<16)<<8)>>8
  for low,high,frames in plan[key]:
   a,z=(round(t*48000)-c['file_start_sample'] for t in [low,high])
   # Pick the quietest zero crossing, with quiet neighbourhoods on both sides.
   around=np.abs(v[a:z]);d=np.cumsum(np.r_[0,around],dtype='i8')
   weight=np.abs(v[a+480:z-480])+np.abs(v[a+479:z-481])+(d[960:-1]-d[:-961])/960
   cut=a+480+int(np.argmin(weight))
   assert max(np.abs(v[cut-1:cut+1]))<300
   start=(c['file_start_sample']+cut)/48000
   assert all(w['end']<start or w['start']>start for w in c['words'])
   n=frames*1600;spans.append((cut,n,start))
   events.append([key,cut,n]);print(key,cut,n,start,v[cut-1:cut+1])
  for cut,n,_ in reversed(spans):b=b[:3*cut]+bytes(3*n)+b[3*cut:]
  out=audio/c['file']
  if update:
   with wave.open(str(out),'wb') as w:w.setparams((1,3,48000,0,'NONE','NONE'));w.writeframes(b)
  with wave.open(str(out),'rb') as w:assert w.readframes(w.getnframes())==b
 if 'file_start_sample' in c:c['file_start_sample']+=offset
 for w in c['words']:
  q=offset+sum(n for cut,n,t in spans if w['start']>t)
  for k in ('start','end'):move(w,k,q)
 move(c,'start',offset);move(c,'end',offset+sum(n for cut,n,t in spans))
doc.update(duration=109.8,frames=3294,samples=5270400)
for f in [audio/'timing.json',dest/'timing.json']:
 if update:f.write_text(json.dumps(doc,ensure_ascii=False,indent=1)+'\n')
 assert json.loads(f.read_text())==doc
print('Speech verified against the R4 originals and unchanged word order.')
