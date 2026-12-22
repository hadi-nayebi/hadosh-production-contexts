"""Unit 2, fourth cut. All events use local frames from the existing narration."""
from motifs import *
import stage
X={2:-1.10,4:-.30,8:1.30}
POSITION=(-1.3,0,1.3)
NAMES=('canoe','yacht','galleon')
CREAM='#FFF0CD'; IVORY='#FFF8DA'; GOLD='#E5AB54'; BRONZE='#96622E'; FIR='#104F45'
def numeral_line(p):
 a=empty('B009 | Number row',(0,0,0),p)
 off(a,1536,1)
 nums={}
 for n,x in X.items():
  b=empty('Printed number | '+str(n),(x,-.269,.006),a)
  typ(b,str(n),(0,0,.009),.164,INK,'label',name='Numeral | '+str(n))
  nums[n]=b
 return a,nums
def coordinate(p):
 b=pill(p,'[8]',(1.30,-.668,.012),.56,.244,PALETTE['galleon'],IVORY,'mono','B021 | first coordinate',sz=.14)
 on(b,2743,17)
 return b

def baseline(a):
 b=empty('B009 | Traced baseline',(-1.90,-.080,.009),a)
 box('Line | Inlaid ink',(1.90,0,0),(3.8,.018,.011),m(INK),parent=b)
 sweep(b,39,23)
 for x,f in [(-1.9,40),(1.9,61)]:
  c=box('Line | Datum',(x,-.08,.014),(.019,.094,.016),m(INK),parent=a)
  on(c,f,6)
 for n,x in X.items():
  o=empty('Registration | '+str(n),(x,-.080,.017),a)
  pin(o,(0,0,0),.041,INK,.014)
  pin(o,(0,0,.01),.026,GOLD,.012)
  on(o,{2:47,4:51,8:58}[n],7)

WIDTH={'canoe':.655,'yacht':.675,'galleon':.812,'anything':.98}
def tile(p,name,x,y=.153,prefix=''):
 a=empty(prefix+' | '+name+' plaque',(x,y,.005),p)
 w=WIDTH[name]
 plate(a,'Clay | '+name,(0,0,.013),w,.238,'#B78A56',.046,.022)
 plate(a,'Ivory glaze | '+name,(0,0,.028),w-.014,.222,IVORY,.044,.012)
 face=h.mat(prefix+' | '+name+' glaze','#F8E8C6')
 ink=h.mat(prefix+' | '+name+' lettering',INK)
 plate(a,'Face | '+name,(0,0,.036),w-.038,.198,face,.034,.008)
 txt=typ(a,name,(0,.004,.043),.119,ink,'book',w-.094,depth=.002)
 return a,face,ink

def print_boat(p,kind,x,width,name):
 import stickers
 root=empty(name+' | print '+kind,(x,.334,.006),p)
 art=stickers.sticker(root,kind,width)
 return root,art

def float_in(o,f,d,dist=.14):
 x,y,z=o.location
 loc(o,(f,(x,y+dist*.47,z)),(f+d,(x,y,z)))
 scl(o,(f,.93),(f+d,1))
 if bpy.context.scene.get('unit')==2:
  fade(o,f,f+11,enter=True)
def examples(p,nums):
 slip=empty('B009 | Transparent carrier',(0,0,0),p)
 cards=[]
 for k,n,w,t,u in zip(NAMES,(2,4,8),(.607,.65,.757),(50,84,117),(70,102,141)):
  a=empty('Assignment | '+k,(X[n],0,0),slip)
  pl,face,ink=tile(a,k,0,prefix='ID')
  art,_=print_boat(a,k,0,w,'ID')
  for obj,start,dy in [(art,t,.055),(pl,t+4,.032)]:
   xx,yy,zz=obj.location
   loc(obj,(start,(xx,yy+dy,zz)),(start+14,(xx,yy,zz)))
   scl(obj,(start,.93),(start+14,1))
   fade(obj,t,t+9,enter=True)
  on(nums[n],u-6,10)
  cards.append((a,pl,art,face,ink))
 return slip,cards

