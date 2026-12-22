"""Unit 05. All local time in guide seconds, conformed at the word anchors by build.py."""
import stage as s
from stage import *
import wireboats as wb
HUES={'canoe':'81E2C1','kayak':'93DDE6','longship':'F6BAD2','coracle':'F1DB8C','runabout':'98BFFF','speedboat':'FFBB85','galleon':'FFA78A','yacht':'8CD7FF','hovercraft':'FF9FAD','houseboat':'78E1CC','cutter':'91D7F3','carrack':'FFCE8E','trireme':'D4B5F9'}
names=list(HUES)
ACC='FFD18A';cream='FFF0CA';aqua='83E5DA';white='FFF2CB'
def vector(p,n):return V(p['Map pin | '+n]['pos'])-V(p['Vector | '+n]['pos'])
flat={k:vector(plate3,k) if k!='cutter' else V((*vector(plate4,k)[:2],-.005)) for k in names}
tips={k:vector(plate4,k) for k in names}
mean=sum(tips.values(),O.copy())/len(tips)
FAR=mean-back*98.
offset3=V(plate3['camera']['pos'])-V(plate3['Vector | yacht']['pos'])-(Q3@Z)*D3
def ease_cam(t):
 # The camera scale is chosen once. Frame 1 advances by the documented last step.
 d0=(E1-E0).length/S;v=exitcam['exit_step']*30/S;span=(d0-D3)*3/v
 return D3+(d0-D3)*(max(0,1-t/span)**3)
def shot(t):
 cam['halo']=1-ramp(t,.12,.43);cam.keyframe_insert('[\"halo\"]',frame=s.f)
 if t<8.89:
  camera(Q3@Z*ease_cam(t)+offset3*ramp(t,.48,1.42),Q3,ramp(t,.14,2.05))
  return
 if t<33:
  sweep=keys(t,(8.89,0),(11.93,1),(15.6,1),(17.08,0))
  q=Q3.slerp(Q4,ramp(t,8.89,11.93))
  q=Q(Z,rad(11.5*sweep))@q@Q(X,rad(3*sweep))
  a=band(t,19.3,23.8,26.6,30.96)
  q=Q(Z,rad(22.4*a))@q@Q(X,rad(-16*a))
  d=keys(t,(8.89,D3),(11.93,5.88),(15.5,5.88),(17.08,D4),(19.3,D4),(24,6.76),(26.6,6.76),(30.96,D4))
  camera(q@Z*d+offset3*(1-ramp(t,8.89,11.82)),q,1)
  return
 # Continuous logarithmic dolly distances. Every wide view returns to the same tripod.
 a=keys(t,(33,0),(35.4,24),(38.7,30),(41.08,48),(44.92,90),(46.53,90),(48.94,68),(51.35,90),(56.08,90),(58.69,39),(60.41,39),(63.14,90),(64.63,90),(67.79,48),(70.68,48),(72.64,90),(82.02,90),(87.3,52),(93.8,37),(98.32,37),(100.8,31),(103.85,0))
  # Aim at the local cluster, keeping its screen coordinate under explicit control.
 d=keys(t,(33,D4),(35.2,6.9),(38.6,5.87),(39.9,6.0),(41.67,14.3),(44.89,117.5),(46.57,117.5),(48.9,10.8),(49.12,10.8),(51.45,117.5),(56.08,117.5),(58.66,6.62),(60.54,6.62),(63.15,117.5),(64.59,117.5),(67.85,6.4),(70.68,6.4),(72.68,117.5),(82.02,117.5),(87.0,10.3),(91.5,9.8),(94.45,7.04),(98.33,7.04),(100.82,7.3),(103.85,D4),geo=True)
 x=keys(t,(33,640),(35.45,704),(38.74,706),(41.55,958),(44.9,1159),(46.57,1159),(48.91,938),(49.14,938),(51.42,1159),(56.08,1159),(58.67,834),(60.54,834),(63.14,1159),(64.62,1159),(67.8,878),(70.65,878),(72.67,1159),(82.02,1159),(87.,908),(91.5,908),(94.5,857),(98.33,857),(100.82,779),(103.85,640))
 y=keys(t,(33,360),(35.5,383),(39,384),(44.9,414),(46.6,414),(48.9,385),(51.4,414),(56.08,414),(58.65,391),(60.5,391),(63.1,414),(64.65,414),(67.78,453),(70.65,453),(72.69,414),(82.03,414),(86.4,415),(91.92,415),(94.59,391),(98.34,391),(103.85,360))
 # Keep the beginning of the mean at the same screen position while opening up its tips.
 if 73.05<t<87.3:
  from math import atan,asin,degrees
  closer=ramp(t,73.05,75.79)*(1-ramp(t,82.02,87.0))
  d=d*(22/117.5)**closer
  u=519/F
  theta=degrees(atan(u)+asin((d/98)*2*u/sqrt(1+u*u)))
  a=lerp(theta,52,ramp(t,82.02,87.3))
 q=Q(up,rad(-a))@Q4@Q(Z,rad(-17*band(t,82.09,86.49,91.91,94.52)))
 center=mean*ramp(t,35.35,42)*(1-ramp(t,101,103.85))
 p=center+(q@Z)*d+(q@X)*((640-x)*d/F)+(q@Y)*((y-360)*d/F)
 camera(p,q,1)
