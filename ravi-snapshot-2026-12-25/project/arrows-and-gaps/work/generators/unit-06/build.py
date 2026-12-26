"""B057–B065. Run from Blender 4.3.2. Nothing in this builder runs during playback."""
import sys,time,os,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT),str(ROOT.parent),str(ROOT.parent/'unit-05')]
from production import load,spans
import stage as s,direction as d,models as m
from stage import *
from models import GOLD,MINT,BLUE
spec=load();unit,first,last=list(spans(spec))[5]
sc=s.sc;sc['unit']=6;sc['preceding frames']=first-1;sc.frame_end=unit['frames'];sc.name='06  •  A step toward house'
clock=read(ROOT/'clock.json');assert round(clock[-1]['end']*30)==sc.frame_end and len(clock)==unit['cues']
assert {r["beat"]:" ".join(w["w"] for w in r["words"]) for r in clock}==read(ROOT/"approved.json")
guide=bpy.data.texts.new('START HERE • Direction 06')
guide.write('One camera • 30 fps • master frame '+str(first)+'\nEdit the camera, objects and color curves in the Dope Sheet.\n')
for row in clock:
 frame=round(row['start']*30)+1
 sc.timeline_markers.new(row['beat'],frame=frame)
 guide.write('\n'+row['beat']+'    '+str(frame)+'\n'+'   '.join(str(round(w['t0']*30)+1)+' '+w['w'] for w in row['words'])+'\n')
guide.cursor_set(0,character=0)
T=d.Q5;M=d.mean;O1=d.FAR;L=d.LENGTH;HB='houseboat';CT='cutter'
SIDE=T@Q(Y,-pi/2)
local=lambda x,y,z:T@V((x,y,z))
ivory='FFF0CE';cold='9FCBD6'
# The local move stays on the two endpoints. The wider composition is
# driven by the gold copy, with its translation and scale solved together.
NEAR=4.16
WIDE=43.6
MX,MY=705,489
WX,WY=1035,551
def smooth(t,start,end):
 u=clamp((t-start)/(end-start))
 return u*u*u*(10+u*(6*u-15))
def travel(t):
 return smooth(t,54.82,60.94)
def dolly(u):
 return NEAR*(WIDE/NEAR)**u
def camerat(t):
 a=smooth(t,44.4,48.62);g=ramp(t,69.04,75.62)
 distance=D4*lerp(1.,shrink,ramp(t,24.79,25.72))
 q=T;x=640;y=360;target=M
 if a>0:
  # Sweep the camera around the real houseboat step. Use the projected
  # bearing as a guide, so the tip keeps moving upward during the turn.
  B0=T@Z
  z=B0.dot(axis)
  tangent=(B0-axis*z).normalized()
  arc=tangent.angle(SIDE@Z)
  if axis.dot(tangent.cross(SIDE@Z))<0:arc=-arc
  b=Q(axis,arc*a)@tangent
  b=b*sqrt(1-(z*(1-a))**2)+axis*(z*(1-a))
  k=(axis-b*axis.dot(b)).normalized()
  angle=lerp(math.atan2(delta.dot(T@Y),delta.dot(T@X)),math.atan2(delta.dot(SIDE@Y),delta.dot(SIDE@X)),a)
  xx=k*cos(angle)+k.cross(b)*sin(angle)
  q=Matrix((xx,b.cross(xx),b)).transposed().to_quaternion()
  x=lerp(640,MX,a);y=lerp(360,MY,a)
  distance=lerp(distance,NEAR,a)
 if a>=1:
  q=SIDE
  u=travel(t);distance=dolly(u)
  x=lerp(MX,WX,u);y=lerp(MY,WY,u)
 if g>0:
  q=SIDE.slerp(endq,g)
  x,y=lerp(WX+(H-M).dot(SIDE@X)*F/WIDE,640,g),lerp(WY-(H-M).dot(SIDE@Y)*F/WIDE,360,g)
  distance=exp(lerp(log(WIDE),log(4.6),g))
  target=H
 camera(target+(q@Z)*distance+(q@X)*((640-x)*distance/F)+(q@Y)*((y-360)*distance/F),q,1.)
