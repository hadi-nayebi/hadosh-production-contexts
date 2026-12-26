"""One appearance per print inside the CRT. All cues use true local seconds at 30 fps."""
import stage as s
from stage import *
HUES={'canoe':'81E2C1','kayak':'93DDE6','longship':'F6BAD2','coracle':'F1DB8C','runabout':'98BFFF','speedboat':'FFBB85','galleon':'FFA78A','yacht':'8CD7FF','hovercraft':'FF9FAD','houseboat':'78E1CC','cutter':'91D7F3','carrack':'FFCE8E','trireme':'D4B5F9'}
names=list(HUES)
def vector(p,n):return V(p['Map pin | '+n]['pos'])-V(p['Vector | '+n]['pos'])
tips={k:vector(plate4,k) for k in names}
flat={k:vector(plate3,k) if k!='cutter' else V((*tips[k][:2],-.005)) for k in names}
mean=sum(tips.values(),O.copy())/len(tips)
K=.775
align=360.-plate3['Vector | yacht']['coord'][1]
def fit(plate,k,q,d,p,off):
 # Hold the geometry's depth while matching the two registered photographs.
 px,py=plate['Map pin | '+k]['coord']
 z=p.dot(q@Z)
 return (q@Z)*z+((q@X)*(px-640)+(q@Y)*(360.-py-off))*((d-K*z)/F)
def pinfit(k):return fit(plate4,k,Q4,D4,tips[k],0)
first={k:fit(plate3,k,Q3,D3,flat[k],align) if k!='cutter' else flat[k].copy() for k in names}
def shot(t):
 cam['halo']=1-ramp(t,.25,.92);cam.keyframe_insert('["halo"]',frame=s.f)
 if t<=8.9:
  d0=(E1-E0).length/S; speed=exitcam['exit_step']*30/S
  span=3*(d0-D3/K)/speed
  d=D3/K+(d0-D3/K)*max(0,1-t/span)**3
  camera((Q3@Z)*d,Q3,ramp(t,.42,2.04))
  return
 # Hold a single plane for both vertical movements and the matching speed print.
 settle=ramp(t,9.53,11.55)
 # Stay square while the second negative is on screen. The one turn
 # after the comparison separates the depth axis from the vertical.
 oblique=band(t,23.62,26.37,27.92,32.8)
 d=keys(t,(8.9,D3/K),(9.53,D3/K),(11.55,D4/K),(23.62,D4/K),(26.37,6.76),(27.92,6.76),(32.8,D4))
 from direction import mean as center,Q5
 # Complete the initial move looking precisely down the arithmetic mean.
 u=ramp(t,27.92,32.8)
 q=Q3.slerp(Q4,settle) if t<=27.92 else Q4.slerp(Q5,u)
 q=Q(Z,rad(22.4*oblique))@q@Q(X,rad(-16*oblique))
 camera(center*u+(q@Z)*d,q,1)
def boxes(key,rects):
 v=[];fs=[]
 for x0,y0,x1,y1 in rects:
  j=len(v);v.extend([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)]);fs.append((j,j+1,j+2,j+3))
 mesh(key,v,fs)
def outline(x0,y0,x1,y1,r):
 return [(x0,y0,x1,y0+r),(x0,y1-r,x1,y1),(x0,y0+r,x0+r,y1-r),(x1-r,y0+r,x1,y1-r)]
def gate():
 # Film stock is an open mesh. The field behind it shows through the punched rails.
 if 'Rail acetate' in forms:return
 stock=[(-532,279,532,291),(-532,-291,532,-279)]
 lip=[];glint=[]
 for x in (-514,514):
  stock.extend([(x-18,-279,x-7,279),(x+7,-279,x+18,279)])
  last=-279
  for j in range(-8,9):
   y=j*32;stock.append((x-7,last,x+7,y-7));last=y+7
   lip.extend(outline(x-8.5,y-8.5,x+8.5,y+8.5,1.5))
   glint.append((x-7,y-8.5,x+7,y-7))
  stock.append((x-7,last,x+7,279))
 boxes('Rail acetate',stock)
 boxes('Rail cuts',lip)
 boxes('Rail edge',glint)
 boxes('Rail copper',outline(-532,-291,532,291,1.85))
 boxes('Rail rebate',outline(-497.6,-280.6,497.6,280.6,1.6))
