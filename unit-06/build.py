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
delta=local(0,-4.65,3.15)
H=O1+delta*3.45
axis=delta.normalized()
endq=(SIDE@Z).rotation_difference(axis)@SIDE
ivory='FFF0CE';cold='9FCBD6'
# Fixed side view makes translation and positive scaling directly comparable.
def camerat(t):
 a=1-(1-ramp(t,40.23,45.18))**2;g=ramp(t,65.14,71.69)
 
 distance=exp(lerp(log(D4),log(52.),a))
 x=640+310*a;y=360-158*a
 xo=lerp(640,950-F*L/52,a)
 u=(640-xo)/F
 theta=math.atan(u)+math.asin(clamp((x-xo)*distance/(L*F*math.sqrt(1+u*u))))
 q=T@Q(Y,-theta)
 target=M
 if g>0:
  # Both projections are derived from the same 3D house tip.
  q=SIDE.slerp(endq,g)
  x=lerp(950+(H-M).dot(SIDE@X)*F/52,640,g)
  y=lerp(202-(H-M).dot(SIDE@Y)*F/52,360,g)
  distance=exp(lerp(log(52),log(9.0),g))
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
  normal=normal.lerp((end-screen(*project(start),depth(end))).normalized(),ramp(t,67.32,71.66)).normalized()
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
# Each endpoint has a different reading on three axes. Center once per projection.
fields={'canoe':(-1.11,.19,-.72),'kayak':(-1.06,.38,-.69),'longship':(-.48,-.96,.22),'coracle':(-1.26,-.19,-.94),'runabout':(-.83,.66,-.66),'speedboat':(-.71,.83,-.74),'galleon':(.64,1.0,.66),'yacht':(.83,-.28,.93),'hovercraft':(.99,.09,-.38),'houseboat':(.20,-.91,1.12),'carrack':(.46,1.18,.76),'trireme':(-.23,1.11,.41),'cutter':(1.07,.53,-.07)}
def center(dic):
 avg=sum(dic.values(),V())/len(dic)
 return {k:p-avg for k,p in dic.items()}
purpose=center({k:local(x*.99+z*.24,y*.81-z*.17,z*.64) for k,(x,y,z) in fields.items()})
offsets={k:local(-x*.9,y*1.25-.53*z,z*1.14) for k,(x,y,z) in fields.items()}
offsets[HB]=delta
bias=sum(offsets.values(),V())/12
for k in offsets:
 if k!=HB:offsets[k]-=bias
def fleet(t):
 s.layer='01  /  Fleet • thirteen tips'
 front=1-ramp(t,40.4,45.1); alpha=1-ramp(t,65.35,67.3)
 if alpha<=.001:return {}
 positions={}
 for i,k in enumerate(d.names):
  # Keep every tip. The three changes come to rest in the spoken order.
  p=d.tips[k];v=T.inverted()@(p-M);v2=T.inverted()@purpose[k]
  for j,at in enumerate([21.67,23.52,25.31]):
   v[j]=lerp(v[j],v2[j],ramp(t,at+.009*i,at+1.37+.009*i))
  p=(M+T@v).lerp(M+offsets[k],ramp(t,41.02,44.64))
  positions[k]=project(p);pix=depth(p)/F
  a=1-.79*band(t,.54,1.57,11.26,13.55)-.75*band(t,30.6,32,40.1,42.6)
  if k==HB:a=1
  if k==CT:a=1-.8*band(t,30.6,32,40.1,42.6)
  emphasis=(band(t,.36 if k==HB else 1.36,1 if k==HB else 2.04,11.57,13.8) if k in (HB,CT) else 0)
  if k==HB:emphasis+=ramp(t,21.6,22.5)
  if k==CT:emphasis+=band(t,21.73,22.25,30.02,31.13)
  if k in ('canoe','kayak','carrack','galleon'):emphasis+=pulse(t,28.65
  if k in ('canoe','kayak') else 29.96,1.14)
  c=d.HUES[k]
  a*=alpha*(1-(.75 if k!=HB else .24)*(1-front))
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
 d.light('Distant | hearth',O1,9.71+2.4*pulse(t,54.35,.56),'FFB650','FFF1B6',alpha)
 if t<40.35:
  import meaning
  meaning.average(102.46,d.tips,O1,M)
 else:
  ray('Mean',O1,M,GOLD,5.6,8.1,alpha,0,.69)
  point('Boatness end',M,GOLD,6.4+2.6*pulse(t,45.87,.71),alpha*(1-front))
 return positions
