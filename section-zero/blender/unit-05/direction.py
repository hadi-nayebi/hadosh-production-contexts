"""Inside the computer. All cue positions in seconds of the approved local recording."""
import stage as s
from stage import *
HUES={'canoe':'81E2C1','kayak':'93DDE6','longship':'F6BAD2','coracle':'F1DB8C','runabout':'98BFFF','speedboat':'FFBB85','galleon':'FFA78A','yacht':'8CD7FF','hovercraft':'FF9FAD','houseboat':'78E1CC','cutter':'91D7F3','carrack':'FFCE8E','trireme':'D4B5F9'}
names=list(HUES)
tips={k:V(plate4['Map pin | '+k]['pos'])-V(plate4['Vector | '+k]['pos']) for k in names}
mean=sum(tips.values(),O.copy())/len(tips)
# Treat the shared component as a fixed depth along the viewing ray of the second print.
DIST=14.
FAR=-back*DIST
LOCAL=-back*2.14
DW=(F*sin(rad(83))-525*cos(rad(83)))*DIST/1010
DC=6.0
def closeup(t):
 # Retain the far joint on "origin". Start closing late in the word, then
 # use the pause before "Or" to settle. Hold through the straightening.
 return (.022*ramp(t,51.95,52.68)+.978*ramp(t,52.47,53.59))*(1-ramp(t,62.35,65.42))
def progress(t):
 # A single coordinate controls the orbit, camera distance and shaft styling.
 # There is no independent origin animation on the way back.
 approach=ramp(t,35.41,38.95)
 lead=ramp(t,40.10,41.50)*(1-ramp(t,41.50,42.88))
 travel=ramp(t,40.10,44.88)**2.13+.047*lead
 if t>=98.67:return 1-ramp(t,98.67,103.38)
 return (84*approach+926*travel)/1010
def shot(t):
 if t<33:
  import memory
  memory.shot(t)
  return
 # The orbit and the pullback are separate. No camera motion over 'keep the tips'.
 from math import atan,asin
 # Traversal follows the same optical path in both directions. Each point
 # on that path determines the whole camera transform, including distance.
 # On return the map collapses to one projection with no local adjustment.
 zoom=closeup(t)
 phase=1010*progress(t)
 start=1-(1-phase/1010)**12
 k=clamp((phase-84*start)/926)
 x0=640+19*start+466*k
 left=640-65*start-460*k
 d0=lerp(D4,D4+.30,start)
 d1=lerp(d0,DW,k**1.26)
 u=(640-left)/F
 theta=atan(u)+asin(clamp((x0-left)*d1/(DIST*F*sqrt(1+u*u))))
 q=Q(back,rad(-36.8)*k)@Q(up,-theta)@Q4
 d=1/lerp(1/d1,1/DC,zoom)
 x=x0-160*zoom
 y=360+7*start+43*k-63*zoom
 camera((q@Z)*d+(q@X)*((640-x)*d/F)+(q@Y)*((y-360)*d/F),q,1)
def frames(t):
 if t<21:
  import memory
  memory.frames(t)
def grille(t):
 if t<33:
  import memory
  memory.grille(t)
def light(n,p,r,c,core,opacity):
 # Draw the joint in front of the shaft caps; keep its diameter invariant to parallax.
 if opacity<.001:return
 x,y=project(p);z=.81/F
 sphere(n,screen(x,y,.81),r*z,c,opacity,.91)
 sphere(n+' | heart',screen(x,y,.80),r*.52*z,core,opacity,.85,True)
