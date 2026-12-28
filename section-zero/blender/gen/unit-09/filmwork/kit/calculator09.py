"""An open speech bubble draws around the map and becomes a calculator."""
from lectern09 import *
CAL='09 • Text calculator'
DOC='10 • 2017'
def calculator():
 h=sheet('Text calculator • frame',CAL,640,360)
 env=fade(58.84,59.93,66.50,67.54)
 # One deformable stroke. Its speech tail becomes the lower edge of the
 # calculator casing. The world remains visible the entire time.
 ps=contour(0,27,899,466,75,0)
 ps=ps[:30]+[(-300,-206,0),(-338,-272,0),(-202,-206,0)]+ps[30:]
 qs=contour(0,0,964,594,43,0)
 qs=qs[:30]+[(-300,-297,0),(-253,-297,0),(-202,-297,0)]+qs[30:]
 frame0=stroke('Chat to calculator',CAL,h,ps+[ps[0]],(.25,.57,.63,1),2.5,env,(58.88,60.49))
 frame0.shape_key_add(name='Conversation')
 shape=frame0.shape_key_add(name='Calculation')
 for kp,v in zip(shape.data,qs+[qs[0]]):kp.co=v
 keys(shape,'value',[(61.32,0),(62.98,1)])
 gain(frame0,[(58.3,.47),(60.93,.77),(63.27,1.31),(66.31,.96)])
 for j in range(3):
  a=59.25+j*.17
  q=mark('Conversation dots %d'%j,CAL,h,(-382+j*24,186,8),5.9,teal,fade(a,a+.24,61.08+j*.08,61.84))
  size(q,[(a,2),(a+.26,9),(a+.59,5),(61.95,4)])
 # The sentence remains in the same place as its display forms.
 for j,s in enumerate(B.spec(str(S),'examples')['pairs'][0][-2:]):
  textenv=fade(59.59,60.44,65.15,65.52) if j==0 else fade(65.44,65.91,66.87,67.55)
  text=caption('Display '+str(j),CAL,h,s,(0,185,10),65,[tint(gold,.65),tint(tones['Spanish'],.60)][j],textenv)
  keys(text,'location',[(59.98,V((0,179,10))),(61.36,V((0,179,10))),(62.98,V((0,218,10)))])
 e=fade(61.72,62.97,66.49,67.51)
 plate('Calculator • display',CAL,h,(0,215,2),835,100,17,(.007,.065,.088,1),e)
 plate('Display lip',CAL,h,(0,215,4),835,100,17,(.14,.42,.46,1),e,1.67,(61.76,62.89))
 for row in range(2):
  for j in range(7):
   x=-354+118*j;y=-196-54*row
   act=j==6 and row==1
   a=61.95+row*.19+j*.056
   base=anchor('Key %s%s'%(row,j),V((x,y,0)),CAL,h)
   e=fade(a,a+.42,66.49,67.45)
   plate('Key • rim',CAL,base,(0,-3,0),98,38,10,(.051,.154,.188,1),e)
   q=plate('Key • cap',CAL,base,(0,0,2),98,38,10,(.105,.417,.404,1) if act else (.017,.085,.104,1),e)
   keys(base,'location',[(a,V((x,y+21,0))),(a+.55,V((x,y,0)))])
   if act:
    for l in [-1,1]:stroke('Calculate',CAL,base,[(-13,5*l,3),(13,5*l,3)],pale,1.95,e)
    keys(base,'location',[(65.07,V((x,y,0))),(65.35,V((x,y-3,-3))),(65.7,V((x,y,0)))])
    gain(q,[(65.01,1),(65.37,2.36),(65.9,1.2)])
   else:
    plate('Recess',CAL,base,(0,1,3),19,3,1,(.063,.209,.231,1),e)
 for j,k in enumerate(('English','Spanish')):
  p=bpy.data.objects['Mean | '+k]
  a=58.98 if j==0 else 60.18
  label('Display | '+k,k,p,(0,-48),46,fade(a,a+.78,66.58,67.39),tint(tones[k]))
  beam('Calculator | '+k,CAL,p,zero,offset,pale,.091,a,a+.82,fade(a,a+.41,74.1,75.1),4.25)
 # One travelling vessel on the previously taught correspondence.
 root=anchor('Read • output',en+offset,CAL)
 vessel('Calculation',root,113,46,fade(59.57,60.71,66.75,67.38),CAL)
 from passage09 import tie_points
 for f in range(frame(64.59),frame(65.84)+1):
  t=(f-1)/30;u=ramp(t,64.6,65.8)
  # Offset the boat gently toward the chord so the reading never covers
  # the display. Its arriving position is still the actual Spanish tip.
  kf(root,'location',f,tie_points(u,.126))
  if not f%2:
   i=int(round(u*42))
   star=bpy.data.objects['Equivalence • %02d'%i]
   if not star.get('lit'):
    size(star,[(t-.12,.089),(t+.06,.169),(t+.38,.089)]);star['lit']=True
def citation():
 g=DOC
 h=sheet('2017 • evidence',g,964,340,7)
 keys(h,'location',[(67.38,V((635,-42,0))),(68.60,V((332,27,0))),(70.29,V((326,22,0))),(72.99,V((325,19,0))),(74.34,V((649,33,0)))])
 orient(h,[(67.4,-.83,-.15,-.11),(68.66,.034,.045,.026),(71,.063,.005,.004),(72.94,.085,.009,-.015),(74.4,.86,-.11,.08)])
 env=fade(67.51,68.31,73.12,74.27)
 # Coherent sheet and rolled edges, with real thickness.
 pts=[];faces=[];N=42
 for j in range(N+1):
  u=(2.*j/N-1.);x=232*u
  for y in (-202,202):
   pts.append((x,y,14*u**4+y*.012*u**3))
  if j:faces.append((j*2-2,j*2,j*2+1,j*2-1))
 mesh=bpy.data.meshes.new('Paper • curved leaf');mesh.from_pydata(pts,[],faces);mesh.update();mesh.materials.append(ink)
 for i in [2,1,0]:
  leaf=obj('Paper • folio '+str(i),mesh,g,h,(6*i,-6*i,-6*i))
  leaf.color=[paper,(.60,.45,.29,1),(.28,.26,.18,1)][i]
  m=leaf.modifiers.new('Deckle','SOLIDIFY');m.thickness=2.4
  exposed(leaf,env)
 plate('Paper • imprint',g,h,(0,143,11),87,5,1.5,(.51,.31,.089,1),env)
 for l,txt in enumerate(['Attention Is','All You Need']):
  caption('Title '+str(l),g,h,txt,(0,72-64*l,14),63,navy,env)
 plate('Paper • rule',g,h,(0,-56,11),304,1.6,.6,(.48,.39,.23,1),env)
 caption('Source',g,h,'Google · 2017',(0,-103,13),45,(.037,.138,.14,1),env)
def create():calculator();citation()
