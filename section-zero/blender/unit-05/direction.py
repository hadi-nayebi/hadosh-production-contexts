"""Inside the computer. All cue positions in seconds of the approved local recording."""
import stage as s
from stage import *
HUES={'canoe':'81E2C1','kayak':'93DDE6','longship':'F6BAD2','coracle':'F1DB8C','runabout':'98BFFF','speedboat':'FFBB85','galleon':'FFA78A','yacht':'8CD7FF','hovercraft':'FF9FAD','houseboat':'78E1CC','cutter':'91D7F3','carrack':'FFCE8E','trireme':'D4B5F9'}
names=list(HUES)
tips={k:V(plate4['Map pin | '+k]['pos'])-V(plate4['Vector | '+k]['pos']) for k in names}
mean=sum(tips.values(),O.copy())/len(tips)
# Use the R4 pin offsets in their original local basis. The drawing projects
# the common fourth coordinate onto the viewing direction of the workshop.
DIST=33.
FAR=-back*DIST
LENGTH=(mean-FAR).length
N=(mean-FAR).normalized()
Q5=back.rotation_difference(N)@Q4
UP5=Q5@Y
SPAN=1070.
DW=F*LENGTH/SPAN
DC=5.65
ANGLE=-76.8
def closeup(t):
 # Retain the far joint on "origin". Start closing late in the word, then
 # use the pause before "Or" to settle. Hold through the straightening.
 return (.003*ramp(t,51.95,52.68)+.997*ramp(t,52.48,53.59))*(1-ramp(t,62.35,65.42))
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
 phase=progress(t)
 start=1-(1-phase)**12
 k=clamp((phase*1010-84*start)/926)
 x0=640+22*start+503*k
 left=x0-SPAN*phase
 d0=D4+.30*start
 # Back away slowly at first. Only show the full foreshortening on "away".
 d1=exp(lerp(log(d0),log(DW),k**1.51))
 u=(640-left)/F
 theta=atan(u)+asin(clamp((x0-left)*d1/(LENGTH*F*sqrt(1+u*u))))
 q=Q(N,rad(ANGLE)*k**2.15)@Q(UP5,-theta)@Q5
 # Dolly toward the actual workshop origin without changing viewing angle.
 # Keep the lens perpendicular to the mean throughout the comparison.
 d=1/lerp(1/d1,1/DC,zoom)
 x=lerp(x0,730,zoom)
 y=lerp(360+7*start+45*k,381,zoom)
 target=mean.lerp(O,zoom)
 camera(target+(q@Z)*d+(q@X)*((640-x)*d/F)+(q@Y)*((y-360)*d/F),q,1)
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
def sheen(label,p,q,radius,color,pos,size,gain):
 # A soft exposure runs along the surface of the existing mesh. Its
 # silhouette and endpoints stay registered to the lit shaft throughout.
 if gain<=.001:return
 for j in range(14):
  a=max(0,pos+size*(j/7-1))
  b=min(1,pos+size*((j+1)/7-1))
  if b<=a:continue
  w=sin(pi*(j+.5)/14)**2
  line('Light on '+label+' '+str(j),p.lerp(q,a),p.lerp(q,b),
       radius*(1.025+.36*gain*w),color,w*gain,.84,flat=True)

