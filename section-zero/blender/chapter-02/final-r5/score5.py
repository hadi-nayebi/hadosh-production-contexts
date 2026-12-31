"""Generate the narration from the original dry recordings and selected replacement takes."""
from pathlib import Path as P
import csv,json,hashlib,subprocess as sp
import numpy as np
import script3 as S
from timeline5 import F,EXTRA,FRAMES,SHIFT
from audio4 import write_flac
import audio4
root=P('final5')
audio4.OUT=root/'sound'
def make():
 v=S.decode('r3/sound/Voice-A.flac')[:,0]
 u=S.decode('rev/sound/Voice.flac')[:,0]
 raw=list(csv.DictReader(open('r3/sound/cues-A.csv')))
 old=json.load(open('rev/cues4.json'))
 takes={r['k']:r for f in ['takes','more','extrax']for r in json.load(open(root/'takes'/(f+'.json')))}
 voice=np.zeros(FRAMES*1600,dtype='<i2')
 occupied=np.zeros(len(voice),bool)
 rows=[]
 def put(a,w):
  assert not occupied[a:a+len(w)].any(),a/48000
  voice[a:a+len(w)]=w;occupied[a:a+len(w)]=True
 def prior(a,b,off=0,excerpt=False):
  i,j=S.sample(a),S.sample(b);t=S.sample(off)
  if excerpt:
   w=u[i-142*48000:j-142*48000].copy();q=old
  else:
   w=v[i:j].copy()
   q=[dict(start=int(row['start_sample'])/48000,end=int(row['stop_sample'])/48000,text=row['text'],name=row['event'])for row in raw if row['kind']=='speech']
  for m in q:
   if m['start']<b and m['end']>a:
    assert m['start']>=a and m['end']<=b,m
    rows.append(dict(name=m['name'],text=m['text'],start=m['start']+off,end=m['end']+off))
  w[:576]=np.rint(w[:576]*np.linspace(0,1,576));w[-576:]=np.rint(w[-576:]*np.linspace(1,0,576))
  put(i+t,w)
 def add(key,time,pauses=()):
  file=root/'takes'/(key+'.wav')
  assert hashlib.sha256(file.read_bytes()).hexdigest()==takes[key]['sha256']
  try:pcm,lead,dur=S.clip(file,pauses)
  except Exception as exc:print(key,exc);raise
  t=S.sample(time)
  put(t-lead,pcm)
  rows.append(dict(name=key,text=takes[key]['text'],start=t/48000,end=(t+dur)/48000))
 prior(0,24.15)
 add('fourth',24.83,[(3.92,.20),(5.92,.22)])
 prior(32.72,57.36)
 add('elbow',57.77)
 prior(60.96,75.85)
 add('middle',76.24,[(2.17,.19)])
 prior(81.56,123.85)
 add('clues',124.72,[(.81,.14)])
 prior(128.25,147.35)
 add('clue',147.98,[(2.82,.33),(5.09,.23)])
 prior(155.07,191.65,excerpt=True)
 add('speed',192.09,[(2.72,.20)])
 add('weigh',197.35,[(1.58,.28)])
 add('up',202.26,[(2.27,.33)])
 add('limit',208.81)
 add('other',213.36,[(1.95,.25),(4.09,.21)])
 add('together',220.07)
 add('four',223.27,[(1.33,.34),(2,.18),(2.98,.17),(3.84,.17)])
 add('find',229.55,[(1.58,.33),(3.25,.37),(4.71,.12)])
 add('case1',236.68,[(1.70,.39)])
 add('avg',243.49,[(2.0,.33),(3,.16),(4.63,.31),(5.67,.12)])
 add('relative',251.72,[(1.92,.32),(4.09,.49)])
 add('repeat',259.55,[(1.79,.22),(4.46,.38),(5.68,.21)])
 add('test',267.43,[(1.80,.12),(3.23,.35),(4.42,.22)])
 k=SHIFT/30.
 add('recall',229.14+k,[(2.01,.37)])
 add('patrol',234.02+k,[(1.82,.54)])
 add('race',238.12+k,[(1.69,.23),(3.05,.5)])
 add('carry',243.56+k,[(2.65,.50)])
 prior(248.78,255.79,k)
 add('sort',256.19+k,[(1.9,.29),(3.42,.15),(4.52,.29)])
 prior(264.02,309.20,k)
 add('look',309.79+k,[(1.48,.29),(3.85,.28),(6.37,.15)])
 add('maps',319.24+k,[(1.52,.38),(2.21,.19)])
 prior(324.26,336.46,k)
 add('gender',337.13+k,[(1.04,.29),(1.98,.32)])
 add('plural',342.93+k,[(1.27,.52),(2.43,.55),(3.49,.62)])
 add('back',398.88,[(2.03,1.05)])
 prior(356.97,371.30,k)
 add('whole',372.61+k,[(2.81,.33),(4.22,.09)])
 add('english',380.39+k,[(1.68,.34)])
 rows.sort(key=lambda x:x['start'])
 for j,z in enumerate(rows):
  z['start']=round(z['start'],6);z['end']=round(z['end'],6)
  gap=round(z['start']-rows[j-1]['end'],2) if j else 0
  print(z['name'],round(z['start'],3),round(z['end'],3),gap)
  assert gap>=0
 json.dump(rows,open(root/'cues.json','w'),indent=1,ensure_ascii=False)
 (root/'Narration.txt').write_text('\n\n'.join(z['text']for z in rows)+'\n')
 write_flac('Voice',voice)
 print('created',len(rows),'cues',len(voice),'samples')
if __name__=='__main__':make()
