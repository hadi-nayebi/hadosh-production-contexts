"""The reverse ride. Parent grids, shafts, labels and the flight use one survey.
The camera, not the boat line, supplies every change of scale on the ride.
All distances are in the basis of the inherited boat vector.
"""
from space10 import *
route=B.spec(str(S),'route')
stations=route['stations']
leg='10 • One continuous ride'
match='15 • The five steps'
night=color('#325b75');warm=color('#ffbf63',2.1);jade=color('#5ddcb4',1.3)
peach=color('#ffae63',1.6);sky=color('#6fccff',1.6)
palette=[sky,peach,color('#aba2ff',1.45),jade,color('#cb769c',1.45),color('#e2cc79',1.51)]
d=V(route['offset'])
# Acceleration eases into and out of the final crossing. Starting slope
# is continuous with the approach module, even in a solo shot rebuild.
flight=[[32,L+1+.62*3],[35,L+1]]+[[t,z] for k,z,t,n in stations]+[[84.6,2.22],[87.6,1.195],[92.8,1.148],[97,1.13]]
def camera_z(t):return pchip(flight,t)[0]
def eye(t):
 return V((-.285+.259*ramp(t,81.48,85.6),.082+.007*ramp(t,84,87.8),camera_z(t)))
def pose(t):return Q@eye(t),Q.copy()
def base(t):return max(0.,camera_z(t)-1.-.195*ramp(t,83.7,87.6))
def samples(a,b):
 return [a]+[i/10 for i in range(int(a*10)+1,int(b*10))]+[b]
def text_at(n,txt,par,p,xy,a,b,h=46,c=pale,g=leg,fadein=.47,fadeout=.46):
 result=title('Ride • '+n,txt,par,p,a,a+fadein,b-fadeout,b,xy,g,c,h)
 o=bpy.data.objects['Shade | Ride • '+n]
 o.data=o.data.copy();o.data.offset=.039
 return result
def orbit(n,par,g,r,c,radius,env,start=0,end=2*pi,axes=(X,Y)):
 ps=[r*(axes[0]*cos(th)+axes[1]*sin(th)) for th in [interp(start,end,i/96) for i in range(97)]]
 o=arc(n,g,par,ps,c,radius);exposed(o,env);return o
def ember(n,g,par,c,r,env):
 for i,(k,alpha) in enumerate([(1,1),(1.7,.28),(2.8,.12),(4.8,.06)]):
  part=dot(n+' • '+str(i),g,par,zero,c,r*k)
  exposed(part,[(t,v*alpha) for t,v in env])