def vectors(t):
 if t<33:
  import memory
  memory.vectors(t);return
 s.layer='03  /  The 13 directions'
 # In the alternative drawing, the common segment flows through the local point.
 # Only the portion after this point curves. The tips themselves never move.
 bend=band(t,53.73,54.33,61.35,62.22)
 advance=ramp(t,53.65,55.26)
 fork=-back*(2.92*(1-advance))
 near=closeup(t)
 phase=progress(t)
 profile=ramp(phase,0,.40)
 wide=ramp(phase,.22,1.0)*(1-near)
 recollect=band(t,66.90,67.65,69.95,70.45)
 fade=band(t,74.24,75.82,98.67,103.32)
 # One action per phrase. The light belongs to the shaft being described.
 tipbeat=band(t,58.21,59.28,60.23,61.13)
 shared=band(t,55.65,56.48,57.76,58.47)
 together=band(t,45.67,46.41,47.95,48.82)
 trace=band(t,50.37,51.13,52.14,52.57)
 same=band(t,70.75,71.54,73.07,73.97)
 glint=together+trace+same
 along=(-.21+1.42*ramp(t,45.67,48.82) if t<49 else
        1.21-1.42*ramp(t,50.37,52.57) if t<55 else
        -.21+1.42*ramp(t,70.75,73.97))
 anchor=band(t,38.81,39.32,39.52,40.16)
 if bend>.001:
  gauge=(2.35+1.1*shared)*depth(fork)/F
  line('Common run',FAR,fork,gauge,mix('F9CA79','FFE7AA',shared),(ramp(bend,.88,1) if t<=61.35 or bend>=.9999 else 0),.50)
  if shared:
   sheen('common',fork-back*3.42,fork,gauge,'FFFBE1',-.15+1.22*ramp(t,55.85,57.76),.24,.96*shared)
 points={}
 for i,k in enumerate(names):
  p=tips[k]
  points[k]=p
  pix=depth(p)/F
  compare=1. if k in ('longship','hovercraft') else 0.
  depth_ratio=depth(O)/depth(p)
  delay=(1.22-(p-O).dot(s.B))*.48
  local_cue=pulse(t,59.25+delay,.81) if 58.1<t<61.34 else 0
  echo=pulse(t,49.53+clamp(.5*(p.dot(s.U)+1))*.52,.74)
  pop=tipbeat*.66+recollect*compare+.67*local_cue+.55*echo+.54*anchor
  depth_light=lerp(1.,max(.63,min(1.25,depth_ratio**1.9)),bend)
  c=tint(HUES[k],(1-.55*fade)*(1-.62*recollect*(1-compare))*(1.+.34*pop+.22*echo)*depth_light*(1-.47*shared)*(1-.21*glint))
  radius=max(.0094*(1-.15*profile),pix*(1.60-.87*wide+.26*pop))
  headsize=max(.031,pix*(6.3-4.25*wide))*(1.+.10*pop)
  psize=max(.026,pix*(5.34-3.65*wide))*(1.+.19*pop)
  if bend:
   radius*=lerp(1.,depth_ratio**.94,bend)
   headsize*=lerp(1.,depth_ratio**.58,bend)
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
   # The last tangent must equal the actual workshop direction, even
   # when that direction points back against the common incoming shaft.
   straight_start=p-actual*(p-fork).length
   start=straight_start.lerp(fork,bend)
   if t>61.3:
    # Relax the bends at a shared depth, then separate the
    # tails. Keep the near ends together until the backward tips clear.
    h=1-bend
    axial=fork-back*(2.55*(1-(1-h)**1.14))
    w=(axial-FAR).dot(s.L)/(p-FAR).dot(s.L)
    start=axial.lerp(FAR.lerp(p,w),ramp(h,.38,1))
   ray=(p-start).normalized()
   foreshortening=ray.cross((s.C-p).normalized()).length
   if t>61.3:
    # Never let a strongly foreshortened tip swallow its short branch.
    gap=math.dist(project(start),project(p))
    gauge=lerp(.62,1.,ramp(gap,24,92))
    headsize*=gauge
    psize*=gauge
    length*=gauge
   length=min(length*min(3.40,1.12/max(foreshortening,.25)),(p-start).length*.42)
  cap=p-ray*(psize*.94);neck=cap-ray*length
  if bend>.001:
   if bend<.9999:
    if t>61.3 and h<.38:
     if i==0:line('Common run',FAR,start,2.35*depth(start)/F,'F9CA79',1.,.50)
    else:
     line('Shaft | '+k,FAR,start,radius,c,(1-bend**6) if t<61.3 else 1.,.41)
   last=start
   # The first tangent continues the incoming line. The terminal tangent
   # follows the original 3D vector. Relax both together on straightening.
   reach=(neck-start).length
   collar=min(.46,reach*.72)
   if t>61.3:
    collar*=1.-.5*ramp(1-bend,0,.50)
   h1=start+(start-FAR).normalized()*(.48*collar)
   h2=start+ray*(.42*collar)
   h3=start+ray*collar
   for j in range(25):
    if j==24:
     pos=neck
    else:
     u=(j+1)/24;v=1.-u
     pos=start*v**3+h1*(3*v*v*u)+h2*(3*v*u*u)+h3*u**3
    diff=(pos-last).normalized()*.0011
    line('Arc | '+k+' '+str(j),last-diff,pos+diff,radius,c,1,.39)
    last=pos
  else:line('Shaft | '+k,origin,neck+ray*length*.02,radius,c,1,.41)
  if glint:
   sheen(k,origin,neck,radius,mix(c,'FFF7DA',.72),along,.235,.89*glint)
  line('Head | '+k,neck,cap,headsize,c,1,.26 if k=='longship' else .46,'tip')
  sphere('Pin | '+k,p,psize,c,1,.62)
  sphere('Nucleus | '+k,p+s.B*psize*.88,psize*.42,mix(c,'FFFFFF',.6),1,.3,True)
 s.layer='05  /  Local and distant origins'
 light('Distant | hearth',origin,9.71+1.81*pulse(t,52.27,.56),'FFB650','FFF1B6',1.)
 if bend>.001:light('Local | joint',fork,9.0+2.22*pulse(t,55.24,.55)+2.41*pulse(t,57.68,.72),'FFBD65','FFF9CB',ramp(bend,.66,.975)*(1-ramp(t,61.26,61.45)))
 if 65.45<t<82:
  import wires7
  wires7.wires(t)
 if t>73.78:
  import meaning
  meaning.average(t,points,FAR,mean)
 s.diag.append([s.f,round(t,5),*project(fork if bend>.001 else origin),*project(mean),*project(FAR),*[round(d,4) for p in points.values() for d in project(p)]])
