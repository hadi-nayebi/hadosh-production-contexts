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
def planeframe(n):
 # Hold the lower three-quarter view through the physical examples.
 # The map then opens out for the vector comparisons.
 if n<=169:
  t=ease((n-84)/85)
  return orbit(t*pi/3,(TOP[2]-.086)*(1-t)+t*5.52,.086+(.185-.086)*t)
 t=ease((n-1314)/71)
 return orbit(pi/3+(.457-pi/3)*t,5.52-.03*t,.185-.099*t)
def workshop_pose(n):
 return min(n,169) if n<=1314 else min(n,1385)
def plane(s):
 for n in [*range(84,170),*range(1314,1386)]:
  camera(s.camera,n,*planeframe(n))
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
 rng=[*range(84,170),*range(1315,1386)] if u==3 else list(range(1,98))
 for fr in dict.fromkeys(([169,1385,119,125,135,145,155,165,1350,1375] if u==3 else [97])+rng):
  render(s,fr,root/f'cam{fr:04}.png')
