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
camera=np.loadtxt(p/'camera.csv',delimiter=',')
last=json.loads((src/'clock.json').read_text())[-1]
turn=last['start']+.33666666666666667
end=turn+4.71
final=round(last['end']*30)
assert camera.shape==(final,13) and np.isfinite(camera).all()
assert not any(q[n]['conflicts'] for n in ('frame_margin','label_margin','tip_margin'))
assert np.allclose(camera[:,0],np.arange(1,final+1))
def frame(t):return int(round(t*30))+1
def at(t):return path[frame(t)]
def pins(t):return at(t)[8:].reshape(-1,2)
def exposure(m,t):
 r=json.load(open(src/f'plate{m}.json'))
 anchor=np.array([640,360])
 errors=[np.linalg.norm(anchor+.775*(np.array(r['Map pin | '+n]['coord'])-np.array(r['Vector | yacht']['coord']))-v) for n,v in zip(names,pins(t)) if 'Map pin | '+n in r]
 return max(errors)
for m,lo,hi in [(3,7.45,8.90),(4,17.8,23.50)]:
 error=max(exposure(m,(f-1)/30) for f in range(frame(lo),frame(hi)+1))
 q[f'photo_{m}_pin_error_px']=float(error)
 assert error<.003,(m,error)
def fixed(a,b):
 v=camera[frame(a)-1:frame(b),2:9]
 drift=np.max(np.abs(v-v[0]))
 assert drift<.00001,(a,b,drift)
 return float(drift)
for a,b in [(11.6,23.5),(33,35.4),(39,40.07),(44.9,51.63),(54.47,61.50),(66.31,turn-.01),(end+.02,(final-1)/30)]:
 q['pose_drift_'+str(a)+'_to_'+str(b)]=fixed(a,b)
def projected(t):return float(at(t)[4]-at(t)[6])
cues=[39,40.1,41.4,42.11,42.87,43.56,43.85,44.15,44.52,44.88,52.27,54.47,55.6,57.3,59.56,turn,turn+2.32,turn+4.31,end+.02]
q['cues']=[dict(time=t,frame=frame(t),horizontal_origin_to_mean_px=round(projected(t),2),tip_spread_y_px=round(float(np.ptp(pins(t)[:,1])),2),projected_mean_span_px=round(float(np.linalg.norm(at(t)[4:6]-at(t)[6:8])),3)) for t in cues]
assert projected(41.4)>projected(40.1)+35
assert projected(42.11)<330 and projected(42.87)<500
assert 690<projected(43.56)<projected(43.85)<860
assert projected(44.15)<990<projected(44.52)<projected(44.88)
assert projected(44.88)>1000 and at(52.27)[2]>115 and at(52.55)[2]>150
assert max(np.abs(pins(54.47)-pins(61.5)).ravel())<.003
assert np.ptp(pins(54.47)[:,1])>460 and 77<np.ptp(pins(44.9)[:,1])<93
assert np.ptp(pins(42.87)[:,1])>235
assert abs(at(57.3)[2]-camera[frame(57.3)-1,9])<.003
assert abs(at(57.3)[3]-camera[frame(57.3)-1,10])<.003
assert (pins(57.3)[:,0]<at(57.3)[2]).sum()==7
assert 70<at(53.2)[2]<at(55.67)[2]<at(56.30)[2]<760
assert np.max(abs(pins(33.1)-pins((final-2)/30)))<.002
assert np.max(abs(camera[frame(35.2)-1,2:9]-camera[-1,2:9]))<.00001
for a,b,sign in [(35.4,44.88,1),(turn,end+.02,-1)]:
 depth=np.array([path[f][4]-path[f][6] for f in range(frame(a),frame(b)+1)])
 assert np.min(sign*np.diff(depth))>-.005 and min(depth)>-.002 and max(depth)>1069
q['tag_count']=len(bounds)
# Test both sides of the optical path against the same mean ray.
for t in (33,35.4,end+.02,(final-2)/30):
 assert np.linalg.norm(at(t)[4:6]-at(t)[6:8])<.01
for t in (44.90,48.80,54.40,64.15,67.01,80.78,turn-.17):
 r=pins(t)-at(t)[6:8]
 m=at(t)[4:6]-at(t)[6:8]
 transverse=abs(r[:,1]*m[0]-r[:,0]*m[1])
 assert (r@m).min()>0 and np.max(transverse/(r@m))<.05

q['max_step_on_return_px']=float(np.max(np.linalg.norm(np.diff([pins(i/30) for i in range(frame(turn)-1,frame(end)+8)],axis=0),axis=2)))
assert q['max_step_on_return_px']<11
(p/'measurements.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps(q['cues'],indent=1))

for a,b,sign in [(51.65,54.46,1),(61.50,65.90,-1)]:
 sequence=[np.ptp(pins(i/30)[:,1]) for i in range(round(a*30),round(b*30)+1)]
 assert min(sign*np.diff(sequence))>-.003 and np.ptp(sequence)>460
 assert max(abs(np.diff(sequence)))<9
assert at(62.41)[2]<675 and at(63.07)[2]<580
