"""Render four contiguous blocks of the editable picture and join without re-encoding."""
import concurrent.futures as cf,os,subprocess as sp,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
from production import load
spec=load()
unit=spec['units'][5]
scene=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]).resolve()
assert scene.exists() and not dest.exists()
with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
 tmp=Path(tmp)
 cuts=[round(unit['frames']*i/4) for i in range(5)]
 def part(i):
  a,b=cuts[i:i+2]
  clip=tmp/f'clip{i}.mp4'
  with (tmp/f'{i}.log').open('w') as log:
   sp.run(['blender','--factory-startup','-b','-t','1','-Y',str(scene),'--python-exit-code','1','-P',str(R/'export.py')],env=dict(os.environ,CLIP=str(clip),SLOTS=f'{a+1} {b}',FILM_FPS=str(spec['fps']),OPENBLAS_NUM_THREADS='1'),stdout=log,stderr=sp.STDOUT,check=True)
  print('Rendered',a+1,b,flush=True)
  return f"file '{clip.name}'\nduration {(b-a)/spec['fps']:.12f}\n"
 with cf.ThreadPoolExecutor(max_workers=int(os.getenv('WORKERS','3'))) as pool:
  (tmp/'parts.txt').write_text(''.join(pool.map(part,range(4))))
 sp.run(['ffmpeg','-nostdin','-v','error','-f','concat','-safe','0','-i',str(tmp/'parts.txt'),'-c','copy','-video_track_timescale','15360',str(dest)],check=True)
