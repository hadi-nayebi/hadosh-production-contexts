"""One live map, with explicit translation observations and shared unknowns."""
from lectern09 import *
SOURCE='07 • Parallel text'
TRAIN='08 • Training'
details=B.spec(str(S),'examples')

def page():
 # A low row of the original source signs leaves the map intact.
 h=sheet('Translation • leaf',SOURCE,640,625)
 g=SOURCE
 env=fade(34.43,35.14,39.65,40.35)
 stroke('Source rule',g,h,[(-481,40,0),(481,40,0)],(.08,.24,.28,1),1.15,env,(34.44,36.94))
 sources=details['sources']
 for i,(name,on) in enumerate(sources):
  x,y=(-429+227*i,0)
  win=fade(on-.24,on,39.43,40.06)
  word=caption('Source • '+name,g,h,name,(x+112,y,4),42,pale,win)
  end=sources[i+1][1] if i+1<len(sources) else 38.44
  gain(word,[(on-.2,.9),(on,1.16),(end-.22,1.1),(end,.78)])
  if i==0:
   for side in (-1,1):
    points=[(x,y-11,4),(x,y+11,4),(x+side*16,y+14,4),(x+side*16,y-8,4),(x,y-11,4)]
    stroke('Book leaf',g,h,points,paper,1.55,win)
  elif i==1:
   caption('Section mark',g,h,'§',(x,y,4),37,paper,win)
  elif i==2:
   plate('Browser rim',g,h,(x,y,4),36,26,4,teal,win,1.55)
   stroke('Browser bar',g,h,[(x-17,y+5,5),(x+17,y+5,5)],teal,1.15,win)
  else:
   for j in (-1,1):
    plate('Subtitle',g,h,(x,y+5*j,4),23+4*j,3.2,1,chalk,win)
   for side in (-1,1):
    stroke('Film gate',g,h,[(x+side*12,y+13,4),(x+side*18,y+13,4),
           (x+side*18,y-13,4),(x+side*12,y-13,4)],teal,1.55,win)
 return h

# Use the inverse performance clock so every shot follows the voice at any speed.
import clock09
timing=clock09.curve(clock09.points())
def T(seconds):
 lo,hi=0.,89.967
 for _ in range(23):
  mid=(lo+hi)/2
  if timing(mid*30+1)<seconds*30+1:lo=mid
  else:hi=mid
 return (lo+hi)/2
def VEL(t):return (timing(t*30+1)-1)/30
def envelope(a,b,c,d,w=1.):return fade(*map(T,(a,b,c,d)),w)
def curve_rig(n,ends,a,b,live,g,c,w,env,sign=1,cap=1.):
 # Cubic handles are native Blender control points. Endpoint motion is
 # evaluated by the same function that keys the two shared arrow profiles.
 data=bpy.data.curves.new(n,'CURVE');data.dimensions='3D';data.bevel_depth=w;data.bevel_resolution=2;data.resolution_u=20
 data.materials.append(ink)
 spl=data.splines.new('BEZIER');spl.bezier_points.add(1)
 for p in spl.bezier_points:p.handle_left_type=p.handle_right_type='FREE'
 curve=obj(n,data,g,map0);curve.color=c;exposed(curve,env)
 keys(data,'bevel_factor_end',[(T(a+.09),.0001),(T(a+.59),1.)])
 def controls(t):
  p,q=ends(t)
  sec=VEL(t);d=(p-q).length
  m=norm(p+q);v=norm(p.cross(q))
  # A loose arch becomes taut as the pair draws closer. Keep both
  # handles out of the sphere, and a small crest even at convergence.
  bend=(1-ramp(sec,a+.36,a+(b-a)*.79))
  n=m*d*(.095+.145*bend)*cap+v*(sign*d*(.103+.138*bend))
  return p,p.lerp(q,.29)+n,p.lerp(q,.71)+n,q
 def pos(t,u):
  p,r,s,q=controls(t)
  return p*((1-u)**3)+r*(3*(1-u)**2*u)+s*(3*(1-u)*u*u)+q*(u**3)
 for f in range(frame(T(a)),frame(T(b)) + 6,3):
  t=(f-1)/30;p,r,s,q=controls(t)
  for pt,x,h,handle in [(spl.bezier_points[0],p,r,'handle_right'),(spl.bezier_points[1],q,s,'handle_left')]:
   kf(pt,'co',f,x);kf(pt,handle,f,h)
 # A short illuminated part of the same arc carries the signal in both
 # directions. No point is parked atop an arrowhead.
 if live:
  for i in range(2):
   chipdata=data.copy()
   chipdata.animation_data.action=data.animation_data.action.copy()
   chipdata.bevel_depth=w*1.68
   o=obj(n+' • light '+str(i),chipdata,g,map0);o.color=pale
   t0=a+.49+.49*i
   exposed(o,envelope(t0,t0+.135,t0+.51,t0+.74,.97))
   for label,initial,final in [('bevel_factor_start',.03,.86),('bevel_factor_end',.13,.96)]:
    fc=chipdata.animation_data.action.fcurves.find(label)
    if fc:chipdata.animation_data.action.fcurves.remove(fc)
    if i:initial,final=final,initial
    keys(chipdata,label,[(T(t0),initial),(T(t0+.75),final)])
 return curve
