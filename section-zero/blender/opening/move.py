"""Shared camera and workshop states through B047, in local frames."""
from stage import *
from mathutils import Vector
from math import atan2
def sight(eye,aim):
 return (Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
TARGET=(.1,-.58,1.384)
SLOPE=8*pi/180
DIST=6.28
LOW=(.1,-.58-DIST*cos(SLOPE),1.384+DIST*sin(SLOPE))
def orbit(ang,dist,high):
 return (.1,-.58-dist*sin(ang),high+dist*cos(ang)),(ang,0,0)
TILT=orbit(.457,5.49,.086)
def ease(v):return v*v*v*(10+v*(6*v-15))
def plane(s):
 for n in range(84,170):
  t=ease((n-84)/85)
  a,r=orbit(t*.457,(TOP[2]-.086)*(1-t)+t*5.49,.086)
  camera(s.camera,n,a,r)
 linear(s.camera)
def volume(s):
 # Tilt down and pull out just enough to leave headroom for speed.
 for n in range(1,98):
  t=ease((n-1)/96)
  a,r=orbit(.457+((pi/2-SLOPE)-.457)*t,5.49+(DIST-5.49)*t,.086+(TARGET[2]-.086)*t)
  camera(s.camera,n,a,r)
 linear(s.camera)
if __name__=='__main__':
 u=int(os.environ['UNIT'])
 s=workshop()
 root=Path(os.environ.get('CACHE','/tmp/opening'))/f'u{u}'
 root.mkdir(exist_ok=True,parents=True)
 (plane if u==3 else volume)(s)
 rng=list(range(84,170) if u==3 else range(1,98))
 for fr in [rng[-1]]+rng[:-1]:
  render(s,fr,root/f'cam{fr:04}.png')
