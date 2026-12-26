"""Render editable Blender actors at 30 fps over the matching Cycles workshop.
The empty workshop is evaluated once for each static camera. Camera transitions
use the complete Cycles scene or the corresponding sequence of native backgrounds.
"""
import sys,os,bpy,subprocess as sp,time
import os as _os, sys as _sys; _sys.path.insert(0,_os.environ.get('SZ_KIT','/home/hatch/workspace/projects/section-zero-blender/kit')); import eval_state as _ES  # RENDER-STATE-EVAL: evaluated-state frame reuse (kit/eval_state.py)
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import fast,focus,move,retime
s=bpy.context.scene
u=s['unit']
ORIG=retime.mapper(s.get('retime'))   # re-timed scene: backdrop poses stay keyed to original frames
work=Path(os.environ.get('CACHE','/tmp/opening'));out=work/('u%d'%u);out.mkdir(exist_ok=True,parents=True)
actors=[o for o in s.objects if o.get('lesson')==u and not o.get('background')]
def read(path):
 return sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(path),'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
def bg(f):
 f=ORIG(f)
 if u==2 and f<59:return out/f'cam{f:04}.png',f<39
 if u==3 and f>=84:
  return out/f'cam{move.workshop_pose(f):04}.png',False
 if u==4:
  if f<97:return out/f'cam{f:04}.png',False
  if f>=1788:return out/f'full{f:04}.png',f>=1859
  return out/'cam0097.png',False
 return work/'u2/cam0059.png',False
lo=int(os.environ.get('LO',1));hi=int(os.environ.get('HI',s.frame_end))
dst=out/os.environ.get('OUT','picture.mp4')
cmd=['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-an','-c:v','libx264','-crf','14','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-g','120','-movflags','+faststart',str(dst)]
p=sp.Popen(cmd,stdin=sp.PIPE)
r=None;last=None;lastbg=None
curves=[c for a in bpy.data.actions for c in a.fcurves]
start=time.monotonic();number=0
try:
 for f in range(lo,hi+1):
  path,complete=bg(f)
  state=(path,_ES.frame_signature(s,f) if not _os.environ.get('FULL_RENDER') else f)
  if state!=last:
   if complete:rgb=read(path)
   else:
    if r is None:r=fast.Renderer(s,actors,focus.plate(path) if u==4 else path)
    elif lastbg!=path:r.background(focus.plate(path) if u==4 else path)
    lastbg=path
    s.frame_set(f)
    rgb=r.render()
   number+=1;last=state
  assert len(rgb)==1280*720*3
  p.stdin.write(rgb)
  if f%100==0:print('FRAME',f,number,'distinct',round(time.monotonic()-start,1),flush=True)
finally:p.stdin.close()
assert p.wait()==0
print('Done',u,lo,hi,number,dst,dst.stat().st_size,round(time.monotonic()-start,2))