def reticle(n,p,r,c,a,weight=1.4):
 if a<.001 or depth(p)<=0:return
 x,y=project(p);face(n,ring('orbit '+str(round(r))+' '+str(weight),width=weight/max(1,round(r))),x,y,r,c,a,.13,z=1.25)
def ui_rect(n,x,y,w,h,alpha,c='FFE1AB',z=2,corner=30,th=2.3):
 if alpha<.001:return
 for j in range(4):
  i,k=((-1,-1),(1,-1),(1,1),(-1,1))[j];xx=x+w*.5*i;yy=y+h*.5*k
  inkline(n+' H'+str(j),xx,yy,xx-i*corner,yy,th,c,alpha,.14,z)
  inkline(n+' V'+str(j),xx,yy,xx,yy-k*corner,th,c,alpha,.14,z)
def frames(t):
 s.layer='01  /  Memory · the two exposures'
 if t<10.9:
  z=depth(O);grow=ramp(t,.085,1.58)
  k=(.017+.983*grow)*min(1,D3/z)**.32
  # Two contact prints emerge from one speck of light.
  shift=band(t,.26,.75,.89,1.52)
  x=640-132*shift;y=360+29*shift
  k*=1-.10*shift
  k2=.22*band(t,.31,.73,1.06,1.46)
  if k2>.002:
   xx=640+438*ramp(t,.31,.82);yy=360-216*ramp(t,.31,.82)
   photo('Memory 02 • waiting',40,xx,yy,k2,.64*band(t,.17,.86,1.30,1.86),45)
   ui_rect('Wait',xx,yy,1280*k2+10,720*k2+10,band(t,.39,.70,1.0,1.38),aqua,30,15,1.6)
  a=band(t,.125,.52,7.56,8.54)
  photo('Memory 01 • the tray',33,x,y,k,a,42)
  ui_rect('Emulsion 01',x,y,1280*k+13,720*k+13,band(t,.17,.49,.99,1.49),ACC,32,20,2.2)
  light=1-ramp(t,.12,.47)
  sphere('Amber • CRT phosphor',O,.0105/S,'FFCA91',light,1.3,True)

  if t>3.8:
   for i,(key,beg,vec,span) in enumerate([('Size',4.03,X,1.68),('History',5.07,Y,1.01)]):
    h=band(t,beg,beg+.36,beg+.81,beg+1.22)
    for sign in (-1,1):
     g=ramp(t,beg,beg+.47)
     x0,y0=640.,359.
     dest=([260.,359.] if sign<0 else [971.,359.]) if i==0 else ([640.,182.] if sign<0 else [640.,499.])
     u=lerp(x0,dest[0],g);v=lerp(y0,dest[1],g)
     dx=(0 if i else 14*sign);dy=(15*sign if i else 0)
     if g>.12:
      inkline('Register '+key+str(sign),x0+dx,y0+dy,u,v,5.,'1AB0AC' if i==0 else '3C80AD',h,.24)
      sphere('Travel '+key+str(sign),screen(u,v,1.),6.7/F,'FFA232',h,.36)
     if sign>0:
      if i==0:ui_rect('Size cue',1023,357,98,51,h,'EE8825',1.2,14,3)
      else:
       ui_rect('Earlier cue',642,153,118,47,h,'EE8825',1.2,14,3)
       ui_rect('Recent cue',646,599,152,57,h,'EE8825',1.2,14,3)
 if 16.8<t<19.53:photo('Memory 02 • proof',40,640,360,1,.96*band(t,17.04,17.45,17.85,18.44),18)
 if 30.8<t<35.6:
  h=band(t,30.94,31.66,33.71,35.33)
  for i in range(4):
   p,q=[(-2.88,-1.62),(2.88,-1.62),(2.88,1.62),(-2.88,1.62),(-2.88,-1.62)][i:i+2]
   u,v=[X*j+up*k for j,k in (p,q)]
   w=1+.38*ramp(t,33.24,35.33);u*=w;v*=w
   line('Photograph boundary '+str(i),u,v,.0042,'F2C690',h*.51,.34)
   for j,(a,b) in enumerate([(u,v),(v,u)]):line('Corner '+str(i)+str(j),a,a+(b-a)*.061,.0095,white,h,.55)
 if 66.3<t<71.4:
  # Deliberately faint reminder, behind the unchanged tips.
  mem=band(t,66.10,67.35,70.14,71.05)
  xx,yy=252,134
  photo('Memory 01 • on the tray',33,xx,yy,.31*mem,.98*mem,2)
  if mem>.35:ui_rect('Recollection',xx,yy,411*mem,237*mem,.63*mem,ACC,1.75,17,1.65)
 if t>103.7:
  photo('Memory 02 • recognize',40,640,360,1,.86*band(t,103.87,104.35,105.04,105.58),16)
