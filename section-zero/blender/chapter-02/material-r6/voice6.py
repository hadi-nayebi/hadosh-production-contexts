"""Replace just the comparison and take its cue boundaries from the audio."""
from pathlib import Path as P
import numpy as np, hashlib,json,shutil
import script3 as S,audio4 as A
root=P('final6');prior=P('final5');src=root/'takes'
A.OUT=root/'sound'
A.OUT.mkdir(exist_ok=True,parents=True)
old=json.loads((prior/'cues.json').read_text())
v=S.decode(prior/'sound/Voice.flac').ravel().copy()
a,b=map(S.sample,[184.65,266.95])
v[a:b]=0
takes={x['k']:x for f in ('takes','new')for x in json.loads((src/(f+'.json')).read_text())}
script=[
('jobs6',1.12,[]),
('mates6',1.10,[(2.19,.38)]),
('pair6',1.23,[(1.89,.52),(4.31,.29)]),
('find6',1.19,[(1.07,.24),(2.27,.64)]),
('others6',1.0,[]),
('picture6',1.33,[(3.65,.66),(4.78,.30)]),
('ask6',1.04,[]),
('from6',1.51,[(2.90,.34)]),
('one6',1.05,[(1.79,.71),(3.99,.47)]),
('mean6',1.,[(1.68,.43),(3.49,.32)]),
('step6',1.03,[(2.42,.33)]),
('guess6',.9,[]),
('stone6',1.16,[(4.57,.27)]),
('wood6',.95,[(3.85,.5)])]
rows=[]
for k,gap,edits in script:
 f=src/(k+'.wav')
 assert hashlib.sha256(f.read_bytes()).hexdigest()==takes[k]['sha256']
 x,h,d=S.clip(f,edits)
 rows.append((k,gap,x,h,d))
end=184.016
scale=(267.43-1.08-end-sum(r[-1] for r in rows)/S.R)/sum(r[1]for r in rows)
print('scale',scale)
new=[]
for k,gap,x,h,d in rows:
 t=round(end+gap*scale,3);end=round(t+d/S.R,3);z=S.sample(t)-h
 print(k,t,end,round(gap*scale,3))
 assert a<=z and z+len(x)<=b and not v[z:z+len(x)].any()
 v[z:z+len(x)]=x
 new.append(dict(name=k,text=takes[k]['text'],start=t,end=end))
cues=[r for r in old if r['end']<=184.016]+new+[r for r in old if r['start']>=267.43]
def write(p,content): (root/p).write_text(content.strip()+'\n')
write('cues.json',json.dumps(cues,indent=2,ensure_ascii=False))
write('Narration.txt','\n\n'.join(r['text']for r in cues))
start=(prior/'Chapter-2.txt').read_text()
between='\n\n'.join(' '.join(r['text'] for r in new[l:r])for l,r in [(0,2),(2,3),(3,5),(5,7),(7,8),(8,9),(9,10),(10,12),(12,13),(13,14)])
write('Chapter-2.txt',start[:start.index('Picture a cabin and a villa.')]+between+'\n\n'+start[start.index("If it's really a direction for wood"):])
assert (root/'Chapter-2.txt').read_text().split()==(root/'Narration.txt').read_text().split()
shutil.copyfile(prior/'sound/Bed.flac',A.OUT/'Bed.flac')
h=A.write_flac('Voice',v.reshape(-1,1))
write('qa/reading.json',json.dumps(dict(voice=h,edit_samples=[a,b],changed=new),indent=2))