def measures(t):
 if t<2.1 or t>41.9:return
 s.layer='03  /  Three measurements'
 for j,(old,new,others) in enumerate([('size','price',['length','crew','mass']),('history','capacity',['range','draft','width']),('speed','time aboard',['weight','depth','fuel'])]):
  x=330+310*j;at=[2.89,3.55,4.58][j];stop=[22.45,24.21,26.53][j]
  a=band(t,at-.6,at-.04,40.65,41.8)*(1-.58*band(t,6.78,7.8,11.5,13.1))*(1-.55*band(t,31,32,40,41.1))
  if a<.001:continue
  spring=pulse(t,at,.55)+pulse(t,stop,.52)+pulse(t,16.23,.9)*.6
  card('Window '+str(j),x,78,256,64,11,'12333F',a*.85)
  for dy in [-30,30]:inkline('Brass index %d %d'%(j,dy),x-114,78+dy,x+114,78+dy,1.6,GOLD,a*(.48+.48*spring))
  for sign in [-1,1]:
   face('Stud %d %d'%(j,sign),'ball',x+sign*114,78,3,GOLD,a,.4)
  travel=3*ramp(t,19.28+j*.12,21.29+j*.21)+ramp(t,stop-.52,stop+.05)
  for i,w in enumerate([old,*others,new]):
   diff=i-travel;op=a*(1-ramp(abs(diff),.07,.54))
   if op>.001:label('Choice %d %d'%(j,i),w,'roman',x,78+diff*34,25 if len(w)<9 else 23,mix(ivory,GOLD,clamp(spring)),op,.09)
def compare(t,p):
 s.layer='04  /  The pair'
 if t<14:
  for k,x,tx,c,at,hi,side in [(HB,259,343,MINT,.47,8.61,-1),(CT,1020,975,BLUE,1.49,10.15,1)]:
   a=band(t,at-.25,at+.42,11.24,13.19)
   px,py=p[k]
   note('ID '+k,k,tx,563,px+side*11,py+6,32,c,a,side)
   v=band(t,at+.1,at+1.35,11.12,12.5)
   m.vessel(k,x,369,251,v*(.61+.39*pulse(t,hi,1.13)),.28-.052*(t-at),pulse(t,hi,1.1))
   label('Role '+k,'a home' if k==HB else 'patrol','script',x,481,36,GOLD,band(t,hi-.51,hi+.14,11.08,11.92))
 if 13.3<t<18.8:
  # Three finite guide axes in the local projection, without arrowheads.
  for j,(dx,dy) in enumerate([(314,38),(205,-139),(0,-211)]):
   a=band(t,13.46+j*.31,14.58+j*.31,17.44,18.56)
   for i in range(-10,10):
    x=640+i*dx/10;y=360+i*dy/10
    inkline('Axis %d %d'%(j,i),x,y,x+dx*.063,y+dy*.063,1.55,'ABCFCE',a*.48)
 if 21.5<t<31.4:
  a=band(t,21.59,22.4,30.15,31.16)
  x,y=p[CT]
  note('Patrol tip',CT,1070,lerp(473,321,ramp(t,23.56,24.88)),x+9,y,27,BLUE,a)
 if 21.4<t<42:
  x,y=p[HB]
  note('Live aboard',HB,1000,lerp(635,558,ramp(t,23.6,25.3)),x+11,y,29,MINT,band(t,21.66,22.33,40.2,41.25))
  a=band(t,30.53,32.28,35.41,36.7)
  m.vessel('liner',221,364,287,a,0)
  label('Voyage','cruise ship','roman',221,478,29,BLUE,a)
  a=band(t,35.1,36.89,40.1,41.13)
  m.vessel(HB,1040,360,259,a,.21-.055*(t-35),pulse(t,38.9,1.44))
  label('Homecoming','home','script',1023,478,40,GOLD,band(t,38.14,38.94,40.17,40.9))