def grille(t):
 s.layer='02  /  Reference planes and coordinates'
 show=band(t,8.17,9.18,15.82,17.08)*.82+band(t,19.24,20.69,25.21,26.85)*.58+band(t,104.97,106.22,110,111)*.55
 if show>.002:
  for j in range(-7,8):
   for axis,k in [(X,'X'),(Y,'Y')]:
    p=(X+Y-axis)*(.23*j)
    e=max(.28,sqrt(1.85**2-(.23*j)**2))
    line('Datum '+k+str(j),p-axis*e,p+axis*e,.0028 if j else .0038,'4AA7AC',(.32 if j else .65)*show*(1-.45*abs(j)/7),.025,flat=True)
  for i,(radius,w) in enumerate(((1.883,.0025),(1.78,.0034))):
   put('Reference circle '+str(i),ring('Datum ring '+str(i),width=w,N=160),O,I,radius,'59BDB9',.36*show,.04,True)
 for i,(k,u,c) in enumerate([('size',X,'98EBE1'),('history',Y,'B1CFFB'),('speed',Z,'FFD592')]):
  off=[20.96,21.43,22.23][i]
  a=band(t,off-.65,off-.12,24.96,25.91)
  g=ramp(t,off-.66,off+.11)
  hi=pulse(t,off+.29,.68)
  if i==2 and t<18.03:
   a=band(t,11.55,12.18,15.48,16.64);g=ramp(t,11.61,12.97);hi=pulse(t,12.35,.62)
  if a<.002:continue
  p=u*([2.02,2.,1.41][i] if t>18. else 1.27)*g
  line('Axis rear '+k,-p*.83,O,.0045,c,.35*a,.08)
  line('Axis '+k,O,p,.0065+.0025*hi,c,a*.72,.17)
  line('Axis head '+k,p-u*.077,p,.025,c,a,.38,'tip')
  x,y=project(p)
  if i==2:
   x,y=(642,56) if t>18 else (716,82)
  elif i==1:
   ex,ey=x,y;x,y=802,145
   if g>.8:
    inkline('History connection',x-12,y+24,ex+4,ey-5,1.38,c,a*ramp(g,.8,1)*.74,.16)
  else:x=1114;y=400
  label('Axis word '+k,k,'script',x,y,30+2*hi,c,a*ramp(g,.45,.93),.13)