def point(name,p,c,r,a):
 if a<.001:return
 u=r*depth(p)/F
 sphere(name,p,u,c,a,.56);sphere(name+' • core',p+s.B*u*.88,u*.44,'FFF9D9',a,.84,True)
def ray(name,start,end,c,w,h,a,tip=0,glow=.23):
 if a<.001 or depth(end)<.05 or depth(start)<.05:return
 v=end-start
 if v.length<.01:return
 px=depth(end)/F
 projected=math.dist(project(start),project(end))
 if projected<.7:return
 normal=v.normalized()
 if name.startswith('House ') and name[-1].isdigit():
  # Turn the arrowheads into the local plane when the camera looks down the shaft.
  normal=normal.lerp((end-screen(*project(start),depth(end))).normalized(),ramp(t,71.22,75.58)).normalized()
 f=clamp(projected/40)
 length=min(v.length*.5,px*(h*2.65+tip)*f)
 cap=end-normal*min(v.length*.1,px*tip*.9)
 neck=end-normal*length
 line(name+' • shaft',start,neck+normal*px*.18,w*.5*px,c,a,glow,flat=True)
 line(name+' • head',neck,cap,h*px*f,c,a,glow+.13,'tip',True)
def note(key,word,x,y,tx,ty,h,c,a,side=1):
 if a<.001:return
 edge=x-side*(tw(word,h,'roman')*.5+10)
 inkline(key+' • leader',tx,ty,edge,y,1.35,c,a*.77)
 label(key,word,'roman',x,y,h,c,a,.08)
# Illustrative local coordinates. A reading changes along just one of three
# fixed axes at each stop. Adjacent uses share a bearing, with different lengths.
families=[
 ('transport','FFBE7E',('galleon','carrack','coracle','longship')),
 ('sport','F39BC1',('canoe','kayak','speedboat')),
 ('patrol',BLUE,('cutter','trireme','hovercraft')),
 ('staying aboard',MINT,('houseboat','yacht','runabout'))]
field={k:j for j,(_,_,names) in enumerate(families) for k in names}
# Three linear basis vectors projected into the same local space.
basis=Matrix(((1,0,.35),(0,1,-.21),(0,0,.89)))
pts=[ [(-276,-121),(-225,-120),(-174,-105),(-250,-81)],
      [(-267,137),(-190,157),(-239,164)],
      [(290,119),(194,111),(236,81)],
      [(259,-163),(211,-75),(170,-123)] ]
def center(dic):
 avg=sum(dic.values(),V())/len(dic)
 return {k:p-avg for k,p in dic.items()}
def mapped():
 result={}
 for j,(_,_,names) in enumerate(families):
  for i,k in enumerate(names):
   x,y=pts[j][i];z=([-47,-85,-107,-9],[-64,28,-12],[16,57,4],[91,65,118])[j][i]
   dep=D4-z*D4/F
   result[k]=local(x*dep/F,-y*dep/F,z*D4/F)
 return center(result)
purpose=mapped()
shrink=.73
delta=purpose[HB]*shrink
# The viewing plane contains the displacement and the boat mean.
v=T.inverted()@delta
roll=-math.atan2(v.x,v.y)
SIDE=T@Q(Z,roll)@Q(Y,-pi/2)
factor=10./shrink
H=O1+delta*factor
axis=delta.normalized()
endq=(SIDE@Z).rotation_difference(axis)@SIDE
print('spatial',T.inverted()@delta,H-O1,L,flush=True)
# The first two changes leave a third reading still available to change.
basis_inv=basis.inverted()
locks=(24.79,26.56,28.16)
def regroup(k,t):
 v0=basis_inv@(T.inverted()@(d.tips[k]-M))
 v1=basis_inv@(T.inverted()@purpose[k])
 for j,stop in enumerate(locks):
  v0[j]=lerp(v0[j],v1[j],ramp(t,stop,stop+[.93,.86,1.49][j]))
 return M+(T@(basis@v0))*lerp(1.,shrink,ramp(t,24.79,25.72))
