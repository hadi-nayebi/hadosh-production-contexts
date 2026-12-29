"""Detect the complete set of shots requiring a rerender after a mechanical edit."""
from pathlib import Path
import numpy as np,json,struct,sys
def entries(src):
 names=json.loads((src/'names.json').read_text())
 with (src/'scene.bin').open('rb') as f:
  while z:=f.read(20):
   i,k,a,b,n=struct.unpack('5i',z)
   yield (names[str(i)],z,f.read(n*4),np.frombuffer(f.read(72*(b-a+1)),dtype='<f4').reshape(-1,18))
a,b=map(Path,sys.argv[1:3]);changed={}
for x in ['chart.bin','grid.bin','sky.bin']:assert (a/x).read_bytes()==(b/x).read_bytes()
def unpack(rec):
 info,head,geo,rows=rec
 name,k,start,end=info
 buf=np.zeros((7654,18),dtype='<f4')
 buf[start-1:end]=rows
 buf[buf[:,15]==0]=0
 return buf
frames=set()
for q,r in zip(entries(a),entries(b),strict=True):
 assert q[0][:2]==r[0][:2] and q[2]==r[2],q[0]
 if q[0]==r[0] and np.array_equal(q[3],r[3]):continue
 u,v=unpack(q),unpack(r)
 d=np.flatnonzero((u!=v).any(axis=1))
 if len(d):
  changed[q[0][0]]=[int(d[0]+1),int(d[-1]+1),int(len(d))]
  frames.update(int(t)//270 for t in d)
print(json.dumps({'objects':changed,'segments':sorted(frames)},ensure_ascii=False,indent=1))
