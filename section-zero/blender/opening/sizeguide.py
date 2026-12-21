"""The physical size guide replaces arbitrary numeric labels with a single path."""
from motifs import *

STOPS=(-1.30,0.,1.30)
Y=-.220
BRASS='#EAA749'
HILITE='#FFE497'
RUSSET='#7F381C'
GREEN='#00585A'

def _grain(parent):
 # Tangential ribbons, cut from a single continuous grain field across the stock.
 for side in (-1,1):
  for j in range(6):
   a=side*(.058+.017*j)
   pts=[]
   for i in range(69):
    x=-1.72+3.44*i/68
    k=sin(x*3.8+side*.74)*.0042+cos(6.5*x+j*.42)*.0021
    knot=.0048*side*sin(3*j+.5)/(1+((x-.76*side)*7)**2)
    pts.append((x,a+k+knot,.0752))
   t=.0018+.0033*(1+.55*cos(2*j))
   ribbon=[(x,y+t*sin(i*pi/68),z) for i,(x,y,z) in enumerate(pts)]
   faces=[(i,i+1,i+70,i+69) for i in range(68)]
   mesh('Veneer | flame',pts+ribbon,faces,(0,0,0),m(['#BC712F','#EBA95C','#C67D39'][j%3]),parent)
 
def _stock(p):
 a=empty('B016 | Walnut cover',(0,Y,0),p)
 plate(a,'Walnut | return',(0,0,.054),3.856,.406,'#753D26',.053,.024)
 plate(a,'Walnut | roll',(0,0,.065),3.842,.394,'#B96D38',.047,.010)
 plate(a,'Walnut | honey face',(0,0,.072),3.814,.368,'#D9934F',.041,.006)
 _grain(a)
 for s in (-1,1):
  plate(a,'Walnut | stringing',(0,s*.16,.076),3.66,.009,'#F8CB77' if s==1 else '#924A21',.004,.002)
  x=s*1.821
  pin(a,(x,0,.077),.045,RUSSET,.006)
  pin(a,(x,0,.082),.036,BRASS,.006)
  pin(a,(x,.003,.086),.026,HILITE,.003)
  box('Screw | slot',(x,.003,.089),(.043,.008,.003),m('#965223'),parent=a,rot=(0,0,.59))
 for w,h,z,t in [(3.485,.104,.077,RUSSET),(3.466,.091,.080,HILITE),(3.455,.075,.083,'#0D3133'),(3.421,.038,.086,GREEN)]:
  plate(a,'Walnut | inset rail',(0,0,z),w,h,t,.051,.003)
 # A narrow brass lip appears first, then the cover rolls flat and slides home.
 loc(a,(1478,(0,-1.026,.053)),(1494,(0,-.874,.125)),(1503,(0,-.715,.128)),(1529,(0,Y,.008)),(1535,(0,Y,0)))
 for f,angle in ((1478,1.51),(1494,.99),(1513,.18),(1529,0)):
  key(a,'rotation_euler',f,(angle,0,0))
 scl(a,(1477,0),(1478,(1,.00001,.00001)),(1494,(1,.50,.50)),(1513,1))
 return a

def build(parent):
 _stock(parent)
 stops=_index(parent)
 wings=_wings(parent,stops[-1])
 _carriage(parent,stops[-1],wings)
 _register(parent)

def _index(parent):
 # Blackened brass pins register each vessel. The third pin rides the carriage.
 stops=[]
 for i,(x,frame) in enumerate(zip(STOPS,(1554,1574,1593))):
  a=empty('B016 | Stop '+str(i+1),(x,Y,0),parent)
  plate(a,'Index | rim',(0,0,.092),.094,.196,RUSSET,.022,.008)
  plate(a,'Index | lap',(0,0,.099),.080,.182,BRASS,.016,.007)
  plate(a,'Index | sheen',(0,.075,.104),.070,.011,HILITE,.006,.003)
  pin(a,(0,0,.106),.028,INK,.005)
  pin(a,(0,0,.111),.015,HILITE,.004)
  on(a,frame,13)
  off(a,2277,13)
  stops.append(a)
 # One long directional gesture, with a shaft drawn from a fixed starting point.
 a=empty('B016 | Right means larger',(-1.30,-.628,.016),parent)
 pin(a,(0,0,0),.042,RUSSET,.010)
 pin(a,(0,0,.008),.026,HILITE,.009)
 shaft=empty('B016 | Rising length',(0,0,0),a)
 for col,w,hgt in [(RUSSET,.031,.004),(BRASS,.017,.009)]:
  box('B016 | shaft',(1.23,0,hgt),(2.46,w,.005),m(col),parent=shaft)
 head=empty('B016 | Growing head',(2.46,0,.008),a)
 for col,scale,z in [(RUSSET,1,.009),(BRASS,.80,.012),(HILITE,.53,.015)]:
  mesh('B016 | arrowhead',[(x*scale,y*scale,z) for x,y in ((.152,0),(-.110,.108),(-.068,0),(-.110,-.108))],[(0,1,2,3)],(0,0,0),m(col),head)
 on(a,1638,8)
 scl(shaft,(1646,(.03,.40,1)),(1686,1))
 loc(head,(1646,(.0738,0,.008)),(1686,(2.46,0,.008)))
 scl(head,(1646,.42),(1686,1.12))
 scl(a,(1707,1),(1720,(1,.00001,.00001)),(1721,0))
 return stops