def fleet(t):
 s.layer='01  /  Fleet • thirteen tips'
 front=1-ramp(t,44.7,48.4); alpha=1-ramp(t,69.23,71.16)
 if alpha<=.001:return {}
 positions={}
 for i,k in enumerate(d.names):
  p=regroup(k,t)
  positions[k]=project(p);pix=depth(p)/F
  g=field[k];group_ink=families[g][1]
  a=1-.78*band(t,1.4,2.33,12.58,14.35)
  focus=band(t,1.58 if k==HB else 2.28,2.07 if k==HB else 2.91,12.56,14.58)
  if k in (HB,CT):a=1.
  else:focus=0
  emphasis=focus
  if k in (HB,CT):
   emphasis+=band(t,21.16,22.25,44.3,45.63)
  talk=[35.66,37.66,38.69,41.82][g]
  emphasis+=pulse(t,talk,1.0 if g!=3 else 1.42)*.76
  amplify=band(t,34.12,34.88,43.55,44.22)
  a*=1-amplify*.56*(1-pulse(t,talk,1.54 if g!=3 else 2.38))
  if k==HB:a=1.;emphasis+=ramp(t,45.58,46.58)
  c=mix(d.HUES[k],group_ink,band(t,29.02,30.68,44.88,47.66)*.89)
  reveal=band(t,55.22,58.35,62.12,64.44)
  c=mix(c,group_ink,reveal*.92)
  a*=alpha*(1-((.83-.45*reveal) if k!=HB else .14)*(1-front))
  rad=lerp(1.,max(.0094/pix,1.6),front)+emphasis*.78
  hh=lerp(3.4,max(.031/pix,6.3),front)+emphasis*1.6
  rr=lerp(2.9,max(.026/pix,5.34),front)+emphasis*2.45
  normal=(p-screen(*project(O1),depth(p))).normalized().lerp((p-O1).normalized(),1-front).normalized()
  cap=p-normal*rr*pix*.94;neck=cap-normal*hh*2.91*pix
  line('Shaft | '+k,O1,neck+normal*hh*.02*pix,rad*pix,c,a,.39)
  line('Head | '+k,neck,cap,hh*pix,c,a,.26 if k=='longship' else .46,'tip',True)
  sphere('Pin | '+k,p,rr*pix,c,a,.62)
  sphere('Nucleus | '+k,p+s.B*rr*pix*.88,rr*pix*.42,mix(c,'FFFFFF',.6),a,.3,True)
 s.layer='02  /  Gold mean and origin'
 d.light('Distant | hearth',O1,9.71+2.4*pulse(t,60.94,.7),'FFB650','FFF1B6',alpha*(1-band(t,44.4,45.19,54.22,54.87)))
 if t<44.61:
  import meaning
  meaning.average(102.46,d.tips,O1,M)
 else:
  ray('Mean',O1,M,GOLD,5.6,8.1,alpha,0,.69)
  point('Boatness end',M,GOLD,6.4+2.6*pulse(t,49.59,.71),alpha*(1-front))
 return positions
# A piece of workshop hardware in the hologram. The type rides on the drum,
# on tangents to the cylinder. The brass stops and backing stay still.
drum_words=[
 ('size','mass','width','length','crew','draft','range','price'),
 ('age','range','fuel','depth','crew','width','draft','weight','length','volume','capacity'),
 ('speed','crew','length','mass','range','power','draft','fuel','depth','width','crew','range','power','time aboard')]
