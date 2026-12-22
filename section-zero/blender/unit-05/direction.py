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
def sweep(t,a,b,shoulder=.21):
 # A finite, continuous acceleration ramp at either end of a steady cruise.
 x=clamp((t-a)/(b-a)); z=min(x,1-x); k=shoulder
 y=(z-k*.5 if z>=k else z**3/k**2*(1-.5*z/k))/(1.-k)
 return y if x<.5 else 1.-y
PLAN=read(R/'motion-plan.json')
MOVE=PLAN['B053.1']
RETURN_FRAME=PLAN['B056']['first_frame']
# The return follows the same timing relative to the first B056 frame.
T0=(RETURN_FRAME-1)/30
TURN_START=T0+0.33666666666666667
TURN_END=TURN_START+4.71
BEGIN,CLOSE,LOCAL=MOVE['in']
RETURN,WIDE=MOVE['out']
def cubic(t,knots):
 # Cubic Hermite spans with matching screen velocities at every join.
 for (a,x,m),(b,y,n) in zip(knots,knots[1:]):
  if t<=b:
   u=clamp((t-a)/(b-a))
   return x+(y-x)*ease(u)+(b-a)*u*(1-u)*(m*(1-u)-n*u)
 return knots[-1][1]
def closeup(t):
 # A single dolly in and one withdrawal, underway during "straight lines".
 return sweep(t,BEGIN,CLOSE,.32) if t<RETURN else cubic(t,MOVE['withdrawal_zoom'])

def joint(t):
 # One visible branching point. Its coordinate is constrained to [FAR, O].
 # Interpolate screen x and invert the actual perspective to get its 3D
 # position. Neither the original far endpoint nor any of the tips moves.
 if t<=BEGIN or t>=WIDE: return FAR
 if LOCAL<=t<=RETURN:return O
 pixel=cubic(t,MOVE['junction' if t<LOCAL else 'withdrawal_junction'])
 slope=(pixel-640)/F
 basis=s.L+s.B*slope
 d=clamp((O-s.C).dot(basis)/back.dot(basis)/DIST)
 return FAR*d

def tangent_arc(joint,incoming,outgoing,d):
 # Unit directions u,v meet at J. Set back equal distances d on each ray.
 # The circle has R=d*cot(theta/2) and changes tangent in only one sense.
 # Evaluate at equal central angles with a stable small-angle half-sine.
 u,v=incoming,outgoing
 sn=u.cross(v).length;cs=max(-1.,min(1.,u.dot(v)))
 a=joint-d*u;b=joint+d*v
 yield a
 if sn<1.e-5:
  for i in range(1,32):yield a.lerp(b,i/32)
 else:
  angle=atan2(sn,cs);side=u.cross(v).cross(u).normalized()
  r=d*(1+cs)/sn if cs>=0 else d*sn/(1-cs)
  for i in range(1,32):
   q=i*angle/32
   yield a+u*(r*sin(q))+side*(2*r*sin(q/2)**2)
 yield b