def learn(j,entry,live=True,reprise=False):
 a,b,k,x,l,y=entry
 prefix=('Example ' if live else 'Link ')+str(j+1)+' • '+k+' / '+l
 group_id='08a • '+prefix if live else '08b • Related translations'
 def adjust(k,index):
  p=norm(tips[k]);u,v=norm(p.cross(Y)),norm(p.cross(p.cross(Y)))
  choose=j*1.71+index*2.19
  return norm(p+(u*sin(choose)+v*cos(choose))*(.057 if live else .14))
 v1,v2=adjust(k,1),adjust(l,2)
 def ends(t):
  s=VEL(t);z=b-a
  amount=(.247 if live else .145)*(1.08*ramp(s,a+.45,a+.72*z)-.08*ramp(s,a+.72*z,a+.89*z))
  d=36.65 if live else 34.1
  pair=[norm(v1.lerp(v2,amount))*d,norm(v2.lerp(v1,amount))*d]
  if live and j==5:
   # With only this relation, a common swing about the difference
   # leaves the difference unchanged. Other observations remove that freedom.
   delta=norm(v1-v2)
   swing=.081*math.sin(2*pi*ramp(s,a+.48,b-.09))
   return [Quaternion(delta,swing)@v for v in pair]
  return pair
 colors=[tones[k],tones[l]]
 ramp1=envelope(a-.07,a+.32,b-.34,b+.025,1. if live else .54)
 for i,name in enumerate([k,l]):
  color0=boost(tint(colors[i],.16),1.72 if live else .96)
  original=ends(T(a))[i]
  arr=arrow(prefix+' | '+name,group_id,map0,zero,original,color0,.136,1.9,.54)
  allparts(arr,ramp1)
  for f in range(frame(T(a)) - 3,frame(T(b)) + 5,3 if live else 6):
   t=(f-1)/30
   p=ends(t)[i]
   morph(arr,t,zero,p,*((.187,2.68,.641) if live else (.064,1.31,.261)))
  if live:
   # A few frames of the original bearing and the sweep of its actual tip
   # provide a stable before/after cue from the travelling camera.
   ghost=arrow(prefix+' • before '+name,group_id,map0,zero,original,colors[i],.071,1.5,.34)
   allparts(ghost,envelope(a+.38,a+.79,b-.55,b-.06,.34))
   ps=[ends(T(a+.43+(b-a)*.58*q/24))[i] for q in range(25)]
   trail=arc(prefix+' • trail '+name,group_id,map0,ps,tint(colors[i],.35),.070)
   exposed(trail,envelope(a+.44,a+.74,b-.38,b-.065,.76))
   keys(trail.data,'bevel_factor_end',[(T(a+.42),.0001),(T(a+(b-a)*.76),1.)])
 # Attach a newly learned strand to the live language means. It survives the example.
 env=envelope(a+.04,a+.50,b-.40,b,.99 if live else .52)
 curve_rig(prefix,ends,a,b,live,group_id,boost(pale,1.54) if live else tint(colors[1],.235),.124 if live else .053,env,(-1)**j)
 if live:
  caption_pair(prefix,entry,ends,group_id,j)
 return ends