def measures(t):
 if t<2.8 or t>44.91:return
 s.layer='03  /  Three rotating drums'
 y=86
 for j,words in enumerate(drum_words):
  x=331+309*j;stop=locks[j];at=(3.65,4.27,4.95)[j]
  a=band(t,at-.62,at-.07,43.92,44.72)
  if a<.001:continue
  a*=1-.38*band(t,6.1,7.3,9.9,11.68)-.47*band(t,31.28,33.2,43.4,44.52)
  bright=pulse(t,at,.59)+pulse(t,stop,.38)+pulse(t,17.67,.81)*.79
  done=ramp(t,stop-.02,stop+.16)
  accent=mix('A38052','FFCB76',min(1,bright+done*.53))
  ident='Drum %d '%(j+1)
  card(ident+'rim',x,y,292,119,22,accent,a,.13,1.18)
  card(ident+'housing',x,y,286,113,20,'102E3A',a,0,1.16)
  card(ident+'well',x,y,254,100,12,'061621',a,0,1.13)
  # Multiply the angle by the number of passing properties. The last turn brakes.
  u=clamp((t-(21.91+j*.065))/(stop-21.91-j*.065))
  travel=(len(words)-1)*(u-.113*sin(2*pi*u))
  if u>=1:travel+=.037*sin((t-stop)*18)*max(0,1-(t-stop)/.24)
  z=1.00;pitch=.846;radius=52.5
  # A curved face made of individual strips, shaded from the fixed top light.
  for n in range(-7,8):
   theta=n*.15
   card(ident+'glaze '+str(n),x,y+radius*sin(theta),246,8.45*cos(theta)+.48,1,mix('142F3D','305362',cos(theta)**3),a,.0,1.017)
  for sign in (-1,1):
   for n in (0,1):
    off=sign*(24+2*n)
    inkline(ident+str((sign,n)),x-122,y+off,x+122,y+off,1.4,accent,a*(.57 if n else .98),.07,.85)
   face(ident+'lamp'+str(sign),'ball',x+sign*135,y,4.25,mix('906E40','FFE394',max(done,min(1,bright))),a,.27+.31*done,.79)
  for i,word in enumerate(words):
   theta=(i-travel)*pitch
   if abs(theta)>1.29:continue
   alpha=a*(1-ramp(abs(theta),.28,.95))*(1-(1-band(t,21.67,22.16,stop-.1,stop+.18))*ramp(abs(theta),.08,.52))
   if alpha<.001:continue
   # Each registered inscription is an editable native FONT.
   height=25 if len(word)<10 else 22
   shape,asp,scale=fontshape(word,'roman')
   z=.91+.036*(1-cos(theta))
   centerpoint=screen(x,y+radius*sin(theta),z)
   ink=mix(ivory,'FFCF7F',clamp(bright*.86+done*.43))
   put(ident+'engraved %02d '%i+word,shape,centerpoint,s.A@Q(X,-theta),height*scale*z/F,ink,alpha,.05,True)