def _wings(parent,slider):
 sheen=empty('B017 | Follow the groove',(-1.54,Y,.089),parent)
 for length,w,z,col in [(.34,.020,0,'#59A886'),(.23,.026,.003,'#8FDFBB'),(.115,.031,.006,'#FFF4AE')]:
  plate(sheen,'B017 | Glint',(.040-length*.27,0,z),length,w,col,.012,.002)
 loc(sheen,(1822,(-1.59,Y,.089)),(1853,(1.56,Y,.089)))
 on(sheen,1822,6)
 off(sheen,1846,7)
 wings=[]
 for sg in (-1,1):
  wing=empty('B017 | Direction '+('left' if sg<0 else 'right'),(.100*sg,0,.109),slider)
  if sg<0:wing.rotation_euler.z=pi
  for shade,w,z in [(RUSSET,1,0),(HILITE,.78,.004),(GREEN,.55,.008)]:
   mesh('Carriage | wing',[(x*w,y*w,z) for x,y in ((.079,0),(-.04,.065),(-.04,-.065))],[(0,1,2)],(0,0,0),m(shade),wing)
  on(wing,1851,15)
  off(wing,2165,14)
  wings.append(wing)
 return wings

def _carriage(parent,slider,wings):
 # The paired plaque has these same keys in tray coordinates.
 poses=[(1951,1.30),(1998,.85),(2036,.85),(2078,1.49),(2110,1.49),(2152,1.30)]
 loc(slider,*[(f,(x,Y,0)) for f,x in poses])
 spring=empty('B018 | Carriage jaw',(0,.072,.102),slider)
 plate(spring,'Carriage | stem',(0,.071,.003),.046,.136,RUSSET,.015,.005)
 plate(spring,'Carriage | stem inset',(0,.065,.007),.025,.115,BRASS,.009,.003)
 plate(spring,'Carriage | shoulder',(0,.131,.008),.17,.030,RUSSET,.013,.008)
 plate(spring,'Carriage | jaw',(0,.135,.013),.157,.021,BRASS,.010,.003)
 plate(spring,'Carriage | light',(0,.140,.016),.126,.006,HILITE,.003,.002)
 on(spring,1936,13)
 off(spring,2154,13)
 for n,(x,fr) in enumerate(((.85,1997),(1.49,2078))):
  wing=wings[n]
  # Open only the leading wing on each pass, then close it at the stop.
  a,b=[(1949,1999),(2034,2079)][n]
  scl(wing,(a,1),(a+15,1.44),(b-14,1.44),(b,1))
  stamp=empty('B018 | Witness '+str(n+1),(x,Y-.133,.080),parent)
  # Inset witness marks retain the endpoints until the size comparison ends.
  for z,w,tint in [(0,1,HILITE),(.002,.88,RUSSET),(.004,.56,GREEN)]:
   mesh('Witness | impression',[(u*w,v*w,z) for u,v in ((0,.038),(-.055,-.035),(.055,-.035))],[(0,1,2)],(0,0,0),m(tint),stamp)
  scl(stamp,(fr-2,0),(fr+5,1.33),(fr+9,1),(2157+3*n,1),(2171+3*n,0))

def _register(parent):
 register=empty('B019 | Order register',(0,Y,0),parent)
 for i,(x,click) in enumerate(zip(STOPS,(2360,2385,2410))):
  a=empty('B019 | Order key '+str(i+1),(x,0,.089),register)
  plate(a,'Register | bronze bed',(0,0,.003),.290,.176,RUSSET,.027,.008)
  plate(a,'Register | brass rim',(0,0,.009),.276,.163,BRASS,.023,.005)
  plate(a,'Register | ivory stop',(0,0,.014),.251,.139,PAPER,.017,.003)
  jade=empty('B019 | Read '+str(i+1),(0,0,.017),a)
  plate(jade,'Register | active',(0,0,.001),.252,.140,'#006963',.017,.003)
  # Increasing bar height echoes the three physical sizes.
  for j in range(3):
   height=(.039,.067,.095)[j]
   plate(jade,'Register | size',(j*.061-.061,0,.005),.036,height,PAPER if j<=i else '#288479',.008,.003)
  on(a,2281+4*i,16)
  on(jade,click-4,10)
 reader=empty('B019 | Brass reader',(-1.63,0,.124),register)
 # The reader frames, but never hides, the stop it is passing over.
 for sign in (-1,1):
  x=sign*.171
  plate(reader,'Reader | side',(x,0,0),.036,.245,INK,.013,.005)
  plate(reader,'Reader | rail',(x,0,.004),.026,.238,BRASS,.011,.004)
  for y in (-.102,.102):
   pin(reader,(x,y,.009),.010,HILITE,.004)
  y=.113*sign
  plate(reader,'Reader | lip',(0,y,0),.349,.031,RUSSET,.008,.005)
  plate(reader,'Reader | lip',(0,y,.005),.344,.020,BRASS,.008,.004)
  mesh('Reader | needle',[(-.034,.120*sign,.008),(.034,.120*sign,.008),(0,.080*sign,.008)],[(0,1,2) if sign<0 else (2,1,0)],(0,0,0),m(HILITE),reader)
 on(reader,2335,12)
 loc(reader,*[(t,(x,0,.124)) for t,x in [(2347,-1.518),(2359,-1.30),(2366,-1.30),(2384,0),(2391,0),(2409,1.30),(2416,1.30),(2429,1.518)]])
 off(reader,2429,11)