def origin(t):
 # During the reveal, the local end remains immobile. Only the portion of shaft on display grows.
 u=ramp(t,33.43,43.48);reveal=(exp(4.9*u)-1)/(exp(4.9)-1)
 h=band(t,53.56,56.41,61.78,64.05)
 if 61.78<t<64.05:
  # Projective interpolation holds the marker in shot during the entire return.
  local=project(O)[0];far=project(FAR)[0]
  w=clamp((local-lerp(local,121,1-h))/(local-far))
  progress=w*depth(O)/((1-w)*depth(FAR)+w*depth(O))
  h=1-progress
 if t>98:h=ramp(t,98.93,101.31)**.24
 return FAR*(reveal*(1-h)),h
def tickfield(t):
 # Sparse survey marks make the optical scale change legible. They sit on the same axis in 3D.
 s.layer='07  /  Depth • survey planes'
 a=band(t,35.7,39.46,46.08,47.74)+band(t,49.14,50.78,53.88,56.4)*.6+band(t,62.68,63.8,64.65,67.3)*.55+band(t,70.94,72.23,73.82,76.31)*.67
 if a<.001:return
 for j,d in enumerate([2.7,6,11,18,28,42,59,77,94]):
  p=mean-back*d
  x,y=project(p)
  if x< -700 or x>1980:continue
  radius=1.95
  span=radius*F/depth(p)
  q=clamp(.19+span/680)
  if j%2==0:
   for h in [0,1]:
    arc=ring('Latitude '+str(h),width=.0065,N=74,start=h*pi+.22,extent=2.7)
    put('Scale arc '+str(j)+' '+str(h),arc,p,Q4,radius,'69BFC8',a*q*.59,.06,True)
  for side in (-1,1):
   mark=p+up*side*radius
   line('Measure %02d %d'%(j,side),mark,mark+up*side*max(.154,3*depth(p)/F),.72*depth(p)/F,'88D4D8',a*(.22+q*.65),.08,flat=True)
def tag(n,txt,x,y,col,alpha,p,scale=1.0,h=22,glow=0,fixed=None):
 if alpha<=.002:return
 w=fixed or tw(txt,h)+34;z=h+19
 xx,yy=project(p)
 dx,dy=x-xx,y-yy
 u=min(1.,max(abs(dx)/(w*.5*scale),abs(dy)/(z*.5*scale)))
 ell=min(1.,1/max(abs(dx)/(w*.5*scale),abs(dy)/(z*.5*scale),.001))
 if ell<1:
  inkline(n+' • leader',xx,yy,x-dx*ell,y-dy*ell,1.48,col,.76*alpha,.15)
 card(n+' • rim',x,y,w+3,z+3,9,'362F28',alpha*alpha,0,.969,scale)
 card(n+' • porcelain',x,y,w,z,7,mix(cream,col,.12+glow*.25),alpha,.04+glow*.2,.923,scale)
 label(n+' • lettering',txt,'label',x,y,h*scale,'16232A',clamp(alpha*2.1),0,.859)
 if alpha>.065:s.rects.append((s.f,n,x,y,w*scale,z*scale,alpha))