def compare(t,p):
 s.layer='04  /  The pair'
 if t<15:
  for k,x,tx,c,at,hi,side in [(HB,235,350,MINT,1.94,7.68,-1),(CT,1041,983,BLUE,2.55,9.28,1)]:
   a=band(t,at-.31,at+.33,12.9,14.5)
   px,py=p[k]
   note('ID '+k,k,tx,569,px+side*10,py+6,32,c,a,side)
   v=band(t,at+.02,at+1.15,12.58,14.1)
   m.vessel(k,x,365,236,v*(.60+.4*pulse(t,hi,1.17)),.23-.041*(t-at),pulse(t,hi,1.08))
   label('Role '+k,'a home' if k==HB else 'patrol','script',x,477,36,GOLD,band(t,hi-.58,hi+.06,12.17,13.21))
 if 10.5<t<21.9:
  for j,(dx,dy) in enumerate([(314,38),(205,-139),(0,-194)]):
   a=band(t,10.66+j*.31,11.47+j*.31,20.25,21.81)
   for i in range(-10,10):
    x=640+i*dx/10;y=360+i*dy/10
    inkline('Axis %d %d'%(j,i),x,y,x+dx*.063,y+dy*.063,1.57,'ABCFCE',a*(.36+.33*pulse(t,17.46+.34*j,.64)))
 if not 20.3<t<45.16:return
 s.layer='04b  /  Grouped by use'
 # Follow the two named endpoints throughout the entire experiment.
 x,y=p[HB];u,v=p[CT]
 a=band(t,20.56,21.6,44.80,45.12)
 b=band(t,20.56,21.6,44.18,44.78)
 slide=ramp(t,26.56,28.32)
 hx=lerp(469,1159,ramp(t,24.8,25.90))-55*ramp(t,27.11,27.45);hy=lerp(653,204,ramp(t,26.15,27.32))
 cx=1165-217*band(t,25.94,26.28,26.95,27.54);cy=lerp(558,463,ramp(t,27.48,27.97))+68*band(t,25.81,26.12,27.17,27.54)
 label('Follow houseboat',HB,'roman',hx,hy,27,MINT,a,.15)
 # The leader touches the edge facing the tip, with a clear gap from the letters.
 vx=hx-x;vy=hy-y;mag=max(.1,math.hypot(vx,vy));trim=min(1,108/max(.01,abs(vx)),26/max(.01,abs(vy)))
 inkline('Trace houseboat',x+vx*11/mag,y+vy*11/mag,hx-vx*trim,hy-vy*trim,1.6,MINT,a*.89)
 label('Follow cutter',CT,'roman',cx,cy,27,BLUE,b,.15)
 vx=cx-u;vy=cy-v;mag=max(.1,math.hypot(vx,vy));trim=min(1,76/max(.01,abs(vx)),23/max(.01,abs(vy)))
 inkline('Trace cutter',u+vx*11/mag,v+vy*11/mag,cx-vx*trim,cy-vy*trim,1.6,BLUE,b*.89)
 # Name the four directions after they are distinguishable without words.
 for g,(word,clr,vessels) in enumerate(families):
  xx,yy=[(191,228),(195,494),(1096,535),(1108,275)][g]
  at=[34.9,37.19,38.03,40.10][g]
  vis=band(t,at-.42,at+.24,43.8,44.58)
  if vis<.001:continue
  show=word if not g==0 else 'transport'
  label('Use '+str(g),show,'roman',xx,yy,31 if g!=3 else 26,clr,vis,.2)
  # A small bracket follows the outside of each bundle.
  angles=[(2.54,2.88),(3.49,3.88),(-.60,-.20),(.268,.56)][g]
  lo,hi=angles
  rr=[341,343,377,363][g]
  for i in range(12):
   def curve(k):
    h=lerp(lo,hi,k/12);return (640+rr*cos(h),360-rr*sin(h))
   inkline('Arc %d %d'%(g,i),*curve(i),*curve(i+1),2.7,clr,vis*.79,.17)
 m.vessel('carrack',192,335,167,band(t,34.53,35.54,43.81,44.55),.15)
 m.vessel('kayak',195,566,189,band(t,36.72,37.66,43.81,44.55),.17)
 m.vessel(CT,1098,605,166,band(t,37.83,38.73,43.81,44.55),.14)
 # The cruise ship is a named comparison at the edge of the same live-aboard
 # bundle. It does not replace an original boat or change the mean.
 a=band(t,39.59,40.38,44.12,44.62)
 m.vessel('liner',620,204,185,a,0)
 label('Voyage','cruise ship','roman',620,270,23,MINT,a)
 if a>.001:
  inkline('Voyage pointer',709,235,822,234,1.5,MINT,a*.72)
 m.vessel(HB,1121,345,172,band(t,40.46,41.29,44.46,45.03),.11,pulse(t,43,.94))
