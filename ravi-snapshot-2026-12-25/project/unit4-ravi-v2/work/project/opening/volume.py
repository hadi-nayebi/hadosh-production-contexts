"""A third independent direction. Keep a single footprint while the vessel rises."""
from motifs import *
import plane,move,portal
Z=.755
H={'canoe':.329,'kayak':.511,'coracle':.243,'runabout':1.719,'speedboat':1.939,
'houseboat':.38,'cutter':.207,'galleon':.369,'hovercraft':2.010,'yacht':1.193,
'longship':.828,'carrack':.765,'trireme':.812}
ANG=1.029
def banner(p,label,pos,w,bg=INK,fg=PAPER,sz=.104,ht=.192,face='label'):
 b=pill(p,label,pos,w,ht,bg,fg,face=face,sz=sz)
 b.rotation_euler.x=ANG
 for c in b.children_recursive:c.visible_shadow=False
 return b
def focusline(p,name,a,b,col,rad=.009):
 return rod(p,name,a,b,rad,col)
def lines(p,name,point,end,col,n=10):
 x=Vector(point);d=Vector(end)-x
 a=empty(name,point,p)
 for i in range(n):rod(a,name,d*i/n,d*(i+.53)/n,.0058,col)
 return a
def vec(p,k,h=1.,rad=.016):
 x,y=plane.XY[k]
 a=plane.arrow(p,k,(x,y,h-Z),weight=rad)
 a.location.z=Z
 return a
def upright(p,k,l,h,t,ev=True):
 x,y=plane.XY[k];col=PALETTE[k]
 a=empty('Study | '+k,(x,y,h),p)
 b=fleet(a,k,(0,0,0),l,angle=0)
 pin(a,(0,0,0),.046,col,.036)
 if ev:on(a,t,19)
 return a
def matrix(p):
 g=empty('Plane | reference speed',(0,0,Z),p)
 for i in range(-4,5):rod(g,'Grid | history',(-1.56,.215*i,0),(1.56,.215*i,0),.0043 if i else .008,'#2F7972' if i else INK)
 for i in range(-6,7):rod(g,'Grid | size',(.26*i,-.86,0),(.26*i,.86,0),.0043 if i else .008,'#2F7972' if i else INK)
 stroke(g,'Plane rim',[(-1.56,-.86,0),(1.56,-.86,0),(1.56,.86,0),(-1.56,.86,0),(-1.56,-.86,0)],.008,TEAL)
 ball('Origin',(0,0,0),.058,m(INK),g)
 return g
def speed_axis(p):
 ax=empty('Reference | speed',(-1.47,-.4,.005),p)
 rod(ax,'Spindle',(0,0,0),(0,0,1.595),.013,INK)
 plane.cone(ax,(0,0,1.59),(0,0,1),.049,.139,INK)
 for i in range(1,11):
  z=i*.15
  rod(ax,'Notch',(-.025,0,z),(.025,0,z),.006,TEAL)
 ball('Reference value',(0,0,Z),.04,m(HONEY),ax)
 a=banner(ax,'SPEED',(0,0,1.865),.565,TEAL)
 b=banner(ax,'REFERENCE',(.316,-.512,1.025),.798,INK,sz=.09,ht=.168)
 return ax,b
def bend(a,k,x,y,h,frame):
 # Update tip in three dimensions. The local root does not drift.
 xx,yy=plane.XY[k]
 scl(a,(frame,(x/xx,y/yy,(h-Z)/(H[k]-Z))))
