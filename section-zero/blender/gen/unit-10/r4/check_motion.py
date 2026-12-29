"""Test meaningful travel against the actual projected rods and animated wheels.
Read output of fast/bake.py. No assumption that moving pixels mean a journey.
"""
from pathlib import Path
import json,struct,sys,numpy as np
base=Path(sys.argv[1]);names=json.loads((base/'names.json').read_text())
data={}
with (base/'scene.bin').open('rb') as f:
 while head:=f.read(20):
  i,k,a,b,n=struct.unpack('5i',head)
  name=names[str(i)][0]
  if not name.startswith(('Traveller • drive','The carried ending','Rail • Band','Family • verbs','Family • adjectives','Ending | ','Recall • step','Read definition |','Text | Family')):
   f.seek(n*4+72*(1+b-a),1);continue
  geom=np.frombuffer(f.read(n*4),dtype='<f4')
  rows=np.frombuffer(f.read(72*(1+b-a)),dtype='<f4').reshape(-1,18)
  data[name]=(a,b,geom,rows)
def read(name,first,last):
 a,b,geom,rows=data[name]
 assert a<=first<=last<=b,(name,a,b,first,last)
 return rows[first-a:last-a+1]
def xy(r,point=(0,0,0)):
 p=r[:,:12].reshape(-1,3,4)@np.array([*point,1.])
 return np.array([640,360])+np.array([-1,1])*p[:,:2]*1280*35/(p[:,2:]*36)
def travel(a,b):
 g=read('Traveller • drive 1',a,b);angle=np.unwrap(np.arctan2(g[:,4],g[:,0]))
 centre=xy(g)
 assert np.min(g[:,15])>.3
 rel=[]
 for name,(u,v,geom,rows) in data.items():
  if not name.startswith('Rail • Band') or u>a or v<b:continue
  p=xy(read(name,a,b),[0,0,geom[2]])
  shift=(p-centre)[:,0]
  if np.all(np.isfinite(shift)) and np.max(np.abs(shift))<=1150 and np.min(np.abs(shift))<350:
   rel.append((name,round(float(abs(shift[-1]-shift[0])),1)))
 turns=np.abs(angle[30:]-angle[:-30])
 assert np.min(turns)>.3 and np.ptp(angle)>4
 assert rel and max(x[1] for x in rel)>40
 return dict(first=a,last=b,turns=round(float(np.ptp(angle)/6.2831853),2),leastDegreesInAnySecond=round(float(np.degrees(min(turns))),1),largestRingTravelPixels=max(rel,key=lambda x:x[1]))
spans=[(680,875),(978,1335),(1630,2010),(2240,2590),(2960,3250),(3251,3600),(3601,3795)]
checks=[travel(*r) for r in spans]
series=['Ending | '+w+' · head' for w in ('new','useful','clever')]+['Recall • step · head','The carried ending · head']
drive=read('Traveller • drive 1',485,4104);drive2=read('Traveller • drive -1',485,4104)
ang=np.unwrap(np.arctan2(drive[:,4],drive[:,0]));d=np.degrees(np.diff(ang))
assert np.min(d)>=0 and np.min(d[3:])>0 and np.max(d)<16 and np.max(np.abs(drive[:,0]-drive2[:,0]))<1.e-5
rotation=dict(initialHoldFrames=int(sum(d==0)),minDegreesPerMovingPicture=float(min(d[d>0])),maxDegreesPerPicture=float(max(d)),reversals=int(sum(d<0)))
groups=[]
for f in range(3980,4037):
 rows=np.stack([read(o,f,f)[0] for o in series])
 pts=xy(rows,(0,0,1))
 if rows[:,15].min()>.64 and np.diff(np.sort(pts[:,0])).min()>32:groups.append(f)
assert len(groups)>22 and len([k for k in data if k.startswith('Read definition |')])==12
report=dict(wheels=rotation,carriage=checks,fiveDistinctHeads=dict(first=min(groups),last=max(groups),sampleCount=len(groups)),closingBranchTraces=12)
print(json.dumps(report,indent=2))