def progress(t):
 # A single coordinate controls the orbit, camera distance and shaft styling.
 # There is no independent origin animation on the way back.
 approach=ramp(t,35.41,38.95)
 lead=ramp(t,40.10,41.50)*(1-ramp(t,41.50,42.88))
 travel=ramp(t,40.10,44.88)**2.13+.047*lead
 if t>=TURN_START:return 1-ramp(t,TURN_START,TURN_END)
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
 if t<23.50:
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
 fork=joint(t)
 advance=(fork-FAR).length
 bend=float(advance>.00005)
 if not bend:fork=FAR
 near=closeup(t)
 phase=progress(t)
 profile=ramp(phase,0,.40)
 wide=ramp(phase,.22,1.0)*(1-near)
 recollect=band(t,66.90,67.65,69.95,70.45)
 fade=band(t,74.24,75.82,TURN_START,TURN_END-.06)
 # One action per phrase. The light belongs to the shaft being described.
 tipbeat=band(t,59.01,60.08,61.03,61.70)
 shared=band(t,57.12,57.68,58.56,59.27)
 together=band(t,45.67,46.41,47.95,48.82)
 trace=band(t,50.17,50.66,51.21,51.64)
 same=band(t,70.75,71.54,73.07,73.97)
 glint=together+trace+same
 along=(-.21+1.42*ramp(t,45.67,48.82) if t<49 else
        1.21-1.42*ramp(t,50.17,51.64) if t<55 else
        -.21+1.42*ramp(t,70.75,73.97))
 anchor=band(t,38.81,39.32,39.52,40.16)
 if bend>.001:
  gauge=(2.35+1.1*shared)*depth(fork)/F
  line('Common run',FAR,fork,gauge,mix('F9CA79','FFE7AA',shared),1.,.50)
  if shared:
   sheen('common',fork-back*3.42,fork,gauge,'FFFBE1',-.15+1.22*ramp(t,57.19,58.79),.24,.96*shared)
 points={}
 for i,k in enumerate(names):
  p=tips[k]
  points[k]=p
  pix=depth(p)/F
  compare=1. if k in ('longship','hovercraft') else 0.
  depth_ratio=depth(O)/depth(p)
  delay=(1.22-(p-O).dot(s.B))*.48
  local_cue=pulse(t,60.05+delay,.81) if 58.9<t<61.76 else 0
  echo=pulse(t,49.33+clamp(.5*(p.dot(s.U)+1))*.52,.74)
  pop=tipbeat*.66+recollect*compare+.67*local_cue+.55*echo+.54*anchor
  depth_light=lerp(1.,max(.63,min(1.25,depth_ratio**1.9)),near)
  c=tint(HUES[k],(1-.55*fade)*(1-.62*recollect*(1-compare))*(1.+.34*pop+.22*echo)*depth_light*(1-.47*shared)*(1-.21*glint))
  radius=max(.0094*(1-.15*profile),pix*(1.60-.87*wide+.26*pop))
  headsize=max(.031,pix*(6.3-4.25*wide))*(1.+.10*pop)
  psize=max(.026,pix*(5.34-3.65*wide))*(1.+.19*pop)
  if bend:
   radius*=lerp(1.,depth_ratio**.94,near)
   headsize*=lerp(1.,depth_ratio**.58,near)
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
   # All thirteen colored branches start at the same moving corner.
   start=fork
   ray=(p-start).normalized()
   foreshortening=ray.cross((s.C-p).normalized()).length
   gap=math.dist(project(start),project(p))
   gauge=lerp(.52,1.,ramp(gap,22,105))
   headsize*=gauge
   psize*=gauge
   length*=gauge
   length=min(length*lerp(1.,min(3.40,1.12/max(foreshortening,.25)),near),(p-start).length*.37)
  cap=p-ray*(psize*.94);neck=cap-ray*length
  if bend>.001:
   incoming=back.normalized()
   angle=incoming.angle(ray,0.)
   trim=min(advance*.72,(neck-start).length*.63,.21-.141*ramp(angle,.92,2.86))
   arc=list(tangent_arc(start,incoming,ray,trim))
   for j,(a,b) in enumerate(zip(arc,arc[1:]+[neck])):
    overlap=(b-a).normalized()*.00075
    line('Arc | '+k+' '+str(j),a-overlap,b+overlap,radius,c,1,.39)
  else:line('Shaft | '+k,origin,neck+ray*length*.02,radius,c,1,.41)
  line('Head | '+k,neck,cap,headsize,c,1,.26 if k=='longship' else .46,'tip')
  sphere('Pin | '+k,p,psize,c,1,.62)
  sphere('Nucleus | '+k,p+s.B*psize*.88,psize*.42,mix(c,'FFFFFF',.6),1,.3,True)
 s.layer='05  /  Local and distant origins'
 light('Distant | hearth',fork,9.71+1.64*pulse(t,56.27,.70)+1.48*pulse(t,58.40,.72),'FFB650','FFF1B6',1.)
 if 65.45<t<82:
  import wires7
  wires7.wires(t)
 if t>73.78:
  import meaning
  meaning.average(t,points,FAR,mean)
 s.diag.append([s.f,round(t,5),*project(fork if bend>.001 else origin),*project(mean),*project(FAR),*[round(d,4) for p in points.values() for d in project(p)]])
