"""Reapply the invariant step to real bearings inside the working map."""
from lectern09 import *
CAL='09 • Text calculator'
DOC='10 • 2017'
def calculator():
 h=sheet('Text calculator • frame',CAL,640,360)
 env=fade(58.84,59.93,67.33,68.1)
 # One deformable stroke. Its speech tail becomes the lower edge of the
 # calculator casing. The world remains visible the entire time.
 ps=contour(0,27,954,466,75,0)
 ps=ps[:30]+[(-300,-206,0),(-338,-272,0),(-202,-206,0)]+ps[30:]
 qs=contour(0,0,1064,576,43,0)
 qs=qs[:30]+[(-300,-288,0),(-253,-288,0),(-202,-288,0)]+qs[30:]
 frame0=stroke('Chat to calculator',CAL,h,ps+[ps[0]],(.25,.57,.63,1),2.5,env,(58.88,60.49))
 frame0.shape_key_add(name='Conversation')
 shape=frame0.shape_key_add(name='Calculation')
 for kp,v in zip(shape.data,qs+[qs[0]]):kp.co=v
 keys(shape,'value',[(61.12,0),(62.27,1)])
 gain(frame0,[(58.3,.47),(60.93,.77),(63.27,1.31),(66.31,.96)])
 for j in range(3):
  a=59.25+j*.17
  q=mark('Conversation dots %d'%j,CAL,h,(-382+j*24,186,8),5.9,teal,fade(a,a+.24,61.08+j*.08,61.84))
  size(q,[(a,2),(a+.26,9),(a+.59,5),(61.95,4)])
 # One leg removes English. The vector that survives is the idea.
 # The tip of that vector is the tail for adding Spanish.
 params=B.spec(str(S),'examples')
 timing=params['calculation']
 a,b,c,d,answer,hold=((frame(timing[k])-1)/30 for k in
                     ('subtract','isolate','add','resolve','sentence','hold_until'))
 e=fade(61.76,62.88,67.19,68.02)
 plate('Calculator • display',CAL,h,(0,162,2),878,98,15,(.007,.065,.088,1),e)
 plate('Display lip',CAL,h,(0,162,4),878,98,15,(.14,.42,.46,1),e,1.64,(61.76,62.84))
 caption('Calculator • identity',CAL,h,'Text calculator',(0,249,5),46,pale,fade(61.76,62.33,67.29,67.96))
 # The actual English phrase from the lectern becomes the input.
 # Resolve the word before evaluating the contextual sentence.
 caption('Display 1',CAL,h,params['pairs'][0]['lines'][1],(0,163,10),
         63,tint(tones['Spanish'],.6),fade(d+.34,answer,hold+.16,68.07))
 # Every key names its operation. The output stays empty until the sum lands.
 for j,(k,x,w,start,finish) in enumerate([('boat',-394,150,62.45,a),('English',-168,242,a,b),('Spanish',99,243,c,d),('=',277,72,d,d+.46),('barco',411,163,d+.13,67.38)]):
  on=62.21+.063*j
  env=fade(on,on+.46,hold+.03,68.07)
  tone=[pale,tint(gold,.44),tint(tones['Spanish'],.37),pale,tint(tones['Spanish'],.71)][j]
  base=anchor('Key | '+k,V((x,-211,0)),CAL,h)
  plate('Key wall | '+k,CAL,base,(0,-4,0),w,75,12,(.042,.158,.175,1),env)
  o=plate('Key | '+k+' surface',CAL,base,(0,0,3),w,74,12,(.012,.061,.078,1),env)
  rim=plate('Key | '+k+' trace',CAL,base,(0,0,4),w,74,12,tone,fade(start-.105,start+.13,finish+.03,finish+.36),2.06,(start-.22,start+.09))
  gain(o,[(start-.18,1),(start+.06,2.93),(finish,1.93),(finish+.22,1)])
  if j in (1,2,3):
   keys(base,'location',[(start-.12,V((x,-211,0))),(start+.07,V((x,-216,0))),(start+.36,V((x,-211,0)))])
  if j in (1,2):
   sx=-89
   stroke('Operator • horizontal '+str(j),CAL,base,[(sx-13,0,6),(sx+13,0,6)],tone,2.4,env)
   if j==2:stroke('Operator • add',CAL,base,[(sx,-13,6),(sx,13,6)],tone,2.4,env)
  if j==3:
   for y in (-6,6):stroke('Equals',CAL,base,[(-13,y,6),(13,y,6)],tone,2.5,env)
  else:
   caption('Entry | '+k,CAL,base,k,(17 if j in (1,2) else 0,1,7),49 if j in (0,4) else 46,tone,env if j!=4 else fade(d,d+.28,hold+.03,68.07))
 for j,k in enumerate(['English','Spanish']):
  p=bpy.data.objects['Mean | '+k]
  t=58.36+.64*j
  label('Display | '+k,k,p,(0,-57),44,fade(t,t+.69,74.29,75.02),tint(tones[k]))
  if j==0:beam('Read | ghost',CAL,p,zero,offset,pale,.067,a,a+.29,fade(a,a+.4,c,d,.38),4)
 # The small permanent arrow really has the exact inherited length.
 carrier=anchor('Calculate • base',en,CAL)
 tip=anchor('Calculate • result',offset,CAL,carrier)
 tip['role']='Word − source language + target language'
 # Draw both true head-to-tail operations. One stays as a witness while
 # the next one grows. They meet at the tip of the borrowed boat direction.
 for i,(start,finish,source,target,tone) in enumerate([(a,b,en+offset,offset,gold),(c,d,offset,sp+offset,tones['Spanish'])]):
  name=['Remove English','Add Spanish'][i]
  # Leave the first, quieter leg connected while the second grows.
  env=([(start,0),(start+.19,1),(b-.13,1),(b+.17,.34),(d,.34),(d+.32,0)]
       if i==0 else fade(start,start+.19,hold+.11,68.03))
  ray=beam(name,CAL,map0,source,target,tone,.102,0,0,env,7.83)
  for f in range(frame(start),frame(finish)+1):
   t=(f-1)/30
   u=ramp(t,start,finish);ds=optics(t,source);dt=optics(t,target)
   r=u*ds/(dt*(1-u)+u*ds)
   base=(source-offset).lerp(target-offset,r)
   q=base+offset
   kf(carrier,'location',f,base)
   v=max(.0001,min(1.,r*6))
   morph(ray,t,source,q if r>.00001 else source+(target-source)*.00001,.109*v,.79*v,.298*v)
  for o in ray:gain(o,[(start,1.58),(finish,1.76),(finish+.56,1.2)])
 # Identify the surviving step at its own physical position.
 # This leader is topology-neutral. The one live arrow remains full size.
 e=fade(b-.24,b+.09,c+.04,c+.31)
 tag=anchor('Extract • pointer',offset*.51,CAL)
 bill(tag)
 label('Remainder','meaning',tag,(152,-28),45,e,pale,CAL)
 stroke('Meaning leader',CAL,tag,[(.18,-1.04,0),(2.6,-1.86,0),(4.48,-1.86,0)],tint(pale),.054,e)
 for k in ('English','Spanish'):
  prefix=k+' • mean · '
  for side in ('shaft','head'):
   ob=bpy.data.objects[prefix+side]
   # The original R7 mean never changes its position in the calculation.
   opacity(ob,[(60.45,1 if k=='English' else .91),(a-.12,1 if k=='English' else .32),(b,.25),(c,.23),(d,.22 if k=='English' else .52),(67.32,.32 if k=='English' else .53),(68.64,1)])
 # The answer becomes a direction from the same hub. Its head coincides
 # exactly with the sum. Freeze text until this last endpoint is reached.
 out=beam('Result • barco',CAL,map0,zero,sp+offset,pale,.078,d,d+.49,fade(d,d+.32,67.42,68.11),8)
 mark('Sum | barco',CAL,map0,sp+offset,.208,pale,fade(d-.09,d+.16,67.31,68.12))
