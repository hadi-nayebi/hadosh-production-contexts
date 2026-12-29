"""Select affected presentation poses and reuse native samples when the mesh and local shot are static."""
from pathlib import Path
import json,subprocess as sp,numpy as np,os,sys,math
root=Path(__file__).resolve().parent;os.chdir(root)
def plan(u):
 start=4104 if u==3 else 8188
 points=json.load(open(f'marks{u}.json'))
 if u==3:points.update(json.load(open('early3.json')))
 fs=json.load(open(f'Chapter-1/inputs/cadence/unit-0{u}-R5.json'))
 start_at=min(int(k) for k in points)
 raw=sp.Popen(['ffmpeg','-nostdin','-xerror','-v','error','-filter_threads','1','-threads','1','-ss',str((start+start_at-1)/30),'-i','../audio/Original.mp4','-frames:v',str(len(fs)-start_at+1),'-vf','scale=960:540:flags=bilinear:in_color_matrix=bt709,format=rgb24','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 bypose={};unique={};idx={}
 for j in range(start_at,len(fs)+1):
  buf=raw.stdout.read(960*540*3); assert len(buf)==960*540*3
  src=np.frombuffer(buf,'u1').reshape(540,960,3)
  f=fs[j-1]
  if f in idx:continue
  row=points.get(str(f),{})
  # Each porcelain marker is a base with a smaller insert directly on it.
  pts=[[x,y,z] for name,(x,y,z,alpha) in row.items() if (name=='Porcelain pin' or int(name.split('.')[-1]) in (43,46,49,62,65) or int(name.split('.')[-1])>=68 and int(name.split('.')[-1])%2==0) and -z-6<x<960+z+6 and -z-6<y<540+z+6]
  did=(2977<=f<=3046) if u==3 else (708<=f<=791)
  if not pts and not did:continue
  key=tuple(tuple(x) for x in pts)
  check=[]
  for x,y,z in pts:
   x,y=round(x),round(y);r=math.ceil(z+8)
   check.append(src[max(0,y-r):y+r+1,max(0,x-r):x+r+1].astype('i2').copy())
  # Visible highlights and moving props invalidate a cache entry even when the camera rests.
  if not did:
   for rep,old in bypose.get(key,[]):
    if all((abs(a-b).mean()<=5.2 and (abs(a-b)>34).mean()<.012) for a,b in zip(check,old)):
     idx[f]=rep;break
  if f not in idx:
   idx[f]=f;unique[f]=dict(points=pts,exposure=did)
   if not did:bypose.setdefault(key,[]).append((f,check))
 assert raw.wait()==0
 print(u,start_at,len(idx),len(unique))
 json.dump(dict(poses=unique,ref=idx),open(f'jobs{u}.json','w'))
if __name__=='__main__':plan(int(sys.argv[1]))