def step(t):
 time=t
 t=float(np.interp(t,[0,44.55,47.45,48.35,48.53,50.07,54.22,54.81,57.12,58.66,61.14,62.32,63.33,64.02,69.04,75.62,78],[0,40.23,44.3,45.26,46.36,47.97,51.69,52.34,54.41,56.47,58.93,60.08,61.94,63.16,65.14,71.69,74]))
 if not 44.8<time<72.0:return
 s.layer='05  /  A step from the mean'
 a=band(t,44.3,45.26,65.04,66.64)
 x,y=project(M);u,v=project(M+delta);ox,oy=project(O1)
 tx=min(x+192,1135)
 label('Boatness','boatness','roman',tx,y+86,34,GOLD,a,.17)
 inkline('To mean',x+15,y+4,tx-8,y+55,1.7,GOLD,a)
 b=band(time,44.8,45.12,68.3,69.7)
 label('Destination','houseboat','roman',1104,204,lerp(27,31,smooth(time,45.12,48.48)),MINT,b)
 h=travel(time)
 # Keep the leader outside the wire hull as the boat tip moves below it.
 knee=smooth(h,.42,.81)
 ex=lerp(979,966,knee);ey=lerp(204,409,knee)
 inkline('Houseboat tip',u+9-17*knee,v+3-13*knee,ex,ey,1.6,MINT,b)
 inkline('Outside hull',ex,ey,979,204,1.6,MINT,b*knee)
 m.vessel(HB,1124,320,208,band(t,44.15,45.13,65.05,66.02),.14*sin(t*.45),pulse(t,61.62,1.0))
 a=band(t,46.32,46.73,65.21,66.42)
 progress=ramp(t,46.36,47.97)
 if a>.001:
  ray('Step • original',M,M+delta*progress,ivory,4.6,9.4,a,5,.63)
  point('Joint',M,GOLD,7,a)
  for j in range(3):
   # Short perpendicular alignment marks distinguish this from a full ray.
   pos=M+delta*(.39+.066*j);perp=delta.cross(SIDE@Z).normalized()*.044
   line('Registration %d'%j,pos-perp,pos+perp,.0075,MINT,a*ramp(progress,.48,.82),.3,flat=True)
  if t<65:
   d.sheen('short step',M,M+delta*.86,.034,'FFFCBC',1.34*ramp(t,60.08,61.94)-.16,.21,.7*band(t,60,60.54,61.6,62.1))
 if t>50:
  b=band(time,60.04,60.77,62.14,62.93)
  label('Common origin','common origin','roman',ox+70,oy+82,26,ivory,b,.14)
  inkline('Source',ox,oy+52,ox,oy+15,1.65,GOLD,b)
def copy_and_homes(t):
 time=t
 t=float(np.interp(t,[0,44.55,47.45,48.35,48.53,50.07,54.22,54.81,57.12,58.66,61.14,62.32,63.33,64.02,69.04,75.62,78],[0,40.23,44.3,45.26,46.36,47.97,51.69,52.34,54.41,56.47,58.93,60.08,61.94,63.16,65.14,71.69,74]))
 if t<51.64:return
 s.layer='06  /  Return and grow'
 # A constant world length would shrink as the view widens. Compensate
 # for depth, then grow the visible length too. Both finish at the origin.
 reach=travel(time)
 ratio=dolly(reach)/WIDE
 progress=reach*ratio
 scale=ratio*lerp(WIDE/NEAR,factor,reach)
 start=M.lerp(O1,progress);end=start+delta*scale
 b=smooth(time,54.24,54.84)
 h=ramp(t,65.15,71.69)
 w=4.6+1.46*reach
 ray('House mean',start,end,GOLD,w,9.4,b,0,.62)
 point('Travel pin',start,GOLD,5.5,b*(1-ramp(reach,.92,1.)))
 for j in range(3):
  pos=start+delta*scale*(.39+.066*j);perp=delta.cross(SIDE@Z).normalized()*.044*scale
  line('Traveller %d'%j,pos-perp,pos+perp,.0075*scale,MINT,b*(1-ramp(reach,.45,.88)),.31,flat=True)
 if t<65:
  d.sheen('long direction',O1,H,.151,'FFFAAB',1.37*ramp(t,61.9,63.37)-.15,.19,.79*band(t,61.86,62.28,63.19,63.48))
 a=band(t,62.81,63.4,65.35,66.36)
 x,y=project(H)
 label('House','house','roman',x+168,y,40,GOLD,a,.23)
 inkline('Long label',x+40,y,x+85,y,1.65,GOLD,a)
 s.layer='07  /  Homes'
 if time<57.7:return
 strength=smooth(time,57.72,60.88)
 # The group exists in 3D before the camera moves. The central vector is the
 # arithmetic mean, and is never replaced with the source of a new set of rays.
 # Two local readings, floor area to the right and age upward.
 # Cabin 0 and cottage 2 intentionally occupy adjacent positions.
 placements=[(-318,-145),(-113,175),(-282,-166),(322,58),(-202,-89),(409,161),(112,-215),(-401,135),(259,196),(68,111),(222,-137),(-147,20)]
 offsets=center({i:endq@V((dx*4.6/F,-dy*4.6/F,0)) for i,(dx,dy) in enumerate(placements)})
 inks=['81E2C1','93DDE6','F6BAD2','F1DB8C','98BFFF','FFBB85','FFA78A','8CD7FF','FF9FAD','78E1CC','FFCE8E','D4B5F9']
 for i,off in offsets.items():
  tip=end+off*(scale/factor);clr=inks[i]
  radius=1.28+3.94*h
  ray('House %02d'%i,start,tip,clr,1.35+1.18*h,2.44+h*3.42,strength*(.24+.50*h),radius,.15)
  point('Home pin %02d'%i,tip,clr,radius,strength*(.46+.54*h))
  a=ramp(t,67.12+.051*i,68.64+.049*i)
  if a>.001:
   # Put each miniature beyond its pin in the local tangent plane.
   dx,dy=placements[i];size=.00395*(.89+dx*.00048)
   ox,oy=[(-65,0),(0,-78),(3,60),(62,38),(-65,-65),(59,42),(0,51),(-62,6),(12,-105),(-8,-83),(56,54),(-64,-23)][i]
   pos=tip+endq@V((ox*4.6/F,oy*4.6/F,.02))
   anchor=pos+endq@Y*size*22
   diff=anchor-tip
   if diff.length>.17:
    line('Home tie %02d'%i,tip+diff.normalized()*.034,anchor-diff.normalized()*.155,.002,clr,a*.63*ramp(t,70.45,71.74),.15,flat=True)
   m.home(i,pos,endq@Q(X,.18)@Q(Y,-.47+.11*sin(i*31)),size,a,clr)
 point('House mean point',end,GOLD,6.1+3.06*pulse(t,72.72,.67),strength)
 # The mean is seen end-on, just as it was in B056.
 if t>70.92:
  point('Average glint',H,GOLD,10.8,ramp(t,71.31,72.52))