def counter(p,title):
 o=empty(title,(0,0,0),p)
 for z,r,c in [(.012,.155,BRONZE),(.023,.149,'#EDC47F'),(.031,.134,FIR),(.037,.117,'#15594E')]:
  pin(o,(0,0,z),r,c,.012)
 typ(o,'4',(0,.004,.048),.153,IVORY,'label',name='Tag | 4')
 return o
def trace(p):
 c=counter(p,'B010 | Carry the four')
 loc(c,(175,(-.30,-1.024,.012)),(196,(-.30,-.799,.018)))
 on(c,175,14);tap(c,196,21,1.06)
 # Pass attention to the existing 4 without drawing over the axis.
 answer=empty('B010 | Match the lookup',(-.30,-.269,.003),p)
 plate(answer,'B010 | Matched number',(0,0,.002),.224,.213,'#F6BF63',.051,.003)
 on(answer,228,11)
 off(answer,274,13)
 return c

def glaze(mat,*keys):
 for node in ('Body','Bounce'):
  color=mat.node_tree.nodes[node].inputs[0]
  for f,col in keys:
   color.default_value=h.color(col)
   color.keyframe_insert('default_value',frame=f)
def select_card(tiledata,first,last):
 pl,face,ink=tiledata
 glaze(face,(first-1,'#F8E8C6'),(first,FIR),(last,FIR),(last+1,'#F8E8C6'))
 glaze(ink,(first-1,INK),(first,IVORY),(last,IVORY),(last+1,INK))
 lip=empty('Recognition | glint',(0,.096,.049),pl)
 rod(lip,'Glaze | highlight',(-.24,0,0),(.24,0,0),.0056,'#FFD694')
 scl(lip,(first-1,0));sweep(lip,first,10);off(lip,first+23,9)

def tie(p,x,f):
 # Two strands share their endpoints. The stud, liner, and thread sit above the glaze.
 stud=empty('Name tag | brass eye',(x+.296,.155,.082),p)
 for z,rad,col in [(0,.034,BRONZE),(.006,.026,'#F6CB78'),(.010,.013,INK)]:
  pin(stud,(0,0,z),rad,col,.006)
 yarn=empty('Name tag | linen loop',(x+.296,.155,.091),p)
 for sign in (-1,1):
  pts=[(.274*t,sign*.046*sin(pi*t)-.018*t,.005*sin(pi*t)-.006*t) for t in [i/24 for i in range(25)]]
  stroke(yarn,'Thread | shadow',pts,.012,'#804722')
  stroke(yarn,'Thread | twist',[(a,b,c+.008) for a,b,c in pts],.007,'#F7D798')
 on(stud,f-5,8)
 scl(yarn,(f-1,0));sweep(yarn,f,11)
 return stud,yarn
def tag(c,p):
 socket=empty('B011 | Fit the eye',(-.113,0,0),c)
 for z,r,color in [(.044,.030,GOLD),(.051,.017,INK)]:
  pin(socket,(0,0,z),r,color,.008)
 on(socket,347,11)
 # A single cubic bend clears the glyph before crossing the empty interval.
 for f in range(312,358):
  u=(f-312)/45
  t=u*u*(3-2*u)
  r=1-t
  x=-.30*r**3+3*r*r*t*.165+3*r*t*t*.383+t**3*.383
  y=-.799*r**3-3*r*r*t*.799-3*r*t*t*.319+t**3*.137
  key(c,'location',f,(x,y,.018+.015*t),'LINEAR')
 tie(p,-.30,362)

def withdraw(slip):
 # The whole card layer dissolves as one exposure. Numeric engraving stays fixed.
 fade(slip,419,455)

def signal(nums):
 for n,events in [(2,[465]),(4,[482,590,656]),(8,[499,606,638])]:
  for t in events:
   g=empty('Number | warm focus '+str(n),(X[n],-.269,.003),nums[n].parent)
   plate(g,'Warm reflection',(0,0,.002),.236,.216,'#F6BF63',.066,.003)
   on(g,t,6);off(g,t+12,8)