def build(s):
 move.volume(s)
 p=group('04.01   /   From two to three')
 tray=plane.grid(p)
 data,three=plane.endstate(p)
 # Lift the coordinate badge into the header as the camera drops.
 loc(three,(23,(1.021,-.965,.018)),(60,(.98,-.50,1.41)))
 key(three,'rotation_euler',23,(.457,0,0));key(three,'rotation_euler',57,(ANG,0,0))
 off(three,59,7)
 coord=banner(p,'[6, 2, 9]',(.98,-.50,1.41),.85,INK,PAPER,.123,.228,'mono')
 on(coord,66,14);tap(coord,102,18);off(coord,202,14)
 for ar,pt,token in data:
  off(token,18,19);off(ar,45,20)
 for o in list(tray.children):
  if o.name.startswith(('Size axis','History axis','Origin')):off(o,72,19)
 off(tray,131,20)
 world=group('04.02   /   Speed')
 ax,reference=speed_axis(world);on(ax,53,41);on(reference,161,20)
 grid=matrix(world)
 loc(grid,(125,(0,0,.037)),(190,(0,0,Z)))
 on(grid,126,22);off(grid,530,31)
 # Fixed point on the original tray, halo and plumbline.
 spx,spy=plane.XY['speedboat']
 hx,hy=plane.XY['houseboat']
 anchor=empty('Mark | speedboat',(spx,spy,.021),world)
 rim(anchor,.077,COPPER,weight=.010);on(anchor,88,17)
 for ob in (anchor,data[1][1]):tap(ob,376,30,1.5)
 for ob in [anchor,data[0][1],data[1][1]]:off(ob,509,19)
 # Above and below are relative to the floating grid.
 launch=empty('Speed guide',(spx,spy,.024),world)
 lines(launch,'Height',(0,0,0),(0,0,H['speedboat']-.024),COPPER,17)
 scl(launch,(136,0),(137,(1,1,.001)),(217,(1,1,.61)),(326,(1,1,.61)),(390,1));off(launch,511,22)
 speed=upright(world,'speedboat',.585,H['speedboat'],203)
 v=vec(world,'speedboat',H['speedboat'])
 scl(v,(181,0))
 for f,z in [(201,1.23),(324,1.23),(391,H['speedboat'])]:
  loc(speed,(f,(spx,spy,z)))
  bend(v,'speedboat',spx,spy,z,f)
 tag=banner(world,'SPEEDBOAT',(1.236,spy,1.325),.815,COPPER)
 on(tag,210,13);loc(tag,(324,(1.236,spy,1.325)),(391,(1.236,spy,1.995)))
 off(tag,508,17)
 hboat=upright(world,'houseboat',.52,H['houseboat'],252)
 ha=vec(world,'houseboat',H['houseboat']);on(ha,248,23)
 htag=banner(world,'HOUSEBOAT',(-.59,-.704,.48),.78,TEAL)
 on(htag,258,14);off(htag,508,17)
 # Point to the fixed footprint only while the speaker calls for it.
 marker=banner(world,'SIZE   +   HISTORY',(1.14,-.851,.265),1.03,INK,PAPER,.091,.174)
 on(marker,431,18);off(marker,503,17)
 off(ax,507,23)
 # Build all thirteen directions from one origin. Each tip carries the matching vessel.
 bloom=empty('B039 • Fleet',(0,0,0),world);on(bloom,528,12)
 origin=ball('Origin',(0,0,Z),.062,m(INK),world);on(origin,525,14);off(origin,1720,14)
 for i,k in enumerate(k for k in plane.XY if k not in ('houseboat','speedboat','cutter')):
  t=536+i*10
  a=vec(bloom,k,H[k])
  on(a,t,29)
  length={'trireme':.305,'longship':.429,'galleon':.403,'yacht':.402,'hovercraft':.394}.get(k,.361)
  ship=upright(bloom,k,length,H[k],t+18)
 cutter=upright(world,'cutter',.386,H['cutter'],662);cx,cy=plane.XY['cutter']
 ca=vec(world,'cutter',H['cutter']);on(ca,628,28)
 # Stagger the two vessels in depth so both remain present at the reveal.
 loc(cutter,(660,(cx,cy,H['cutter'])))
 
 plane.snapshot(world,704,2)
 for a in (bloom,speed,v):off(a,885,36)
 # A closer paired view for purpose. Keep the adjacent tips visible.
 axis=empty('B045 • Reference',(0,0,Z),world)
 on(axis,1310,25);off(axis,1505,21)
 for x,y,z in [(1.36,0,0),(0,1.23,0),(0,0,1.01)]:
  d=Vector((x,y,z));rod(axis,'Dimension',-d*.55,d,.007,GRAY)
  plane.cone(axis,d,d,.028,.083,GRAY)
 
 label=banner(world,'HOUSEBOAT',(-.525,-.48,.505),.8,TEAL)
 on(label,906,14)
 clabel=banner(world,'CUTTER',(1.267,-.66,.245),.577,BLUE)
 on(clabel,942,17);tap(clabel,978,18)
 tap(cutter,992,28,1.25)
 for ob in (label,clabel):tap(ob,1060,25,1.075)
 # Draw the near-aligned pair again with true-size closeups on their outer sides.
 off(clabel,1135,15);off(label,1135,15);off(ca,1135,19);off(cutter,1135,19)
 for f,vv in [(1140,1),(1198,1.685),(1304,1.685),(1334,1.08)]:scl(hboat,(f,vv))
 home=banner(world,'HOME',(-.771,-.502,.56),.597,TEAL,sz=.121)
 on(home,1183,18);off(home,1303,18)
 purpose=banner(world,'PURPOSE   ?',(1.166,-.370,1.286),1.03,INK,HONEY,sz=.122,ht=.231)
 on(purpose,1233,19);off(purpose,1305,21)
 # Separate trials along each existing axis, returning to the same point.
 trials=[(1336,1375,1399,(1.295,hy,H['houseboat']),'SIZE',TEAL),
 (1400,1427,1447,(hx,1.106,H['houseboat']),'HISTORY',BLUE),
 (1448,1486,1515,(hx,hy,1.66),'SPEED',COPPER)]
 for t,stop,b,xyz,what,col in trials:
  q=banner(world,what,(-1.03,-.53,1.438),.83,col,PAPER,.122,.239)
  on(q,t,9);off(q,b-9,9)
  line=lines(world,'Movement | '+what,(hx,hy,H['houseboat']),xyz,col,12)
  on(line,t,19);off(line,stop,10)
  # Exact rigid translation. The coordinates are independent.
  for f,vv in [(t,(hx,hy,H['houseboat'])),(stop,xyz),(b,(hx,hy,H['houseboat']))]:
   loc(hboat,(f,vv));bend(ha,'houseboat',*vv,f)
 fourth=empty('B046 • Missing dimension',(0,-.09,1.63),world)
 for i,(name,col) in enumerate([('SIZE',TEAL),('HISTORY',BLUE),('SPEED',COPPER),('?',INK)]):
  q=banner(fourth,name,((i-1.5)*.854,0,0),.766,col,HONEY if i==3 else PAPER,.132 if i==3 else .112,.251)
  on(q,1516+17*i,13)
  if i==3:tap(q,1595,28,1.25)
 note=banner(fourth,'PURPOSE',(1.281,-.08,-.275),.755,INK,PAPER,.105)
 on(note,1600,15)
 off(fourth,1705,28)
 off(world,1736,30)
 portal.build(s,1745,1908)