def citation():
 g=DOC
 h=sheet('2017 • evidence',g,964,340,7)
 keys(h,'location',[(67.99,V((635,-42,0))),(69.16,V((332,27,0))),(70.29,V((326,22,0))),(72.99,V((325,19,0))),(74.34,V((649,33,0)))])
 orient(h,[(67.92,-.83,-.15,-.11),(69.25,.034,.045,.026),(71,.063,.005,.004),(72.94,.085,.009,-.015),(74.4,.86,-.11,.08)])
 env=fade(68.02,68.96,73.12,74.27)
 lettering=fade(68.71,69.12,73.02,73.81)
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
  caption('Title '+str(l),g,h,txt,(0,72-64*l,14),63,navy,lettering)
 plate('Paper • rule',g,h,(0,-56,11),304,1.6,.6,(.48,.39,.23,1),env)
 caption('Source',g,h,'Google · 2017',(0,-103,13),45,(.037,.138,.14,1),lettering)
def confirm():
 # Bring the shared operation back when the translation experiment is named.
 # A new target changes which answer is possible. The paper gives context.
 k='French';end=tips[k]
 env=fade(68.63,69.76,74.43,75.02)
 ob=bpy.data.objects['Mean | French']
 beam('Reapply • French',DOC,map0,zero,end,tones[k],.093,0,0,env,10.)
 label('Reapply | French','French',ob,(-4,58),43,env,tint(tones[k]))
 hull=anchor('Return to the model',sp,DOC)
 # Use the calculation result itself to return to the familiar input.
 keys(hull,'location',[(67.37,sp),(68.43,zero),(69.73,en),(70.12,en)])
 tip=anchor('Reapply • result',offset,DOC,hull)
 word=label('Reapply | boat','boat',tip,(0,118),53,fade(69.36,69.71,70.20,70.64))
 for f in range(frame(70.12),frame(72.8)+1):
  t=(f-1)/30
  start,finish,u=(en,zero,ramp(t,70.12,71.34)) if t<=71.34 else (zero,end,ramp(t,71.43,72.76))
  u=u*optics(t,start)/(optics(t,finish)*(1-u)+u*optics(t,start))
  kf(hull,'location',f,start.lerp(finish,u))
 label('Reapply | bateau','bateau',tip,(9,118),54,fade(72.67,73.05,74.38,75.11))
def create():calculator();citation();confirm()