def strip(name,idx,x,y,a,ratio,z,trim=1.):
 if a<.001 or ratio<.0008:return
 gate()
 photo(name,idx,x,y,K*ratio,a,z)
 for j,(kind,col,h) in enumerate((('acetate','42362E',1),('cuts','A88B62',1),('edge','DAB780',1),('copper','C6A275',.78),('rebate','99754C',.78))):
  face(name+' / '+kind,'Rail '+kind,x,y,ratio,col,h*trim*a,.02,z*(.99-.005*j))
# Original print coordinates of the lower edge of each existing label.
# The pairs compare size at equal history, history at equal size, and
# speed at nearly equal size and history. The yacht carries both comparisons.
PRINT_LABELS={
 'runabout':(266,489,155),'yacht':(1040,358,121),'galleon':(1008,291,141),
 'speedboat':(809,146,143),'cutter':(827,520,127)}
def contrast_cues(t):
 size=band(t,20.44,20.79,21.15,21.58)
 history=band(t,21.03,21.36,21.87,22.23)
 speed=band(t,21.73,22.07,22.64,23.15)
 return {'runabout':size,'yacht':min(1.,size+history),'galleon':history,
         'speedboat':speed,'cutter':speed}
def frames(t):
 s.layer='01  /  Memory · two film negatives'
 if t<10.6:
  g=ramp(t,.245,2.10)
  retreat=ramp(t,9.26,10.45)
  size=(.024+.976*g)*(1-.27*retreat)
  x=640;y=360+align*K*size+97*retreat
  a=ramp(t,.28,.735)*(1-ramp(t,9.08,10.12))**1.68*(1-.16*ramp(t,6.11,7.4))
  strip('Memory 01 • the tray',33,x,y,a,size,43,ramp(t,.49,.96))
  if t<.90:
   lr=1-ramp(t,.29,.805)
   r0=(.0105/S)*F/((E1-E0).length/S)
   r=r0+17*(1-exp(-1.85*t))
   sphere('Amber • CRT phosphor',O,r*depth(O)/F,'FFD09F',lr,1.28,True)
  for j,(window,targets) in enumerate([
    ((4.12,4.42,5.12,5.45),[(1025,357,96,52)]),
    ((5.12,5.41,6.13,6.54),[(640,151,120,49),(641,600,161,50)])]):
   h=band(t,*window)
   if h<.001:continue
   for i,(xx,yy,w,b) in enumerate(targets):
    x0=x+K*(xx-640);y0=y+K*(yy-360)
    inkline('Print accent '+str(j)+str(i),x0-w*K*.43,y0+b*K*.49,x0+w*K*.43,y0+b*K*.49,4.5,'D46E1E',h,.05)
 if 17.90<t<23.50:
  strip('Memory 02 • speed',40,640,360,.985*band(t,17.90,18.50,22.60,23.50),1.,16)
  # Keep the actual print intact. The registered live pins take the emphasis,
  # with a matching underline below the named vessel in the same photograph.
  for k,h in contrast_cues(t).items():
   if h<.001:continue
   xx,yy,w=PRINT_LABELS[k]
   x=640+K*(xx-640);y=360+K*(yy-360)+3.4
   inkline('Print example '+k,x-K*w*.41,y,x+K*w*.41,y,4.2,HUES[k],h,.19)
