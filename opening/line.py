"""One-dimensional ruler. Every number, tag and piece is a separate Blender object."""
from motifs import *
import stage
def X(n):return (n-5)*.372
Y=-.126
def ruler(p,animated):
 a=empty('Scale | zero to ten',(0,Y,0),p)
 box('Rule | ebony',(0,0,.010),(3.73,.017,.012),m(INK),parent=a)
 for i in range(11):
  x=X(i)
  box('Scale | notch %d'%i,(x,0,.015),(.015,.095 if i%2==0 else .059,.013),m(INK),parent=a)
  if i not in (2,4,8):
   typ(a,str(i),(x,-.148,.012),.094,GRAY,'mono')
 if animated:sweep(a,58,11)
 nums={}
 for i in (2,4,8):
  x=X(i);n=empty('Number | '+str(i),(x,Y-.152,0),p);nums[i]=n
  pin(n,(0,0,.014),.117,INK,.02)
  typ(n,str(i),(0,0,.028),.137,PAPER,'label')
  pin(n,(0,.152,.021),.036,HONEY)
  if animated:on(n,{2:69,4:94,8:134}[i],11)
 return nums
def final_set(p,animated):
 a=empty('Size ordering',(0,0,0),p)
 pieces=[];nums={}
 for i,k,w,l in [(2,'canoe',.60,.455),(4,'yacht',.63,.57),(8,'galleon',.83,.76)]:
  q=labelboat(a,k,X(i),.118,l,w,0)
  pieces.append(q)
  if animated:
   t=1555+((2,4,8).index(i))*16
   on(q,t,16)
 g=pieces[-1]
 tag=pill(g,'c. 1600',(0,.905,.025),.706,.215,INK,PAPER,'book',sz=.115)
 for x in [-.306,.306]:pin(tag,(x,0,.030),.012,HONEY)
 badge=pill(g,'[8]',(0,-.714,.021),.488,.237,PALETTE['galleon'],PAPER,'mono',sz=.126)
 sz=empty('Property | size',(0,-.929,.004),a)
 typ(sz,'SIZE',(0,0,.02),.129,TEAL,'label')
 for sg in (-1,1):
  stroke(sz,'Scale leaders',[(.24*sg,0,.01),(1.65*sg,0,.01)],.006,TEAL)
  typ(sz,'smaller' if sg<0 else 'larger',(1.405*sg,-.119,.012),.089,TEAL,'book')
 if animated:
  sweep(sz,1610,32)
  tap(pieces[0],1635,15);tap(pieces[1],1651,15);tap(g,1668,18,1.065)
  on(tag,1770,19);tap(tag,1865,22)
  on(badge,1908,15)
  # The gondola stays above the rule. The two smaller examples clear its path.
  for i,q in enumerate(pieces[:2]):
   scl(q,(1930,1),(1950,.77),(2150,.77),(2173,1))
  loc(g,*[(f,(X(n),.118,0)) for f,n in [(1947,8),(1996,6),(2036,6),(2079,9),(2114,9),(2153,8)]])
  for f,b,num in [(1973,2049,6),(2049,2139,9)]:
   o=pill(g,'['+str(num)+']',(0,-.714,.021),.488,.237,PALETTE['galleon'],PAPER,'mono',sz=.126)
   on(o,f,5);off(o,b-5,5)
  scl(badge,(1968,1),(1973,0),(2139,0),(2144,1))
  tap(badge,2202,23);tap(g,2236,20,1.05);tap(sz,2318,28,1.08)
  for i,q in enumerate(pieces):tap(q,2356+16*i,18,1.06)
  tap(badge,2615,24);tap(tag,2643,24)
 return a,pieces,badge,tag,sz
def build(s):
 stage.push(s)
 p=group('02   /   The number line')
 nums=ruler(p,True)
 q=empty('B009 • labels',(0,0,0),p)
 objects=[]
 for n,k,l,w,f in [(2,'canoe',.54,.625,59),(4,'yacht',.53,.622,88),(8,'galleon',.696,.86,121)]:
  o=labelboat(q,k,X(n),.134,l,w,f)
  objects.append(o)
  scl(o,(429,1),(456,0),(539,0),(568,1))
 canoe,yacht,gal=objects
 # Follow the pinned four through the lookup to the matching entry.
 look=empty('B010 | lookup',(X(4),Y-.152,.013),p)
 rim(look,.146,COPPER)
 on(look,185,14);off(look,388)
 tap(nums[4],192,18)
 stem=empty('B010 | lookup link',(X(4),Y,.027),p)
 rod(stem,'Brass join',(0,0,0),(0,.172,0),.016,HONEY)
 on(stem,243,12);off(stem,388)
 tap(yacht,271,30,1.12)
 lookup=pill(p,'4   =   YACHT',(0,-.85,0),1.44,.284,PALETTE['yacht'],PAPER,sz=.151)
 on(lookup,254,20);tap(lookup,346,29,1.08);off(lookup,406,14)
 for n in [2,4,8]:tap(nums[n],455+[2,4,8].index(n)*16,18,1.15)
 for n,f in [(4,588),(8,607)]:
  t=empty('B013 | compare '+str(n),(X(n),Y-.152,.013),p);rim(t,.144,COPPER)
  on(t,f,13);off(t,1442,13);tap(nums[n],f,19)
 # The bracket is attached to the scale through the swap, never to a boat.
 br=empty('B013 | fixed interval',((X(4)+X(8))/2,-.504,0),p)
 for side in [-1,1]:
  stroke(br,'Brass bracket',[(side*.744,.064,.016),(side*.744,-.033,.016),(side*.68,-.065,.016),(.053*side,-.065,.016)],.009,COPPER)
 pin(br,(0,-.065,.015),.028,COPPER)
 label=pill(br,'4   ×   2   =   8',(0,-.381,0),1.49,.304,INK,PAPER,'label',sz=.17)
 on(br,621,24);off(br,1432,20)
 for ob,t in [(gal,689),(yacht,736),(canoe,879),(yacht,912),(canoe,972)]:tap(ob,t,24,1.065)
 tap(label,891,23)
 for o,i,j,y in [(canoe,2,8,.928),(gal,8,2,.043)]:
  # Two separate tracks, one tile crossing above the other.
  loc(o,(818,(X(i),.134,0)),(838,(X(i),y,.03)),(875,(X(j),y,.03)),(895,(X(j),.134,0)))
 for o in objects:
  # Footprint shrink clears the middle tile during the trade.
  if o==yacht:scl(o,(810,1),(835,.565),(879,.565),(898,1))
 scl(gal,(811,1),(840,.515),(875,.515),(893,.79))
 loc(yacht,(813,(X(4),.134,0)),(834,(X(4),.536,.025)),(877,(X(4),.536,.025)),(899,(X(4),.134,0)))
 scl(canoe,(821,1),(837,.70),(878,.70),(896,1))
 off(canoe,1043,13)
 other=pill(q,'?',(X(8),.207,.01),.415,.346,TEAL,PAPER,'label',sz=.197)
 on(other,1056,16);tap(other,1127,19)
 tap(label,1162,25,1.11);tap(nums[4],1195);tap(nums[8],1213)
 off(q,1235,26)
 tap(label,1329,30,1.09)
 final_set(p,True)
