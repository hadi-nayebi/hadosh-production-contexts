"""v7 copy of assets-intake/computer/fleet.py (UPDF-99-U05-V7): unchanged generator + 2 specs (carrack, speedboat) so the wire set matches the boat arrows one to one (B055.md:418). Writes v7work/fleet/."""
"""Editable projected hull sections and superstructures, one transparent asset per boat."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,math
D=Path(__file__).parent;OUT=D/'fleet';OUT.mkdir(exist_ok=True)
specs=[('canoe',3.9,.58,'open'),('kayak',4.5,.55,'cockpit'),('coracle',1.5,1.18,'basket'),('catamaran',3.7,.38,'twin'),('houseboat',3.5,1.,'home'),('cutter',4.4,.83,'patrol'),('galleon',3.5,.94,'square'),('trireme',4.6,.69,'oars'),('yacht',3.9,.82,'sail'),('runabout',3.7,.88,'screen'),('longship',4.55,.68,'long'),('ferry',3.8,1.15,'ferry'),('racing shell',4.9,.31,'rowing'),('tugboat',2.65,1.,'tug'),('hovercraft',3.35,1.15,'fan'),('carrack',3.3,1.02,'carrack'),('speedboat',4.1,.66,'speed')]
def make(name,length,beam,kind):
 s=3;im=Image.new('RGBA',(210*s,105*s));dr=ImageDraw.Draw(im)
 def project(v):
  x,y,z=v;return ((105+32*x+13*y)*s,(74-5*x+11*y-30*z)*s)
 def wire(points,c=(140,195,194,255),w=.9):
  dr.line([project(v) for v in points],fill=c,width=max(1,round(w*s)),joint='curve')
 def shell(off,b):
  xs=np.linspace(-1,1,15)
  def v(x,ang):
   a=math.radians(ang);wide=(max(.01,1-abs(x)**(3.5 if kind in ('home','ferry','fan') else 2))**.6)
   return (length*x/2,off+b*wide*math.cos(a),.18+(.24 if kind in ('open','long','square') else .07)*abs(x)**3-.48*wide*math.sin(a))
  for x in xs[1:-1]:wire([v(x,q) for q in range(0,181,15)],(80,130,140,230),.75)
  for q in [0,35,75,105,145,180]:wire([v(x,q) for x in xs],(162,214,211,255) if q in (0,180) else (93,151,156,250))
  if kind in ('cockpit','screen','patrol','home','ferry','tug','fan'):
   for q in (-.35,0,.35):wire([(x*length*.48,off+b*q*(1-x*x),.20) for x in xs],(110,162,165,235))
 def box(x1,x2,y,z,h):
  for yy in (-y,y):
   wire([(x1,yy,z),(x1,yy,h),(x2,yy,h),(x2,yy,z)])
   for x in np.linspace(x1,x2,5):wire([(x,yy,z),(x,yy,h)],(103,158,163,255),.7)
  for x in (x1,x2):wire([(x,-y,h),(x,y,h)])
 if kind=='twin':
  shell(-.65,beam);shell(.65,beam)
  for x in (-1,0,1):wire([(x,-.65,.2),(x,.65,.2)])
 else:shell(0,beam)
 if kind in ('home','patrol','ferry','tug','fan','screen'):
  box(-length*.32,length*(.25 if kind in ('home','ferry') else .09),beam*.67,.21, .47 if kind=='screen' else .84)
  if kind in ('patrol','ferry','tug'):box(-.6,.04,.34,.84,1.22)
  if kind=='patrol':wire([(-.15,0,1.2),(-.15,0,1.8),(.16,0,1.5)])
  if kind=='tug':box(-.93,-.65,.19,.81,1.4)
  if kind=='fan':wire([(-.98,.46*math.cos(q),.74+.46*math.sin(q)) for q in np.linspace(0,2*math.pi,35)])
 if kind=='carrack':
  box(-length*.48,-length*.22,beam*.6,.21,.95);box(length*.3,length*.46,beam*.5,.21,.62)
 if kind=='speed':
  box(-length*.30,-length*.02,beam*.62,.21,.36);wire([(length*.02,-beam*.5,.36),(length*.12,-beam*.4,.52),(length*.12,beam*.4,.52),(length*.02,beam*.5,.36)])
 if kind in ('sail','square','twin','carrack'):
  for x,h in ([(-.7,1.55),(.35,1.85),(1.,1.23)] if kind in ('square','carrack') else [(0,1.95)]):
   wire([(x,0,.17),(x,0,h)])
   if kind in ('square','carrack'):
    for z in (.78,1.15):wire([(x,-.68,z+.25),(x,.68,z+.25),(x+.1,.54,z),(x+.1,-.54,z),(x,-.68,z+.25)])
   else:wire([(x,0,h),(-1.3,0,.45),(x,0,.45),(x,0,h),(1.25,0,.3)])
 if kind in ('oars','long','rowing','open'):
  for x in np.linspace(-length*.32,length*.32,8 if kind=='oars' else 4):
   wire([(x,-beam*.74,.16),(x,beam*.74,.16)])
   if kind in ('oars','rowing'):
    for sign in (-1,1):wire([(x,0,.25),(x+.3,sign*(beam+.5),-.1)])
 if kind=='long':wire([(length/2,0,.4),(length*.53,0,.85),(length*.49,0,.93)])
 if kind=='cockpit':wire([(.08+.39*math.cos(q),.23*math.sin(q),.25) for q in np.linspace(0,2*math.pi,25)])
 im.resize((210,105),Image.Resampling.LANCZOS).save(OUT/(name+'.png'))
for row in specs:make(*row)