def grille(t):
 s.layer='02  /  Reference planes and coordinates'
 # The diagram's origin slides to the projected mean when the viewer
 # returns to the front. Let every ruler travel with that same point.
 origin=mean*ramp(t,27.92,32.8)
 a=band(t,10.05,11.55,17.65,18.03)+band(t,23.13,24.42,27.25,29.12)
 if a>.001:
  for j in range(-6,7):
   for axis,k in [(X,'X'),(Y,'Y')]:
    if j==0 and t>20:continue
    p=origin+(X+Y-axis)*(.238*j)
    line('Datum '+k+str(j),p-axis*1.55,p+axis*1.55,.0041 if j else .0054,'62B6B6',(.235 if j else .34)*a*(1-.47*abs(j)/6),.04,flat=True)
 for i,(k,u,c,dist,tx,ty) in enumerate([('size',X,'97EBE1',2.02,1116,400),('history',Y,'B1D3FF',2.0,801,140),('speed',Z,'FFD592',1.41,640,53)]):
  # Reconstruct the three rulers when the paper releases. Keep a
  # fine trace of each until the voice has finished "all three".
  at=(23.34,23.68,23.51)[i]
  h=.65*pulse(t,at+.62,.67)
  v=band(t,at,at+.78,30.88,32.33)*(1-.47*ramp(t,27.32,28.61))
  g=ramp(t,at,at+.81)
  if i==2:
   v=max(v,band(t,12.04,12.33,17.62,17.98))
   if t<18:g=ramp(t,12.08,12.99)
   h+=pulse(t,12.77,.64)
  if v<.001: continue
  # Axes are rulers, with a quiet negative side. Reveal the dashes
  # in order without stretching them or putting vessel heads on them.
  # Omit the central grid lines when an axis occupies the same space.
  for sign,weight in ((1.,.95),(-1.,.57)):
   count=(18,10,13)[i]
   extent=dist*(1. if sign>0 else .86)
   step=extent/count
   for j in range(count):
    lo=(j+.28)*step;hi=min((j+.90)*step,g*extent)
    if hi<=lo:break
    start=origin+u*(sign*lo);finish=origin+u*(sign*hi)
    line('Axis '+k+(' + ' if sign>0 else ' − ')+str(j),start,finish,
         (.895+.125*h)*depth(start)/F,c,v*weight,.07,flat=True)
  lx,ly=project(origin+u*dist)
  if i==0:tx,ty=lx+67,ly-5
  if i==2:ty=94 if t<18 else 53
  if i==1:
   # Label the near end of the axis, clear of the adjacent orange vectors.
   ax,ay=project(origin-u*dist*.86)
   tx,ty=ax-62,ay+40
  opacity=v*ramp(g,.65,.96)*(1-ramp(t,27.51,28.62))
  hh=31.5+2*h
  label('Axis word '+k,k,'script',tx,ty,hh,c,opacity,.11)
  if opacity>.06:s.rects.append((s.f,'axis '+k,tx,ty,tw(k,hh,'script'),hh,opacity))

def plate_tag(k,p,dx,dy,a):
 if a<=.001:return
 n='Tag | '+k;xx,yy=project(p);x,y=xx+dx,yy+dy
 h=23.5;w=tw(k.upper(),h)+32;b=h+18
 ell=1/max(abs(dx)/(w*.5),abs(dy)/(b*.5),1.)
 inkline(n+' • leader',xx,yy,x-dx*ell,y-dy*ell,1.65,HUES[k],.78*a,.13)
 card(n+' • porcelain',x,y,w,b,7,mix('FFF0CA',HUES[k],.17),a,.03,.923)
 label(n+' • lettering',k.upper(),'label',x,y,h,'142533',1-(1-a)**2,0,.86)
 if a>.065:s.rects.append((s.f,n,x,y,w,b,a))