def caption_pair(n,entry,ends,g,j):
 a,b,k,x,l,y=entry
 env=envelope(a+.016,a+.294,b-.258,b-.006)
 for i,(tag,phrase) in enumerate([(k,x),(l,y)]):
  color1=tint(tones[tag],.14)
  sign=1 if not i else -1
  start=ends(T((a+b)*.5))[i]
  dest=pixel(T((a+b)*.5),start)
  cy=max(195,min(477,dest.y))
  cx=[176,1104][i]
  h=sheet(n+' • '+tag+' label',g,cx,cy)
  caption(n+' • '+tag+' name',g,h,tag,(0,27,3),42,color1,env)
  caption(n+' • '+tag+' phrase',g,h,phrase,(0,-20,3),min(46,645/max(1,len(phrase))),pale,env)
  # A hairline, carried by the optical mount, tracks the moving physical
  # arrow tip. The last few pixels remain free around the arrow silhouette.
  line=stroke(n+' • '+tag+' guide',g,h,[(0,0,0)]*4,tint(tones[tag],.18),.87,envelope(a+.05,a+.34,b-.29,b-.01,.76))
  for f in range(frame(T(a))-3,frame(T(b))+6,2):
   t=(f-1)/30;end=pixel(t,ends(t)[i]);dy=cy-end.y;dx=end.x-cx
   beamstart=sign*max(94,len(tag)*9.5+12)
   for pt,xy in zip(line.data.splines[0].points,[(beamstart,24),(sign*144,24),(.62*dx+sign*66,dy), (dx-sign*12,dy)]):
    kf(pt,'co',f,(*xy,0,1))
  keys(h,'location',[(T(a),(cx-640-10*sign,360-cy,0)),(T(a+.36),(cx-640,360-cy,0)),(T(b-.32),(cx-640,360-cy,0)),(T(b),(cx-640+8*sign,360-cy,0))])
def create():
 page()
 orbit=clock09.read('orbit')
 for i,row in enumerate(orbit['pairs']):learn(i,row)
 # Secondary observations accumulate through the lesson, with greater
 # density at 'millions' and 'many directions at once'.
 for phase,(start,stop,step) in enumerate([(28.7,34.7,.75),(34.75,37.21,.82),(41.91,47.91,.154)]):
  a=start
  while a<stop:
   j=round(a*100)
   eye,_=pose(T(a+.84));front=norm(eye)
   rng=random.Random(j)
   options=[k for k in tips if norm(tips[k]).dot(front)>.19]
   rng.shuffle(options)
   k=options.pop()
   l=next((w for w in options if -.08<norm(tips[k]).dot(norm(tips[w]))<.81),options[0])
   learn(j,(a,min(a+2.21,49.30),k,None,l,None),False)
   a+=step
 # One quiet reminder as the calculator returns to the same atlas.
 for i,(k,l) in enumerate((('English','Spanish'),('Spanish','Portuguese'),('Spanish','French'),('French','German'),('German','Dutch'),('English','Dutch'),('Danish','Swedish'),('Catalan','Italian'))):
  learn(i+5000,(70.94+i*.34,74.58+i*.103,k,None,l,None),False,True)
