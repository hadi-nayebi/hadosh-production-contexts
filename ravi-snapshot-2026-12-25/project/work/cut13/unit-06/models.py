"""Small native curve models in the workshop's four inks."""
import stage as s, wires7 as fleet, wireboats as boats
from stage import *
from functools import lru_cache
MINT='78E1CC';BLUE='91D7F3';GOLD='FFCD75'
def ship():
 out=[]
 def seg(k,*p):out.append((k,[(x,y,0) for x,y in p]))
 seg('rim',(-121,-18),(121,-18),(96,-45),(79,-49),(-108,-49),(-121,-18))
 seg('gold',(-115,-35),(104,-35))
 for i in range(3):
  x=-105+i*7;y=-18+i*12;w=211-i*13
  seg('line',(x,y),(x+3,y+12),(x+w-3,y+12),(x+w,y))
  for j in range(x+7,x+w-6,10):seg('gold',(j,y+6),(j+4,y+6))
 seg('rim',(-91,18),(92,18),(80,29),(-68,29),(-91,18))
 for i in [-55,-21]:
  seg('line',(i,29),(i-6,50),(i+12,50),(i+20,29))
  seg('gold',(i-4,45),(i+13,45))
 seg('line',(43,29),(43,49),(76,29));seg('rim',(31,41),(55,41))
 for i in range(-103,96,13):seg('line',(i,-26),(i+3,-26))
 return out

def building(i):
 # All façades have real depth. Roof and windows are independently recolorable.
 out=[]
 def stroke(k,*xyz):out.append((k,xyz))
 w=[30,25,33,19,28,24,32,29,18,31,26,28,23][i];d=19
 floors=[1,2,1,3,1,2,1,1,3,1,2,1,2][i];h=18*floors+9
 def rect(k,x,y,W,H,z=d):stroke(k,(x,y,z),(x+W,y,z),(x+W,y+H,z),(x,y+H,z),(x,y,z))
 rect('rim',-w,0,2*w,h)
 stroke('line',(w,0,d),(w,0,-d),(w,h,-d),(w,h,d))
 for f in range(floors):
  y=7+18*f
  for xx in (-w*.58,w*.58):
   rect('gold',xx-3.8,y,7.6,10)
   stroke('detail',(xx,y,d),(xx,y+10,d))
  if f:rect('line',-3.5,y,7,10)
 rect('gold',-4.5,0,9,15)
 if i in [3,5,8,12]:
  stroke('rim',(-w,h,d),(-w,h,-d),(w,h,-d))
  for f in range(1,floors):stroke('line',(-w,f*18+3,d),(w,f*18+3,d),(w,f*18+3,-d))
 else:
  rh=[19,14,20,12,28,13,17][i%7]
  for z in (d,-d):stroke('rim' if z==d else 'line',(-w-4,h-1,z),(0,h+rh,z),(w+4,h-1,z))
  for x,y in [(0,h+rh),(w+4,h-1),(-w-4,h-1)]:stroke('rim',(x,y,d),(x,y,-d))
  for u in [.25,.5,.75]:
   stroke('detail',(u*w,h+rh*(1-u),d),(u*w,h+rh*(1-u),-d))
  if i%3!=0:stroke('gold',(-w*.7,h+rh*.39,0),(-w*.7,h+rh+4,0),(-w*.7+7,h+rh+4,0),(-w*.7+7,h+rh*.62,0))
 if i in (0,4,9):
  for y in (4,9,14,19,24):stroke('detail',(w,y,d),(w,y,-d))
 return out

@lru_cache(None)
def model(name,role,w):
 k='Contour | '+str(name)+' | '+role+' '+str(w)
 paths=ship() if name=='liner' else building(name)
 data=bpy.data.curves.new(k,'CURVE');data.dimensions='3D';data.resolution_u=1
 data.bevel_depth=w/2;data.bevel_resolution=0;data.use_fill_caps=True;data.materials.append(material())
 for ink,points in paths:
  if ink!=role:continue
  poly=data.splines.new('POLY');poly.points.add(len(points)-1)
  poly.points.foreach_set('co',np.array([(*v,1.) for v in points],dtype='f4').ravel())
 s.forms[k]=data
 return k

def vessel(name,x,y,width,a,turn,hot=0):
 if a<.001:return
 scale=width/242 if name=='liner' else width/np.ptp(np.array([p[0] for k,path in boats.paths(name) for p in path]))
 for role,(c,w,delay) in fleet.INK.items():
  shape=model(name,role,w/1.17) if name=='liner' else fleet._portrait(name,role,w,1.22)
  if role=='rim':c=MINT if name=='houseboat' else BLUE
  if role=='gold':c=mix(c,'FFFFCA',hot)
  put(name+' | '+role,shape,screen(x,y,1.4),s.A@fleet._pose(x,y)@Q(Y,turn),scale*1.4/F,c,a,.21+(.56*hot if role=='gold' else 0),True)
def home(i,p,rotation,k,a,c):
 if a<.001:return
 for role,w,clr in [('detail',1.08,'4592A2'),('line',1.52,'78C4C8'),('rim',1.96,c),('gold',1.71,'FFD997')]:
  put('Home %02d | '%i+role,model(i,role,w),p,rotation,k,clr,a,.36 if role=='gold' else .16,True)