def captions(t,points):
 s.layer='04  /  Names • porcelain and leader lines'
 for i,k in enumerate(names):
  x,y=project(points[k])
  txt=k.upper();n='Tag | '+k;hi=0
  if t<11.8:
   if k=='cutter':continue
   xx,yy=plate3['Word | '+k]['coord']
   h=band(t,8.54,8.88,9.44,10.17)
   yy+=(y-plate3['Map pin | '+k]['coord'][1])*.34
   xx+=(x-plate3['Map pin | '+k]['coord'][0])*.36
   tag(n,txt,xx,yy,HUES[k],h,points[k],.92,21)
  elif t<16.87:
   if k not in ['speedboat','houseboat']:continue
   h=band(t,12.86,13.61,15.52,16.62)
   d=1 if k=='speedboat' else -1
   if k=='speedboat':xx,yy=x+188,y-83+51*ramp(t,13.62,15.22)
   else:xx,yy=x-182,y+72-20*ramp(t,13.62,15.22)
   tag(n,txt,xx,yy,HUES[k],h,points[k],1,23,.36)
  else:
   g=band(t,18.44,18.83,19.58,20.35)+band(t,25.68,26.6,27.51,28.56)*.74+band(t,29.58,30.98,32.54,33.75)*.85+band(t,102.52,103.21,103.48,103.87)+ramp(t,105.58,105.97)
   p=plate4['Word | '+k]['coord'];q=plate4['Map pin | '+k]['coord']
   xx,yy=p[0]+(x-q[0])*.40,p[1]+(y-q[1])*.34
   if k=='longship':xx-=9
   if k=='speedboat':xx+=15;yy-=9
   if k=='hovercraft':xx+=27
   if k=='cutter':xx+=10
   if 24<t<29:
    # Keep just the two nearly opposite examples while we pose the question.
    if k not in ('canoe','hovercraft'):g=0
    if k=='canoe':xx=x-133;yy=y-25
    else:xx=x+155;yy=y+24
   hi=pulse(t,18.95+.088*i,.46)+pulse(t,105.8,.67)*(k in ('houseboat','cutter'))
   tag(n,txt,xx,yy,HUES[k],g,points[k],1.+.043*hi,21.5,hi)