def build(s):
 import calipers
 stage.push(s)
 p=group('02.01   /   The assignments')
 a,nums=numeral_line(p);baseline(a);signal(nums)
 slip,cards=examples(p,nums)
 c=trace(slip);tag(c,slip)
 select_card((cards[1][1],*cards[1][3:]),269,462)
 withdraw(slip)
 q=group('02.02   /   Twice belongs to the numbers')
 calipers.build(q)
 pack,assigns=compare_cards(q)
 trade(assigns)
 extra=setter(pack,assigns)
 connect(q,pack,assigns,extra)
 r=group("02.03   /   Size and era")
 row=size_scene(r)
 recall(r,row)
 question(r)
 size_scale(r)

def compare_cards(p):
 pack=empty('B013 | Interchangeable cards',(0,0,0),p)
 assigns=[]
 for k,n,t,w in zip(NAMES,(2,4,8),(788,738,703),(.607,.65,.757)):
  a=empty('B013 | Card '+k,(X[n],0,0),pack)
  pl,face,ink=tile(a,k,0,prefix='Trade')
  art,_=print_boat(a,k,0,w,'Trade')
  float_in(a,t,17,.14)
  assigns.append((a,pl,art,face,ink))
 return pack,assigns

def exchange_path(card,first,from_left,height,bias,clearance,minimum):
 # A single arch with a vertical tangent on each end. Equal increments
 # of progress cover equal distances, independent of the bend's curvature.
 from bisect import bisect_left
 samples=[]
 distance=[0.]
 for i in range(125):
  theta=i*pi/124
  co=cos(theta)
  si=sin(theta)
  x=.10-1.2*co*(1+clearance*si**2)
  y=height*si*(1+bias*co)
  scale=1-(1-minimum)*si**.82
  samples.append(Vector((x,y,scale)))
  if i:distance.append(distance[-1]+(samples[-1].xy-samples[-2].xy).length)
 for i in range(60):
  t=(i if from_left else 59-i)/59
  u=distance[-1]*t*t*(3-2*t)
  j=min(124,max(1,bisect_left(distance,u)))
  v=(u-distance[j-1])/(distance[j]-distance[j-1])
  x,y,scale=samples[j-1].lerp(samples[j],v)
  key(card,'location',first+i,(x,y,0),'LINEAR')
  key(card,'scale',first+i,(scale,)*3,'LINEAR')

def trade(sets):
 canoe,yacht,gal=[d[0] for d in sets]
 # The canoe clears the taller ship. Neither pair leaves the plane.
 exchange_path(canoe,812,True,1.0034,-.2463,.4948,.55)
 exchange_path(gal,820,False,.6979,.55,.4066,.418)
 # Compensate the name as the taller print passes under the canoe.
 name=sets[2][1]
 for f in range(820,880):
  t=(f-820)/59
  zoom=sin(pi*t)**2
  key(name,'scale',f,(1+.164*zoom,1+.145*zoom,1.),'LINEAR')
  key(name,'location',f,(0,.153-.0173*zoom,.005),'LINEAR')
 select_card((sets[0][1],*sets[0][3:]),884,1008)

def setter(parent,assigns):
 a=assigns[0][0]
 fade(a,1037,1063)
 scl(a,(1063,1),(1064,0))
 tileobj,face,ink=tile(parent,'anything',1.3,prefix='B015')
 loc(tileobj,(1064,(1.30,.737,.040)),(1082,(1.30,.663,.038)),(1111,(1.30,.153,.005)))
 on(tileobj,1064,13)
 setter=empty('B015 | Composing tip',(1.30,0,.017),parent)
 plate(setter,'Setting tool | rim',(0,0,.028),.895,.067,BRONZE,.023,.018)
 plate(setter,'Setting tool | brass',(0,.01,.041),.883,.038,GOLD,.015,.012)
 for x in [-.407,.407]:
  box('Claw',(x,-.031,.027),(.053,.094,.022),m(BRONZE),.01,parent=setter)
 plate(setter,'Iron shaft',(0,.145,.024),.055,.309,INK,.022,.019)
 plate(setter,'Fluted grip',(0,.29,.035),.164,.185,BRONZE,.044,.02)
 plate(setter,'Grip | face',(0,.296,.048),.145,.162,GOLD,.03,.013)
 for y in [.267,.296,.325]:
  rod(setter,'Grip | reeding',(-.042,y,.061),(.042,y,.061),.005,'#FFF0AC')
 for r,z,c in [(.077,.043,INK),(.06,.059,GOLD),(.03,.069,BRONZE)]:
  pin(setter,(0,0,z),r,c)
 loc(setter,(1064,(1.30,.900,.040)),(1082,(1.30,.826,.038)),(1111,(1.30,.316,.005)),(1127,(1.3,.316,.005)),(1150,(1.30,.807,.056)))
 on(setter,1064,13);off(setter,1136,15)
 return face,ink

