from pathlib import Path
import os,sys,bpy,time
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
import fast,focus,move
s=bpy.context.scene;u=s['unit']
cache=Path(os.environ.get("CACHE","/tmp/opening"))
p=cache/"preview"
p.mkdir(parents=True,exist_ok=True)
actors=[o for o in s.objects if o.get('lesson')==u and not o.get('background')]
r=fast.Renderer(s,actors,os.environ.get('BG',str(cache/"u2/cam0059.png")))
start=time.monotonic()
prev=59
for f in map(int,sys.argv[-1].split(',')):
 if u==3 and f>=84:r.background(str(cache/("u3/cam%04d.png"%move.workshop_pose(f))))
 if u==4:r.background(focus.plate(str(cache/"u4")+"/" +('full%04d.png'%f if f>=1788 else 'cam%04d.png'%min(f,97))))
 if u==2:r.background(str(cache/("u2/cam%04d.png"%min(f,59)))) if f<=59 or prev<59 else None
 prev=f
 s.frame_set(f)
 r.render(str(p/f'u{u}-{f:04d}.png'))
 print('FRAME',f,round(time.monotonic()-start,3))