frames=range(1,sc.frame_end+1);test=os.getenv('TEST','');out=Path(os.getenv('OUT',str(ROOT))).resolve();out.mkdir(exist_ok=True,parents=True)
if test:frames=sorted(set(round(float(k)*30)+1 for k in test.split(',')))
for fr in frames:
 s.f=fr;t=(fr-1)/30
 camerat(t)
 p=fleet(t);measures(t);compare(t,p);step(t);copy_and_homes(t)
 if fr%450==0:print('sample',fr,flush=True)
if test:
 for n,ar in s.tracks.items():
  if n==s.cam.name:continue
  have={v[0] for v in ar}
  for fr in frames:
   if fr not in have:ar.append((fr,0,0,0,1,0,0,0,0,0,0,0,0,0,0))
  ar.sort()
for n in s.tracks:s.bake(n)
s.arrow_standard()
sc.frame_set(1)
if test and os.getenv('NORENDER'):
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'Direction-06-test.blend'),compress=False);raise SystemExit(0)
if test:
 import light
 render=light.Renderer(sc)
 for fr in frames:
  sc.frame_set(fr);render.render(out/('%05d.png'%fr))
 render.close()
else:
 import clean_scene as clean
 for o in [*bpy.data.fonts,*bpy.data.images]:
  if o.filepath=='<builtin>':continue
  path=Path(o.filepath)
  rel=path.name if o in list(bpy.data.images) else 'fonts/'+path.parent.name+'/'+path.name
  clean.setpath(o,'//../unit-05/assets/'+rel)
  for entry in getattr(o,'packed_files',[]):clean.setpath(entry,'//../unit-05/assets/'+rel)
 sc.render.filepath='//exports/frame-'
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False;area.spaces.active.shading.color_type='OBJECT'
 clean.reset_browser();bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'Direction-06.blend'),compress=True,relative_remap=False)