def connect(p,pack,tiles,extra):
 link=empty('B015 | 4 to 8',(-.3,-.429,.014),p)
 rod(link,'Ink | connection',(0,0,0),(1.6,0,0),.009,TEAL)
 for x in [0,1.6]:
  pin(link,(x,0,0),.024,TEAL,.013)
  pin(link,(x,0,.008),.012,GOLD,.005)
 scl(link,(1165,0));sweep(link,1166,26);fade(link,1434,1469)
 # Hold full ink through the last noun and leave only the comparison.
 fade(pack,1228,1260)

def date_ticket(p):
 ticket=empty('B017 | Era ticket',(1.336,.935,.021),p)
 clip=empty('Compass | rolled pin',(0,0,0),ticket)
 for w,h,z,c in [(.093,.286,.009,BRONZE),(.063,.252,.018,GOLD)]:
  plate(clip,'Clip | brass',(0,0,z),w,h,c,.035,.009)
 pin(clip,(0,.09,.028),.024,INK)
 pin(clip,(0,.09,.039),.014,HONEY)
 paper=empty('Era | concertina',(-.023,0,0),ticket)
 for w,h,z,c in [(.964,.25,.015,'#A06A34'),(.954,.24,.02,IVORY),(.914,.206,.025,'#B18D53'),(.899,.192,.03,CREAM)]:
  plate(paper,'Era | deckled edge',(-.478,0,z),w,h,c,.021,.005)
 rose=empty('Era | compass',(-.818,0,.036),paper)
 rim(rose,.079,BRONZE,z=.001,weight=.003)
 for i in range(8):
  theta=i*pi/4
  tip=.093 if i%2==0 else .066
  shape=mesh('Rose | point',[(-.017,.006,0),(0,tip,0),(.017,.006,0)],[(2,1,0)],(0,0,.003),m(FIR if i%2==0 else BRONZE),rose)
  shape.rotation_euler.z=theta+.29
 pin(rose,(0,0,.007),.018,GOLD,.004)
 typ(paper,'c. 1600',(-.401,.003,.041),.128,INK,'book',.608)
 loc(ticket,(1752,(1.336,1.093,.048)),(1769,(1.336,1.04,.021)))
 if bpy.context.scene.get('unit')==2:
  fade(ticket,1752,1777,enter=True)
 else:
  # Preserve the independent plane scene's editable paper scale channel.
  on(ticket,1752,10)
  scl(paper,(1762,0),(1763,(.005,1,1)),(1789,1))
 return ticket

def size_scene(p):
 import sizeguide
 sizeguide.build(p)
 row=[]
 for k,x,t,w in zip(NAMES,POSITION,(1541,1563,1585),(.492,.664,.786)):
  base=empty('Rank | '+k,(x,0,0),p)
  a,face,ink=tile(base,k,0,prefix='Ordinal')
  sticker,_=print_boat(base,k,0,w,'Rank')
  float_in(base,t,17,.098)
  row.append((a,face,ink))
 # The ship, label and clipped ticket all travel with the carriage.
 ticket=date_ticket(p)
 # Use the existing base for the print and its title to preserve their spacing.
 for frame,x in sizeguide.TRAVEL:
  key(base,'location',frame,(x,0,0))
  key(ticket,'location',frame,(x+.036,1.04,.021))
 coordinate(p)
 return row

def recall(p,row):
 select_card(row[1],2204,2280)
 hook=empty('B019 | Recall the tag',(0,0,0),p)
 c=counter(hook,'B019 | Four')
 for z,r,col in [(.044,.03,GOLD),(.051,.017,INK)]:
  pin(c,(-.113,0,z),r,col,.008)
 on(c,2187,13)
 loc(c,(2187,(.709,.137,.033)),(2212,(.683,.137,.033)))
 tie(hook,0,2213)
 fade(hook,2269,2281)