def station(i):
 name,z,t,count=stations[i]
 g='%02d • '%(11+i)+name.capitalize()
 pt=anchor('Junction | '+name,Z*z,g,road)
 pt['family']=name;pt['cross_sec']=t;pt['count']=count
 # Green spatial grid at each plane, with soft outer taper and an
 # off-axis perspective. It opens from an original point of light.
 tilt=rot('Y',(-.25,.3,-.24,.29)[i])@rot('X',(.48,-.52,.45,-.4)[i])
 local=anchor('Plane | '+name,zero,g,pt);local.rotation_quaternion=tilt.to_quaternion()
 radius=.785
 a=(35.1,43,57.28,71.6)[i]
 env=fade(a,a+2.35,t-.84,t+.11,.58)
 for k in range(-6,7):
  dist=k*radius/7;w=sqrt(radius**2-dist**2)
  for j,(u,v) in enumerate(((X,Y),(Y,X))):
   o=stick('Grid | %s • %s.%d'%(name,j,k),g,local,u*dist-w*v,u*dist+w*v,jade if k==0 else color('#359778'),.00185 if k==0 else .00087)
   exposed(o,[(b,v*(.73 if k==0 else .76-.058*abs(k))) for b,v in env])
 orbit('Rim | '+name,local,g,radius,jade,.00145,[(x,y*.7) for x,y in env])
 orbit('Bearing | '+name,local,g,.104,jade,.00195,fade(a+.4,a+2,t-1.26,t-.51))
 ember('Hub | '+name,g,pt,warm,.013,fade(a,a+1.94,t-1.67,t-.74))
 # Family members approach from distinct bearings and depths. One
 # tangent, at the local origin, then a smooth transition into the shaft.
 xs=[2.64,2.05,3.65,4.29]
 for k in range(count):
  th=.22+i*.58+2*pi*k/count+.043*sin(19*k+.44)
  rr=(.64+.38*(.5+.5*cos(th*3-.4))+i*.015)
  side=X*cos(th)*rr+Y*sin(th)*rr*.7
  vz=(.09+.67*(.5+.5*sin(k*4.7+.33*i)))*xs[i]
  # Keep the canoe on the far side of the near cone of bearings.
  if i==0 and k==2:
   side.x-=.243
   vz*=.53
  tip=side+Z*vz
  start=a+.47+(k%3)*.38+.13*(k//3)
  birth=start+1.26
  control=Z*(.24*tip.length)
  tang=norm(tip-control);h=.065
  end=tip-tang*(h*.92)
  pts=[control*(2*u*(1-u))+end*u*u for u in [j/32 for j in range(33)]]
  shade=palette[(k+i)%len(palette)]
  o=arc('%s | %02d arm'%(name,k+1),g,pt,pts,shade,.0048)
  head=item('%s | %02d head'%(name,k+1),'Shared head',g,pt,tip-tang*h,shade)
  quat(head,tang);head.scale=(.021,.021,h)
  pair=[o,head]
  # Keep foreground type and the carried perpendicular step clear while
  # the side bearings sweep past. Clear the nearest spokes first.
  dim=(40.2,49.75,63.41,75.5)[i]
  close=(41.84,55.47,69.23,80.18)[i]
  level=(.34,.27,.17,.18)[i]
  allparts(pair,[(start,0),(birth,.73),(max(birth+.14,dim-1.49),.67),(dim,level),(close-.98,level),(close,0)])
  # Reserve contrast for the step as these peripheral rays approach.
  for o in pair:gain(o,[(birth,1),(max(birth+.14,dim-1.3),.78),(dim,[.49,.29,.16,.23][i]),(close-.84,.13)])
  if i==0 and k in [2,5,6]:
   word=['canoe','kayak','yacht'][[2,5,6].index(k)]
   text_at('fleet '+word,word,pt,tip,(0,28 if k!=6 else -31),birth-.33,t-3.28,35,tint(shade),g)
def route_line():
 # Fill one dashed parent per passage. No infinite extension beyond the
 # common origin. The moving step always touches the same physical line.
 runner=anchor('Ness | carrier',zero,leg,road)
 keys(runner,'location',[(t,Z*base(t)) for t in samples(35.,88.)])
 env=[(34.96,0),(35,1),(86.02,1),(87.42,0)]
 for i,(n,z,t,N) in enumerate(stations):
  origin=Z*z;end=Z*(stations[i+1][1] if i<3 else 0)
  start=(37,42.42,56.1,70.61)[i]
  zhigh=stations[i-1][1] if i else L
  # Variable length of the active section up to the moving step.
  m=stick(n+' • current',leg,road,origin,Z*zhigh,pale,.009)
  for u in samples(start-2,t):
   key(m,'scale',u,(.009,.009,max(.000005,min(zhigh-z,base(u)-z))))
  exposed(m,[(start-(2.034 if not i else 1.86),0),(start-(2 if not i else 1.5),1),(t,1),(t+.02,0)])
  # Dash-to-solid transition in the same space as each arriving grid.
  v0=z-1.
  for k in range(12):
   z1=z-.307*k;z2=z1-.158
   o=stick(n+' • continuation %02d'%k,leg,road,Z*z1,Z*z2,warm,.011)
   exposed(o,fade(t-6.04,t-4.14,t-1.76,t-1.37,1.))
 end=stick('Final • into the common center',leg,road,zero,Z*4.68,pale,.009)
 for t in samples(79.8,88.):key(end,'scale',t,(.009,.009,max(.000005,min(4.68,base(t)))))
 exposed(end,fade(80.06,80.39,86.4,87.34))
 step=arrow('Step | boat',leg,runner,zero,d,mint,.0054,.032,.014)
 allparts(step,[(34.96,0),(35,1),(97.3,1),(98.6,0)])
 text_at('last boat','boat',runner,zero,(0,-39),82.65,84.81,32,pale,match,.26,.46)
 text_at('permanent','ness',runner,d,(0,45),35.1,84.74,54,mint)
 for k,(word,a,b) in enumerate([('boat',35.1,41.21),('boat',42.16,54.9),('invention',55.27,69.47),('idea',70,80.5),('noun',81.2,82.55)]):
  text_at('bearing %d'%k,word,runner,zero,(0,-48),a,b,49)
 return runner
def examples(runner):
 # The spare steps are keyframed through the ride. The labels drop away
 # between families and the four earlier examples rejoin over the hub.
 for i,(word,px,a,b,j) in enumerate([
  ('house',292,46.05,49.55,0),('new',176,62.14,64.96,1),
  ('useful',442,62.98,65.91,2),('clever',710,63.85,66.98,3)]):
  par=anchor('Parallel | '+word,zero,match,runner)
  x=(px-995.)/F
  q=(-2,-1,1,2)[i]*.115
  keys(par,'location',[(45,X*(x-.035)),(a,X*(x-.018)),(b,X*x),(b+5,X*(x+.014)),(80,X*(x+.014)),(82.48,X*q),(85.56,X*q),(87.48,zero)])
  end=55.93 if not i else 70.8
  text_at(word,word,par,zero,(0,-48),a,end,46,pale,match)
  arrow0=beam('Suffix | '+word,match,par,zero,d,mint,.0054,b-.25,b+.47,fade(b-.37,b+.25,end-.48,end),5.93)
  # This exact geometry returns for the alignment, even if its base
  # stopped being visible once we passed the example.
  for o in arrow0:
   vis(o,[(b-.37,end),(82.2+.15*i,87.64)])
   opacity(o,[(82.2+.15*i,0),(82.91+.16*i,.88),(87.35,.95),(87.64,0)])
  text_at(word+' ending',word+'ness',par,d,(0,45),b+.07,end,43,mint,match)
  text_at(word+' memory',word,par,zero,(0,-39),82.36+.12*i,84.81,32,pale,match)
  if word=='new':
   # The second view compares grammatical function, not a new
   # semantic descriptor. A paired example sits across the open side.
   p=anchor('Grammar | new',X*(-.569),match,runner)
   text_at('base adjective','new',p,zero,(0,-45),71.36,77.95,52,pale,match)
   text_at('adjective','adjective',p,zero,(0,-96),72.55,77.95,37,tint(sky),match)
   beam('Grammatical shift',match,p,zero,d,mint,.0054,73.93,74.87,fade(73.86,74.26,77.32,77.95))
   text_at('noun','noun',p,d,(0,94),75.13,77.95,37,tint(sky),match)
   text_at('derived noun','newness',p,d,(0,43),74.80,77.95,53,mint,match)
 # Bind a single family name to each approached hub, never a caption.
 for i,(label0,a,b) in enumerate([('invention',44.18,46.35),('idea',58.98,62.15),('noun',78.16,81.42)]):
  p=anchor('Bearing key | '+label0,zero,match,runner)
  keys(p,'location',[(a,(-.50,.02,0)),(b,(-.57,.02,0))])
  text_at(label0+' category',label0,p,zero,(0,0),a,b,56,tint(warm),match)
 # Four familiar nouns converge visually before the noun crossing.
 for i,(name,onset) in enumerate([('idea',78.4),('invention',78.96),('house',79.62),('boat',80.24)]):
  p=anchor('Name | '+name,zero,match,runner)
  keys(p,'location',[(onset-.3,(-.544,.27-.048*i,0)),(81.48,(-.544,.262-.054*i,0)),(82.04,(-.38,.109,-.35))])
  text_at('noun '+name,name,p,zero,(0,0),onset-.15,81.76,39,pale,match,.28,.61)
def center():
 hub0=anchor('Discovery | common origin',zero,match,road)
 ember('Shared center',match,hub0,warm,.008,fade(83.54,86.82,97.43,98.59))
 # The upright direction is already here. Its counterpart is placed
 # at the boat tip in the miniature head-to-tail demonstration.
 text_at('alone','ness',hub0,d,(0,53),86.87,93.04,63,mint,match,.69,.54)
 for i in range(3):
  r=.09*(i+1)
  turn=anchor('Reference | '+str(i),zero,match,hub0)
  turn.rotation_quaternion=rot('X',1.29).to_quaternion()
  orbit('Origin plane | '+str(i),turn,match,r,sky,.00093,fade(85.16+.38*i,86.82+.38*i,93.6,95.38,.34-.051*i))
 # Separate the reference from the four transparent parallel copies.
 for i,x in enumerate([-.338,-.17,.17,.338]):
  p=anchor('Echo | '+str(i),zero,match,hub0)
  keys(p,'location',[(88.36,zero),(89.93,X*x),(91.43,X*x),(92.48,zero)])
  a=arrow('Echo step | '+str(i),match,p,zero,d,mint,.0047,.03,.013)
  allparts(a,fade(88.4,89.93,91.39,92.42,.76))
  text_at('echo '+str(i),['house','new','useful','clever'][i],p,zero,(0,-41),89.2,92.07,33,pale,match)
 text_at('echo boat','boat',hub0,zero,(0,-41),89.2,92.07,33,pale,match)
 tip=X*.333
 p=anchor('Replay | boat tip',tip,match,hub0)
 # Lift a miniature step out of the common direction and place it at
 # the right endpoint. The source remains visible behind it.
 ap=anchor('Borrowed direction',zero,match,hub0)
 keys(ap,'location',[(92.34,zero),(93.98,tip)])
 env=fade(92.24,92.67,96.31,97.16)
 allparts(arrow('Borrowed step',match,ap,zero,d,mint,.0054,.032,.014),env)
 beam('The word boat',match,hub0,zero,tip,pale,.0047,92.03,93.48,fade(92.02,92.51,96.26,97.17),7.)
 beam('The word boatness',match,hub0,zero,tip+d,warm,.0043,93.9,95.19,fade(93.71,94.06,96.31,97.17),7.)
 text_at('borrowed boat','boat',p,zero,(0,-45),93.12,97,47,pale,match)
 text_at('borrowed suffix','ness',p,d*.5,(84,0),93.76,97,44,mint,match)
 text_at('borrowed boatness','boatness',p,d,(0,51),94.51,97,49,tint(warm),match)
def create():
 runner=route_line()
 for i in range(4):station(i)
 examples(runner)
 center()