def vectors(t):
 if t<6.11:return
 s.layer='03  /  The 13 directions'
 d=ramp(t,8.9,9.97)
 # Lift independent of the incoming paper. Later release the axis and all labels.
 lift=band(t,8.9,9.6,9.6,11.35)
 root=Z*(.16*lift)
 # Settle into exactly the same perspective as the continuously held front view.
 # At every point the rear end projects through the visible amber contact.
 settle=ramp(t,27.92,32.8)
 from direction import LENGTH, mean as center
 rear=root+center*settle-s.B*(LENGTH*settle)
 allpins={}
 examples=contrast_cues(t)
 for i,k in enumerate(names):
  fast=k in ('speedboat','houseboat')
  if tips[k].z>0:
   g=ramp(t,14.52+(0 if fast else .08+i*.018),15.66+(0 if fast else .08+i*.019))
  else:
   g=ramp(t,16.12+(0 if fast else .08+i*.007),16.97+(0 if fast else .12+i*.025))
  base=first[k].lerp(flat[k],d)
  p=base.lerp(pinfit(k).lerp(tips[k],ramp(t,23.62,26.37)),g)+root
  allpins[k]=p
  a=ramp(t,6.15+.042*i,6.91+.042*i)
  if k=='cutter':a=ramp(t,16.24,17.05)
  if a<.001:continue
  # Screen-aligned heads remain legible as a lifting shaft foreshortens.
  offset=p-screen(*(project(root) if t<25 else (640,360)),depth(p))
  ray=offset.normalized()
  emph=0
  if fast:emph=band(t,13.42,14.31,19.96,20.50)
  if k=='speedboat':emph+=.6*pulse(t,15.51,.67)
  if k=='houseboat':emph+=.6*pulse(t,17.04,.69)
  emph+=pulse(t,19.71,.52) * (.78 if fast else .09)
  emph+=1.55*examples.get(k,0.)
  fam=band(t,24.93,25.76,26.07,27.45)
  contrast=(.47+.53*ramp(t,8.99,10.52))
  if not fast:contrast*=1-.40*band(t,13.83,14.55,18.82,20.61)
  c=tint(HUES[k],contrast*(1+.34*emph+.14*fam))
  pix=depth(p)/F;sz=1+.11*emph
  radius=max(.0094,pix*1.60)*sz
  head=max(.031,pix*6.3)*(1+.074*emph)
  psize=max(.026,pix*5.34)*(1+.17*emph)
  length=min(head*2.91,max(.0001,offset.length-psize*.99)*.85)
  head=min(head,length*.45)
  cap=p-ray*(psize*(.98-.04*settle));neck=cap-ray*length
  line('Shaft | '+k,rear,neck+ray*length*.02,radius,c,a,.41)
  line('Head | '+k,neck,cap,head,c,a,.46,'tip')
  sphere('Pin | '+k,p,psize,c,a,.62)
  sphere('Nucleus | '+k,p+s.B*psize*.88,psize*.42,mix(c,'FFFFFF',.6),a,.30,True)
  if 14.5<t<18.05 and fast:
   h=band(t,14.49 if k=='speedboat' else 16.10,14.89 if k=='speedboat' else 16.52,17.64,18.05)
   line('Projection | '+k,O,flat[k],.0044,c,h*.70,.08,flat=True)
   sphere('Foot | '+k,flat[k],.015,c,h*.88,.24)
   line('Lift | '+k,flat[k],p,.004,c,h*.58,.08,flat=True)
 s.layer='04  /  Names • porcelain and leader lines'
 for k in ['speedboat','houseboat']:
  a=band(t,13.31 if k=='speedboat' else 15.51,13.86 if k=='speedboat' else 16.08,17.65,17.97)
  if k=='speedboat':plate_tag(k,allpins[k],169,-177+87*ramp(t,14.52,15.66),a)
  else:plate_tag(k,allpins[k],-203,84,a)
 s.layer='05  /  Local and distant origins'
 a=ramp(t,6.12,6.74)
 x,y=project(rear)
 r=lerp(.049*F/depth(root),9.71,settle)
 sphere('Distant | hearth',screen(x,y,.81),r*.81/F,'FFB650',a,.91)
 sphere('Distant | hearth | heart',screen(x,y,.80),r*.52*.81/F,'FFF1B6',a,.85,True)
 s.diag.append([s.f,t,*project(root),*project(mean),*project(O),*[round(x,3) for k in names for x in project(allpins[k])]])