def vectors(t):
 if t<6.1:return
 s.layer='03  /  The 13 directions'
 root,h=origin(t);points={}
 wide=ramp(depth(O),8.2,54)
 off=band(t,33.42,35.55,97.79,100.72)
 side=ramp(t,33.1,35.0)*(1-ramp(t,100.04,101.34))
 hs=band(t,57.46,58.65,61.41,62.49)
 for i,k in enumerate(names):
  fast=k in ('speedboat','houseboat')
  lift=ramp(t,13.32+(0 if fast else .32+.038*i),15.47+(.27 if tips[k].z<0 else 0)+(.02*i if not fast else 0))
  p=flat[k].lerp(tips[k],lift);points[k]=p
  start=(6.1+i*.072) if k!='cutter' else 14.24
  g=ramp(t,start,start+.91)
  if g<.0001:continue
  a=clamp(4*g)*(1-.19*band(t,74.25,75.41,81.9,85.21))
  v=p-root
  end=root+v*g
  if t<9.3:end+=Z*.013*band(t,8.54,8.88,8.96,9.3)
  ray=(end-root).normalized()
  local=clamp(1-(end-root).length/7)
  pix=depth(end)/F
  c=HUES[k]
  brightness=1.-.44*band(t,74.08,75.95,98.7,101.36)-.21*band(t,82,85,98.7,101.36)
  emphasis=pulse(t,start+.85,.35)+pulse(t,19.14+.1*i,.43)+pulse(t,60.2+i*.043,.46)
  if k in ('canoe','hovercraft'):emphasis+=band(t,24.12,25.38,27.37,28.67)
  if k in ('cutter','houseboat'):emphasis+=.63*band(t,105.48,106.49,110,111)
  if 24<t<29 and k not in ('canoe','hovercraft'):brightness*=1-.58*band(t,24.1,25.38,27.37,28.67)
  c=tint(c,brightness*(1+.31*emphasis))
  radius=(.0094+.0008*emphasis)*(1-.12*side)
  radius=max(radius,pix*(1.60-.71*wide))
  headsize=max(.031,pix*(6.3-2.98*wide))*(1+.074*emphasis)
  psize=max(.026,pix*(5.34-3.32*wide))*(1+.17*emphasis)
  length=min(headsize*(2.91+.45*side),v.length*g*.4)
  cap=end-ray*(psize*.98);neck=cap-ray*length
  if g>.05:
   # One tapered bend only at the local origin, shown from the outside.
   bend=band(t,53.67,56.75,61.05,63.67)*.34+band(t,98.95,101.35,102.16,103.83)*.13
   if bend>.0002:
    b=min(bend*(1.+.05*depth(root)),(neck-root).length*.30);e=root+ray*b
    q=root-back*b*.65;m=root;prev=q
    for j in range(9):
     u=(j+1)/9;pos=q*(1-u)**3 + m*(3*u*(1-u)) + e*u**3
     line('Arc | '+k+' '+str(j),prev,pos,radius,c,a,.43);prev=pos
    base=e
   else:base=root
   line('Shaft | '+k,base,neck+ray*length*.02,radius,c,a,.42)
   line('Head | '+k,neck,cap,headsize,c,a,.46,'tip')
  sphere('Pin | '+k,end,psize,c,a,.62)
  sphere('Nucleus | '+k,end+s.B*psize*.88,psize*.42,mix(c,'FFFFFF',.6),a,.3,True)
  if 13.38<t<16.84 and k in ['speedboat','carrack','longship','cutter','trireme','houseboat']:
   gh=band(t,13.35,14.39,15.6,16.83)*.63
   line('Projection | '+k,O,flat[k],.0048,c,gh*.64,.08,flat=True)
   sphere('Foot | '+k,flat[k],.014,c,gh,.23)
   for j in range(6):
    line('Lift | '+k+str(j),flat[k].lerp(p,j/6),flat[k].lerp(p,(j+.38)/6),.0047,c,gh,.06,flat=True)
 captions(t,points)
 s.layer='05  /  Local and distant origins'
 # True distant point and the temporary local reading of the same bundle.
 first=band(t,6.1,6.87,33.35,35.48)
 if first>.001:
  sphere('Local | amber',O,.049,'FFB650',first,.95)
  sphere('Local | heart',O+s.B*.037,.026,'FFF1B6',first,1.,True)
  reticle('Local | orbit',O,16,'FFD993',first*.86,1.44)
 if 33.32<t<36.08:
  growth=ramp(t,33.39,35.37);n=O-back*(3.26*growth)
  line('Room | shared extent',O,n,.019,white,band(t,33.35,34,35.04,36.08),1.12)
 if t>41.14:
  a=band(t,42.16,44.58,98.43,99.72)
  if a>.01:
   radp=depth(FAR)/F
   sphere('Distant | hearth',FAR,radp*9.6,'FFBD68',a,1.64)
   sphere('Distant | center',FAR+s.B*radp*7,radp*6.,'FFF4C7',a,1.36,True)
   reticle('Distant | dial',FAR,18.+3*pulse(t,44.91,.73),ACC,a*.79,1.35)
 if h>.0005:
  a=clamp(h*9)
  z=depth(root)/F
  if t<103.93:
   line('Common run',FAR,root,z*1.48,white,(1-.75*hs)*a*(1-ramp(t,101.4,103.92)),.56)
  sphere('Local | glass',root,11.8*z,'FFB364',.49*a,.92,True)
  sphere('Local | second light',root+s.B*z*7,z*6.4,'FFF5CE',.86*a,1.34,True)
  reticle('Local | orbit II',root,18.4+2.6*hs,white,.8*a,1.53)
  reticle('Local | ghost',root,25.8,aqua,a*.39,1.)
  if hs>0:
   for j in range(14):line('Guide • %02d'%j,root-back*(.22+j*.41),root-back*(.47+j*.41),.0062,white,.68*hs,.22)
 # Name each origin at its own reveal. The fine hairline belongs to that point.
 if 44.51<t<46.98 or 50.92<t<53.71:
  ox,oy=project(FAR)
  u=(band(t,44.51,44.93,46.19,46.68)+band(t,51.23,51.58,53.15,53.69))*ramp(ox,60,106)
  label('Reading | distant origin','distant origin','script',ox+100,oy-116,42,cream,u,.13)
  inkline('Reading | distant leader',ox+62,oy-80,ox+9,oy-24,1.55,ACC,u,.15)
 if 56.91<t<61.28:
  ox,oy=project(root)
  u=band(t,56.91,57.97,60.43,61.28)
  label('Reading | local origin','local origin','script',ox-317,oy-135,43,cream,u,.13)
  inkline('Reading | local leader',ox-248,oy-102,ox-28,oy-18,1.64,ACC,u,.13)
 tickfield(t)
 if t>73.78:average(t,points)
 s.diag.append([s.f,round(t,4),*project(root),*project(mean),*project(FAR),*[round(p,3) for k in points for p in project(points[k])]])