def vectors(t):
 if t<33:
  import memory
  memory.vectors(t);return
 s.layer='03  /  The 13 directions'
 # In the alternative drawing, the common segment flows through the local point.
 # Only the portion after this point curves. The tips themselves never move.
 bend=band(t,53.73,54.39,61.35,62.22)
 advance=ramp(t,53.65,55.43)
 fork=(-back*5.18).lerp(LOCAL,advance)
 near=closeup(t)
 phase=progress(t)
 profile=ramp(phase,0,.40)
 wide=ramp(phase,.22,1.0)*(1-near)
 recollect=band(t,66.90,67.65,69.95,70.45)
 fade=band(t,74.24,75.82,98.67,100.95)
 tipbeat=band(t,58.50,59.57,60.06,61.11)
 if bend>.001:
  line('Common run',FAR,fork,2.60*depth(fork)/F,'FFDF9F',ramp(bend,.94,1),.50)
 points={}
 for i,k in enumerate(names):
  p=tips[k]
  points[k]=p
  pix=depth(p)/F
  compare=1. if k in ('longship','hovercraft') else 0.
  pop=tipbeat*.8+recollect*compare
  c=tint(HUES[k],(1-.55*fade)*(1-.62*recollect*(1-compare))*(1.+.32*pop))
  radius=max(.0094*(1-.15*profile),pix*(1.60-.59*wide+.38*pop))
  headsize=max(.031,pix*(6.3-2.32*wide))*(1.+.10*pop)
  psize=max(.026,pix*(5.34-2.55*wide))*(1.+.19*pop)
  length=headsize*(2.91+.36*profile-.36*near)
  # A local reading exactly overlaps the long projection head-on.
  origin=FAR
  v=p-origin
  ray=v.normalized()
  # Keep arrowheads readable as the shaft points into the camera.
  actual=ray
  if phase<.56:
   a,b=project(origin);x,y=project(p);local=screen(a,b,depth(p))
   ray=(p-local).normalized().lerp(ray,ramp(phase,.12,.56)).normalized()
  if bend>.001:
   # The shared tangent relaxes quadratically into straight, separated ends.
   # Keep every lane on the same axial profile so that outer curves cannot
   # arc through an adjacent inner curve simply because its tip lies nearer.
   ell=.38
   outgoing=(p-fork-back*ell).normalized()
   ray=actual.lerp(outgoing,bend).normalized()
  cap=p-ray*(psize*.94);neck=cap-ray*length
  if bend>.001:
   # Interpolate the whole visible shaft between a straight line and the cubic
   # while the first common point sweeps left to right.
   w=(fork-FAR).dot(back)/((neck-FAR).dot(back))
   unbent=FAR.lerp(neck,w)
   start=unbent.lerp(fork,bend)
   if bend<.9999:line('Shaft | '+k,FAR,start,radius,c,1-bend**6,.41)
   last=start
   join=neck-fork
   span=join.dot(back)
   transverse=join-back*span
   for j in range(20):
    h=(j+1)*(2*ell)/19 if j<19 else span
    u=h/span
    side=(h*h/(4*ell) if j<19 else h-ell)/(span-ell)
    curve=fork+back*h+transverse*side
    pos=unbent.lerp(neck,u).lerp(curve,bend)
    diff=(pos-last).normalized()*.00195
    line('Arc | '+k+' '+str(j),last-diff,pos+diff,radius,c,1,.39)
    last=pos
  else:line('Shaft | '+k,origin,neck+ray*length*.02,radius,c,1,.41)
  line('Head | '+k,neck,cap,headsize,c,1,.46,'tip')
  sphere('Pin | '+k,p,psize,c,1,.62)
  sphere('Nucleus | '+k,p+s.B*psize*.88,psize*.42,mix(c,'FFFFFF',.6),1,.3,True)
 s.layer='05  /  Local and distant origins'
 light('Distant | hearth',origin,9.71,'FFB650','FFF1B6',1.)
 if bend>.001:light('Local | joint',fork,9.0,'FFBD65','FFF9CB',ramp(bend,.66,.975))
 if t>73.78:
  import meaning
  meaning.average(t,points,FAR,mean)
 s.diag.append([s.f,round(t,5),*project(fork if bend>.001 else origin),*project(mean),*project(FAR),*[round(d,4) for p in points.values() for d in project(p)]])
