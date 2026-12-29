"""Prevent a hidden canopy from entering the English approach before its cue."""
from pathlib import Path
import json,sys,numpy as np,struct
p=Path(sys.argv[1]); names=json.loads((p/'names.json').read_text()); leads=[]; counts={}
with (p/'scene.bin').open('rb') as f:
 while hd:=f.read(20):
  i,k,a,b,n=struct.unpack('5i',hd);name=names[str(i)][0]
  f.seek(n*4,1)
  if a>69:
   f.seek(72*(1+b-a),1);continue
  row=np.fromfile(f,dtype='<f4',count=18*(1+b-a)).reshape(-1,18)
  if np.max(row[:70-a,15])>1e-4:
   leads.append(name)
   counts[name.split()[0]]=counts.get(name.split()[0],0)+1
assert not any(x.startswith(('WS ','Trace |','Rail •','Traveller •')) for x in leads),leads
assert len([x for x in leads if x.startswith('Concept |') and x.endswith('head')])==13
print(json.dumps({'firstFrames':69,'activeFamilies':counts},ensure_ascii=False,indent=2))
