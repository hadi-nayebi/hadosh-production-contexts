"""Render selected sections or the whole unit from the editable project, without touching the opening."""
from pathlib import Path
import os,sys,subprocess as sp,concurrent.futures as cf,time
R=Path(__file__).resolve().parent
scene=Path(sys.argv[1]).resolve();target=scene.parent
import json
clock={row['beat']:row for row in json.loads((R/'clock.json').read_text())}
split=round(next(word['t0'] for word in clock['B055']['words'] if word['w'].lower().strip('.,')=='boatness')*30)-15
last=round(clock['B056']['start']*30)
end=round(clock['B056']['end']*30)
assert 2219<split<last<end
slots=[(1,342),(343,802),(803,1365),(1366,1977),(1978,2218),(2219,split),(split+1,last),(last+1,end)]
def section(i):
 a,b=slots[i]
 out=target/f'block-{i}.mp4'
 if len(sys.argv)>2 and str(i) not in sys.argv[2:] and out.is_file():return
 with open(target/f'block-{i}.log','w') as outlog:
  sp.run(['blender','--factory-startup','-b','-t','1','-Y',str(scene),'--python-exit-code','1','-P',str(R/'export.py')],env=dict(os.environ,CLIP=str(out),SLOTS=f'{a} {b}',OPENBLAS_NUM_THREADS='1'),stdout=outlog,stderr=sp.STDOUT,check=True)
 print('rendered',i,round(time.monotonic()-t,2),flush=True)
t=time.monotonic()
with cf.ThreadPoolExecutor(max_workers=int(os.environ.get('WORKERS',4))) as pool:list(pool.map(section,range(len(slots))))
(target/'order.txt').write_text(''.join("file 'block-%d.mp4'\nduration %.10f\n"%(i,(b-a+1)/30) for i,(a,b) in enumerate(slots)))
sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',str(target/'order.txt'),'-c','copy','-video_track_timescale','15360',str(target/'picture.mp4')],check=True)
print('export',time.monotonic()-t,flush=True)
