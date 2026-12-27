"""Shift attention between the workshop, the suspended map and the terminal."""
import subprocess as sp
from functools import lru_cache
from pathlib import Path
from move import ease
def blend(f):
 return ease(max(0,min(1,(f-24)/73,(1839-f)/51)))
@lru_cache(maxsize=2)
def plate(src):
 f=int(Path(src).stem[-4:])
 u=blend(f)
 opts=['-vf',f'gblur=sigma={7*u:.4f},eq=brightness={-.143*u:.5f}:saturation={1-.26*u:.4f}'] if u>.0005 else []
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-i',str(src),*opts,'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
def optics(s):
 d=s.camera.data.dof
 d.use_dof=True
 for f,fstop,dist in [(1,64,5.49),(37,21,5.72),(97,.64,6.10),(1788,.64,6.10),(1839,64,4.0)]:
  d.aperture_fstop=fstop;d.focus_distance=dist
  d.keyframe_insert("aperture_fstop",frame=f)
  d.keyframe_insert("focus_distance",frame=f)