def step(t):
 if not 43.1<t<67.7:return
 s.layer='05  /  A step from the mean'
 a=band(t,44.3,45.26,65.04,66.64)
 x,y=project(M);u,v=project(M+delta);ox,oy=project(O1)
 label('Boatness','boatness','roman',x,y-79,34,GOLD,a,.17)
 inkline('To mean',x,y-49,x,y-10,1.7,GOLD,a)
 b=band(t,44.53,45.32,64.88,65.74)
 label('Destination','houseboat','roman',1055,403,31,MINT,b)
 inkline('Houseboat tip',u,v+12,u,373,1.6,MINT,b)
 m.vessel(HB,1055,532,212,band(t,44.15,45.13,65.05,66.02),.14*sin(t*.45),pulse(t,61.62,1.0))
 a=band(t,46.32,46.73,65.21,66.42)
 progress=ramp(t,46.36,47.97)
 if a>.001:
  ray('Step • original',M,M+delta*progress,ivory,4.6,9.4,a,5,.63)
  point('Joint',M,GOLD,7,a)
  for j in range(3):
   # Short perpendicular alignment marks distinguish this from a full ray.
   pos=M+delta*(.39+.066*j);perp=local(0,3.15,4.65).normalized()*.255
   line('Registration %d'%j,pos-perp,pos+perp,.041,MINT,a*ramp(progress,.48,.82),.3,flat=True)
  if t<65:
   d.sheen('short step',M,M+delta*.86,.11,'FFFCBC',1.34*ramp(t,60.08,61.94)-.16,.21,.7*band(t,60,60.54,61.6,62.1))
 if t>50:
  b=band(t,52.6,53.91,57.11,58.29)
  label('Common origin','common origin','roman',ox+15,oy-76,26,ivory,b,.14)
  inkline('Source',ox,oy-48,ox,oy-15,1.65,GOLD,b)
def copy_and_homes(t):
 if t<51.64:return
 s.layer='06  /  Translate then extend'
 progress=ramp(t,52.34,54.41);scale=1+2.45*ramp(t,56.47,58.93)
 start=M.lerp(O1,progress);end=start+delta*scale
 b=ramp(t,51.69,52.33)
 h=ramp(t,65.15,71.69)
 reach=ramp(t,56.47,58.93)
 w=4.6+1.46*reach
 ray('House mean',start,end,GOLD,w,9.4,b,0,.62)
 point('Travel pin',start,GOLD,5.5,b*(1-ramp(t,54.3,54.58)))
 for j in range(3):
  pos=start+delta*(.39+.066*j);perp=local(0,3.15,4.65).normalized()*.255
  line('Traveller %d'%j,pos-perp,pos+perp,.042,MINT,b*(1-ramp(t,56.39,57.07)),.31,flat=True)
 if t<65:
  d.sheen('long direction',O1,H,.151,'FFFAAB',1.37*ramp(t,61.9,63.37)-.15,.19,.79*band(t,61.86,62.28,63.19,63.48))
 a=band(t,62.81,63.4,65.35,66.36)
 x,y=project(H)
 label('House','house','roman',x+168,y,40,GOLD,a,.23)
 inkline('Long label',x+40,y,x+85,y,1.65,GOLD,a)
 s.layer='07  /  Homes'
 if t<58.24:return
 strength=ramp(t,58.35,59.25)
 # The group exists in 3D before the camera moves. The central vector is the
 # arithmetic mean, and is never replaced with the source of a new set of rays.
 placements=[(-381,-142),(-216,-196),(-35,-167),(129,-184),(324,-151),(420,1),(335,153),(182,198),(16,165),(-167,184),(-346,145),(-429,-1)]
 offsets=center({i:endq@V((dx*9/F,-dy*9/F,.34*sin(i*4.3))) for i,(dx,dy) in enumerate(placements)})
 inks=['81E2C1','93DDE6','F6BAD2','F1DB8C','98BFFF','FFBB85','FFA78A','8CD7FF','FF9FAD','78E1CC','FFCE8E','D4B5F9']
 for i,off in offsets.items():
  tip=H+off;clr=inks[i]
  radius=1.28+3.94*h
  ray('House %02d'%i,O1,tip,clr,1.35+1.18*h,2.44+h*3.42,strength*(.24+.50*h),radius,.15)
  point('Home pin %02d'%i,tip,clr,radius,strength*(.46+.54*h))
  a=ramp(t,67.12+.051*i,68.64+.049*i)
  if a>.001:
   # Put each miniature beyond its pin in the local tangent plane.
   dx,dy=placements[i];size=.00736
   pos=tip+endq@V(((.48 if dx>0 else -.48) if abs(dx)>340 else dx*.00068,.23 if dy<-80 else -.69 if dy>80 else -.21,.04))
   m.home(i,pos,endq@Q(X,.18)@Q(Y,-.47+.11*sin(i*31)),size,a,clr)
 point('House mean point',H,GOLD,6.1+3.06*pulse(t,72.72,.67),strength)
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
sc.frame_set(1)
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