def question(p):
 book=empty('B020 | Other words',(-1.282,-.803,.018),p)
 for sign in [-1,1]:
  leaf=empty('Folio | oak' if sign<0 else 'Folio | key',(0,0,0),book)
  x=sign*.213
  for z,w,height,col in [(0,.431,.646,BRONZE),(.008,.411,.624,'#FFEFCA'),(.012,.379,.589,'#CFA360'),(.016,.365,.575,'#FFF1D5')]:
   plate(leaf,'Letterpress | paper',(x,0,z),w,height,col,.018,.007)
  stamp=empty('Letterpress | die',(x,0,.022),leaf)
  stamp.rotation_euler.z=-.308
  if sign==-1:
   rod(stamp,'Leaf | central vein',(0,-.218,0),(0,.186,0),.009,FIR)
   for j in range(5):
    y=-.15+j*.064
    for side in [-1,1]:
     width=side*(.085+.033*sin(j*.94))
     pts=[(0,y,0),(.74*width,y+.064,0),(width,y+.119,0),(.71*width,y+.121,0),(.20*width,y+.079,0)]
     mesh('Oak | lobe',pts,[tuple(range(5))],(0,0,.007),m('#2C6951' if side==1 else '#497E56'),stamp)
   plate(stamp,'Leaf | tip',(0,.176,.001),.048,.094,FIR,.024,.007)
  else:
   for z,r,t,col in [(0,.078,.026,INK),(.013,.078,.018,GOLD)]:
    rim(stamp,r,col,y=.127,z=z,weight=t)
    rod(stamp,'Key | stem',(0,.064,z),(0,-.214,z),t,col)
    for y,w in [(-.078,.085),(-.148,.055),(-.199,.087)]:rod(stamp,'Key | tooth',(0,y,z),(w,y,z),t,col)
  key(leaf,'rotation_euler',2499,(0,-sign*1.53,0))
  key(leaf,'rotation_euler',2536,(0,0,0))
 on(book,2498,11)
 # The keeper hugs the chosen size stop. A ribbon drops from the date independently.
 holder=empty('B020 | Keep size',(1.30,-.22,.136),p)
 for z,w,col in [(0,.021,'#804A20'),(.014,.013,'#FFE195')]:
  stroke(holder,'Keeper | yoke',[(-.18,.123,z),(-.18,-.111,z),(-.158,-.132,z),(.158,-.132,z),(.18,-.111,z),(.18,.123,z)],w,col)
  plate(holder,'Keeper | hasp',(0,.119,z),.39,.043,col,.021,.016)
 pin(holder,(0,.124,.03),.047,BRONZE)
 pin(holder,(0,.124,.043),.031,IVORY)
 loc(holder,(2608,(1.30,-.198,.205)),(2630,(1.30,-.22,.136)))
 on(holder,2608,17)
 silk=empty('B020 | Era bookmark',(.482,.924,.032),p)
 mesh('Bookmark | tail',[(-.054,0,0),(.054,0,0),(.054,-.277,0),(0,-.233,0),(-.054,-.277,0)],[(0,1,2,3,4)],(0,0,0),m(COPPER),silk)
 for x in [-.04,.04]:rod(silk,'Bookmark | stitch',(x,0,.003),(x,-.222,.003),.004,GOLD)
 scl(silk,(2634,0),(2635,(1,.001,1)),(2658,1))

def size_scale(p):
 scale=empty('B016 | Qualitative size',(0,-.921,.005),p)
 typ(scale,'SIZE',(0,0,.012),.134,TEAL,'label')
 for side,word in [(-1,'smaller'),(1,'larger')]:
  mat=h.mat('Size | '+word,TEAL)
  typ(scale,word,(side*1.30,0,.012),.121,mat,'book')
  a,b=(1957,2023) if side<0 else (2040,2090)
  glaze(mat,(a,TEAL),(a+10,'#A33513'),(b,'#A33513'),(b+11,TEAL))
  rod(scale,'Order | leader',(.229*side,0,.012),(.916*side,0,.012),.005,'#9F784B')
  pin(scale,(.916*side,0,.012),.016,BRONZE)
 on(scale,1600,19)
 fade(scale,2464,2481)