def wires(t):
 if not 73.82<t<83.1:return
 # The last galleon crosses the meridian with the first utterance of boatness.
 for i,k in enumerate(wb.NAMES):
  x=640+(i-12)*162-(t-80.783)*405
  if x< -100 or x>1380:continue
  g=band(x,-64,122,1158,1344)
  if g<=.001:continue
  focus=exp(-((x-640)/135)**2)
  y=145-12*focus
  alpha=g*(.71+.29*focus)
  for role,(color,w) in wb.PALETTE.items():
   shape='Blueprint / '+k+' / '+role
   if shape not in forms:
    data=bpy.data.curves.new(shape,'CURVE');data.dimensions='3D';data.resolution_u=1;data.bevel_depth=w*.56;data.bevel_resolution=0;data.use_fill_caps=True
    data.materials.append(material())
    for v,ps in wb.paths(k):
     if v!=role:continue
     sp=data.splines.new('POLY');sp.points.add(len(ps)-1)
     sp.points.foreach_set('co',np.array([(*p,1) for p in ps],dtype='f4').ravel())
    forms[shape]=data
   col=mix(color,HUES[k],.34*focus if role!='gold' else 0)
   q=s.A@Q(Y,rad(8*(x-640)/700))
   put(shape,shape,screen(x,y,1.4),q,(.93+.11*focus)*1.4/F,col,alpha,.29,True)
