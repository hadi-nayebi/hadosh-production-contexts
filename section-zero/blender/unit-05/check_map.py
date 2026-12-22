"""Test vessel registration, fixed 3D projection during the photos, and tag clearance."""
import csv, itertools,sys,json
import numpy as np
from pathlib import Path
src=Path(__file__).resolve().parent
p=Path(sys.argv[1])
rows={}
for r in csv.reader((p/'tags.csv').open()):
 f,k,*v=r
 x,y,w,h,a=map(float,v)
 rows.setdefault(int(f),[]).append((k,x,y,w,h,a))
path={int(z[0]):z for z in np.loadtxt(p/'paths.csv',delimiter=',')}
names='canoe kayak longship coracle runabout speedboat galleon yacht hovercraft houseboat cutter carrack trireme'.split()
bounds=[];pairs=[];tips=[]
for fr,tags in rows.items():
 for k,x,y,w,h,a in tags:
  bounds.append((min(x-w*.5,1280-x-w*.5,y-h*.5,720-y-h*.5),fr,k))
  for j,(u,v) in enumerate(path[fr][8:].reshape(-1,2)):
   if names[j]=='cutter' and fr<441:continue
   tips.append((max(abs(x-u)-w*.5,abs(y-v)-h*.5)-6,fr,k,names[j]))
 for (k,x,y,w,h,a),(m,u,v,s,t,d) in itertools.combinations(tags,2):
  pairs.append((max(abs(x-u)-(w+s)/2,abs(y-v)-(h+t)/2),fr,k,m))
q={}
for i,(key,vals) in enumerate([('frame_margin',bounds),('label_margin',pairs),('tip_margin',tips)]):
 bad=[k for k in vals if k[0]<0]
 print(key,'minimum',min(vals),'negative',len(bad))
 q[key]=dict(minimum=min(vals),conflicts=len(bad))
 d={}
 for dist,fr,k,*more in bad:
  d.setdefault(k+' / '+','.join(more),[]).append(fr)
 print({a:(min(b),max(b)) for a,b in d.items()})
for m,f in [(3,240),(4,529),(4,3143),(4,3203)]:
 r=json.load(open(src/f'plate{m}.json'))
 errors=[np.linalg.norm(np.array(r['Map pin | '+n]['coord'])-v) for n,v in zip(names,path[f][8:].reshape(-1,2)) if 'Map pin | '+n in r]
 q['registration_'+str(f)]=max(errors)
 print(f,'maximum tip deviation',max(errors))
q['tag_samples']=len(bounds)
q['pair_tests']=len(pairs)
q['arrow_tip_tests']=len(tips)
# Protect the visible joins and examples when revising the camera or a label.
for label in ('frame_margin','label_margin','tip_margin'):
 assert q[label]['conflicts']==0,label
assert max(v for k,v in q.items() if k.startswith('registration_'))<=.002
assert min(path)<=240 and max(path)==3203
def pins(f):return path[f][8:].reshape(-1,2)
q['axis_padding_px']=float(min(abs(pins(f)[i][0]-640.) for f in range(718,765) for i in (2,5,9,10)))
q['max_width_from_side_px']=float(max(np.ptp(pins(i)[:,0]) for i in range(1350,1396)))
q['local_return_range_px']=[float(z([path[i][2] for i in range(1855,1924)])) for z in (min,max)]
q['reunited_px']=float(np.linalg.norm(path[1923][2:4]-path[1923][6:8]))
q['mean_tip_spread_y']=float(np.ptp(pins(2340)[:,1]))
q['mean_hold_motion']=float(max(np.linalg.norm(path[i][4:6]-path[2340][4:6]) for i in range(2282,2457)))
assert q['axis_padding_px']>9
assert q['max_width_from_side_px']<1280*.03
assert 25<q['local_return_range_px'][0]<q['local_return_range_px'][1]<1255 and q['reunited_px']<.002
assert q['mean_tip_spread_y']>100 and q['mean_hold_motion']<.01
# Do not double the shifted labels over the printed ones during a dissolve.
assert not any((17.04<path[i][1]<18.44 or 103.87<path[i][1]<105.58) for i in rows)
(p/'measurements.json').write_text(json.dumps(q,indent=2)+'\n')
