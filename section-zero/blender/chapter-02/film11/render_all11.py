"""Render the live scene, with replaceable native cache windows on one clock."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse, json, os, subprocess, tempfile, time
from join11 import FRAMES,ROOT,video_info,digest
W=ROOT/'windows'
# Windows do not add keys or split the camera. Rebuild all intersecting a change.
bounds=[1+355*i for i in range(14)]+[4971+300*i for i in range(15)]+[9471,9657,10127,10597,11067,11302,11537,12007,12471]
windows=list(zip(bounds,[i-1 for i in bounds[1:]]))
assert len(set(bounds))==len(bounds) and sorted(bounds)==bounds and bounds[-1]==FRAMES+1
def build(pair):
 a,b=pair
 with tempfile.TemporaryDirectory(dir=W) as t:
  v=Path(t)/f'{a}.mp4'; r=v.with_suffix('.json')
  with open(W/f'{a}.log','w') as out:
   t0=time.monotonic()
   subprocess.run(['bash','render11.sh',str(ROOT/'Chapter-2.blend'),'--range',str(a),str(b),'--film',str(v),'--receipt',str(r)],stdout=out,stderr=subprocess.STDOUT,check=True)
  assert [x['frame']for x in json.loads(r.read_text())]==list(range(a,b+1))
  video_info(v,b-a+1)
  v.replace(W/v.name);r.replace(W/r.name)
  print(a,b,round(time.monotonic()-t0,1),'s',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--jobs',type=int,default=1)
 p.add_argument('--range',type=int,nargs=2,metavar=('FIRST','LAST'),default=(1,FRAMES))
 p.add_argument('--resume',action='store_true',help='Skip only if both files exist. Use only to continue the same run.')
 args=p.parse_args()
 W.mkdir(exist_ok=True,parents=True)
 l,h=args.range
 assert 1<=l<=h<=FRAMES
 tasks=[(a,b)for a,b in windows if b>=l and a<=h and not (args.resume and (W/f'{a}.json').exists() and (W/f'{a}.mp4').exists())]
 with ThreadPoolExecutor(args.jobs) as pool:list(pool.map(build,tasks))