def average(t,pts):
 s.layer='08  /  Mean • 13 boat vectors'
 g=ramp(t,73.94,75.98)
 if g<.0001:return
 h=1-ramp(t,99.9,101.19)
 if h<.001:return
 end=FAR.lerp(mean,g*depth(FAR)/((1-g)*depth(mean)+g*depth(FAR)))
 z=depth(end)/F;tip=end-back*min(98*g,.9*z)
 base=end-back*min(98*g*.74,36.0*z)
 line('Mean • shaft',FAR,base,4.32*z,white,h,1.54,flat=True)
 line('Mean • head',base,tip,14*z,'FFE9AC',h,1.33,'tip')
 sphere('Mean • light',end,5.4*z,'FFFFE7',h,1.14,True)
 if t<76.77:
  reticle('Average • arrival',mean,13+ramp(t,75.79,76.79)*30,ACC,band(t,75.8,75.98,76.05,76.77))
 s.layer='09  /  Thirteen wire portraits'
 wires(t)
 s.layer='10  /  Word study'
 b=band(t,80.535,80.81,99.31,100.56)
 if b<.001:return
 move=ramp(t,82.04,85.81);settle=ramp(t,91.57,94.69)
 x=640-326*move+32*settle;y=263-156*move+44*settle
 k=(.91+.09*ramp(t,80.56,80.96)+.046*pulse(t,80.93,.32))*(1+.066*pulse(t,96.02,.54))
 # One engraved keepsake. The suffix explanation grows below the label.
 card('Keystone • shadow',x,y+6,324,86,15,'0B1017',b*.70,0,.981,k)
 card('Keystone • amber edge',x,y,326,86,15,'FFC56D',b,.69,.965,k)
 card('Keystone • china',x,y,320,80,12,'FFF0C5',b,.1,.933,k)
 label('Name • boatness','boatness','roman',x,y-1,46*k,'172C34',clamp(4*b),0,.890)
 ex,ey=project(mean);x0=x+163*k+2;y0=y
 for i in range(14):
  a=V((x0,y0));d=V((ex,ey-15))
  pos=a.lerp(d,i/14);dest=a.lerp(d,(i+.50)/14)
  inkline('Pointer | '+str(i),pos.x,pos.y,dest.x,dest.y,1.8,white,b*.88*ramp(t,80.73+i*.021,80.96+i*.021),.26)
 # A second loop marks the one term kept for the later linguistic reveal.
 hold=band(t,95.9,96.19,96.35,97.18)
 if hold:
  grow=ramp(t,95.86,97.24)
  for j in [1,-1]:
   line('Hold | reflection '+str(j),screen(x-116-74*grow,y+j*(48+25*grow),1.),screen(x+116+74*grow,y+j*(48+25*grow),1.),.69/F,ACC,hold*.76,.65,flat=True)
 aside=band(t,83.36,84.44,86.0,86.67)
 if aside:
  label('Aside | coinage','a made-up word','script',x+3,y+93,41,'A1ECE0',aside,.11,turn=rad(4.7))
  g=ramp(t,84.06,84.84)
  inkline('Aside | pencil',x-80,y+134,x-80+150*g,y+134-14*g,1.9,aqua,aside*.83,.21)
 for j,(root,at) in enumerate([('kind',87.75),('dark',88.45),('boat',89.88)]):
  alpha=band(t,at-.18,at+.22,91.68+.062*j,92.38+.06*j)
  if alpha<.001:continue
  xx=323;yy=203+80*j+8*(1-ramp(t,at-.2,at+.29))
  hh=44
  left=tw(root,hh,'roman');right=tw('ness',32,'roman')
  label('Root | '+root,root,'roman',xx-left*.5-17,yy,hh,ACC if j==2 else 'F6EEDB',alpha,.23 if j==2 else 0)
  label('Ending | '+str(j),'ness','roman',xx+right*.5+16,yy+6,32,aqua,alpha,.26)
  sphere('Join | '+str(j),screen(xx,yy+5,.83),3.4*.83/F,white,alpha,.14,True)
  if j==2:
   gg=ramp(t,90.52,91.14)
   inkline('Root | trace',xx-left-19,yy+37,xx-left-19+(left+5)*gg,yy+33,2.6,ACC,alpha,.34)
 # Return to the tips without hiding the mean.
 close=band(t,94.05,94.71,98.63,99.36)
 if close:
  for j,k in enumerate(['longship','runabout','houseboat','speedboat','galleon']):
   p=pts[k];xx,yy=project(p)
   dx,dy=[(-1,-61),(-60,51),(18,53),(0,-53),(97,-15)][j]
   tag('Quiet | '+k,k.upper(),xx+dx,yy+dy,HUES[k],close*.72,p,1.,17)

