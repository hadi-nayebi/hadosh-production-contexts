"""One live map, with explicit translation observations and shared unknowns."""
from lectern09 import *
SOURCE='07 • Parallel text'
TRAIN='08 • Training'
details=B.spec(str(S),'examples')

def page():
 # A low row of the original source signs leaves the map intact.
 h=sheet('Translation • leaf',SOURCE,640,625)
 g=SOURCE
 env=fade(34.43,35.14,39.65,40.35)
 stroke('Source rule',g,h,[(-481,40,0),(481,40,0)],(.08,.24,.28,1),1.15,env,(34.44,36.94))
 sources=details['sources']
 for i,(name,on) in enumerate(sources):
  x,y=(-429+227*i,0)
  win=fade(on-.24,on,39.43,40.06)
  word=caption('Source • '+name,g,h,name,(x+112,y,4),42,pale,win)
  end=sources[i+1][1] if i+1<len(sources) else 38.44
  gain(word,[(on-.2,.9),(on,1.16),(end-.22,1.1),(end,.78)])
  if i==0:
   for side in (-1,1):
    points=[(x,y-11,4),(x,y+11,4),(x+side*16,y+14,4),(x+side*16,y-8,4),(x,y-11,4)]
    stroke('Book leaf',g,h,points,paper,1.55,win)
  elif i==1:
   caption('Section mark',g,h,'§',(x,y,4),37,paper,win)
  elif i==2:
   plate('Browser rim',g,h,(x,y,4),36,26,4,teal,win,1.55)
   stroke('Browser bar',g,h,[(x-17,y+5,5),(x+17,y+5,5)],teal,1.15,win)
  else:
   for j in (-1,1):
    plate('Subtitle',g,h,(x,y+5*j,4),23+4*j,3.2,1,chalk,win)
   for side in (-1,1):
    stroke('Film gate',g,h,[(x+side*12,y+13,4),(x+side*18,y+13,4),
           (x+side*18,y-13,4),(x+side*12,y-13,4)],teal,1.55,win)
 return h

# Use the inverse performance clock so every shot follows the voice at any speed.
import clock09
timing=clock09.curve(clock09.points())
def T(seconds):
 lo,hi=0.,89.967
 for _ in range(23):
  mid=(lo+hi)/2
  if timing(mid*30+1)<seconds*30+1:lo=mid
  else:hi=mid
 return (lo+hi)/2
def VEL(t):return (timing(t*30+1)-1)/30
def envelope(a,b,c,d,w=1.):return fade(*map(T,(a,b,c,d)),w)
def curve_rig(n,ends,a,b,live,g,c,w,env,sign=1,cap=1.):
 # Cubic handles are native Blender control points. Endpoint motion is
 # evaluated by the same function that keys the two shared arrow profiles.
 data=bpy.data.curves.new(n,'CURVE');data.dimensions='3D';data.bevel_depth=w;data.bevel_resolution=2;data.resolution_u=20
 data.materials.append(ink)
 spl=data.splines.new('BEZIER');spl.bezier_points.add(1)
 for p in spl.bezier_points:p.handle_left_type=p.handle_right_type='FREE'
 curve=obj(n,data,g,map0);curve.color=c;exposed(curve,env)
 keys(data,'bevel_factor_end',[(T(a+.09),.0001),(T(a+.59),1.)])
 def controls(t):
  p,q=ends(t)
  sec=VEL(t);d=(p-q).length
  m=norm(p+q);v=norm(p.cross(q))
  # A loose arch becomes taut as the pair draws closer. Keep both
  # handles out of the sphere, and a small crest even at convergence.
  bend=(1-ramp(sec,a+.36,a+(b-a)*.79))
  n=m*d*(.095+.145*bend)*cap+v*(sign*d*(.103+.138*bend))
  return p,p.lerp(q,.29)+n,p.lerp(q,.71)+n,q
 for f in range(frame(T(a)),frame(T(b)) + 6,3):
  t=(f-1)/30;p,r,s,q=controls(t)
  for pt,x,h,handle in [(spl.bezier_points[0],p,r,'handle_right'),(spl.bezier_points[1],q,s,'handle_left')]:
   kf(pt,'co',f,x);kf(pt,handle,f,h)
 return curve
def learn(j,entry,live=True,reprise=False):
 a,b,k,x,l,y=entry
 prefix=('Example ' if live else 'Link ')+str(j+1)+' • '+k+' / '+l
 group_id='08a • '+prefix if live else '08b • Related translations'
 def adjust(k,index):
  p=norm(tips[k]);u,v=norm(p.cross(Y)),norm(p.cross(p.cross(Y)))
  choose=j*1.71+index*2.19
  return norm(p+(u*sin(choose)+v*cos(choose))*(.057 if live else .14))
 v1,v2=adjust(k,1),adjust(l,2)
 def ends(t):
  s=VEL(t);z=b-a
  amount=.247*ramp(s,a+.40,a+.736*z) if live else .145*(1.08*ramp(s,a+.45,a+.72*z)-.08*ramp(s,a+.72*z,a+.89*z))
  d=36.65 if live else 34.1
  pair=[norm(v1.lerp(v2,amount))*d,norm(v2.lerp(v1,amount))*d]
  if live and j==5:
   # With only this relation, a common swing about the difference
   # leaves the difference unchanged. Other observations remove that freedom.
   delta=norm(v1-v2)
   swing=.081*math.sin(2*pi*ramp(s,a+.48,b-.09))
   return [Quaternion(delta,swing)@v for v in pair]
  return pair
 colors=[tones[k],tones[l]]
 # Effective brightness in a crowded field varies with its population.
 density=(.52,.80,1.,.64,.43)[j%5]
 quiet=.54 if reprise else density*(.255 if a<41.8 else .163)
 ramp1=envelope(a-.07,a+.32,b-.34,b+.025,.54) if reprise else envelope(a-.19,a+.14,b-.11,b+.15,1. if live else quiet)
 for i,name in enumerate([k,l]):
  color0=boost(tint(colors[i],.058 if live else .16),1.25 if live else .96)
  original=ends(T(a))[i]
  arr=arrow(prefix+' | '+name,group_id,map0,zero,original,color0,.136,1.9,.54)
  allparts(arr,ramp1)
  for f in range(frame(T(a)) - 3,frame(T(b)) + 5,3 if live else 6):
   t=(f-1)/30
   p=ends(t)[i]
   morph(arr,t,zero,p,*((.211,2.55,.613) if live else (.064,1.31,.261)))
  if live:
   # A few frames of the original bearing and the sweep of its actual tip
   # provide a stable before/after cue from the travelling camera.
   ghost=arrow(prefix+' • before '+name,group_id,map0,zero,original,colors[i],.071,1.5,.34)
   allparts(ghost,envelope(a+.38,a+.79,b-.55,b-.06,.21))
   ps=[ends(T(a+.43+(b-a)*.58*q/24))[i] for q in range(25)]
   trail=arc(prefix+' • trail '+name,group_id,map0,ps,tint(colors[i],.35),.070)
   exposed(trail,envelope(a+.44,a+.74,b-.38,b-.065,.42))
   keys(trail.data,'bevel_factor_end',[(T(a+.42),.0001),(T(a+(b-a)*.76),1.)])
 if live:
  # Finish the strand in delivered-frame space after camera smoothing.
  featured.append((prefix,entry,group_id,j))
 else:
  env=envelope(a+.04,a+.50,b-.40,b,.52 if reprise else quiet*.92)
  curve_rig(prefix,ends,a,b,False,group_id,tint(colors[1],.235),.053 if reprise else .043,env,(-1)**j)
 return ends
featured=[]

def create():
 page()
 orbit=clock09.read('orbit')
 for i,row in enumerate(orbit['pairs']):learn(i,row)
 # Secondary observations accumulate through the lesson, with greater
 # density at 'millions' and 'many directions at once'.
 for phase,(start,stop,step) in enumerate([(28.7,34.7,.75),(34.75,37.21,.82),(41.91,47.91,.154)]):
  a=start
  while a<stop:
   j=round(a*100)
   eye,_=pose(T(a+.84));front=norm(eye)
   rng=random.Random(j)
   options=[k for k in tips if norm(tips[k]).dot(front)>.19]
   rng.shuffle(options)
   k=options.pop()
   l=next((w for w in options if -.08<norm(tips[k]).dot(norm(tips[w]))<.81),options[0])
   learn(j,(a,min(a+2.21,49.30),k,None,l,None),False)
   a+=step
 # One quiet reminder as the calculator returns to the same atlas.
 for i,(k,l) in enumerate((('English','Spanish'),('Spanish','Portuguese'),('Spanish','French'),('French','German'),('German','Dutch'),('English','Dutch'),('Danish','Swedish'),('Catalan','Italian'))):
  learn(i+5000,(70.94+i*.34,74.58+i*.103,k,None,l,None),False,True)

# The middle of a strand lies in an optical plane just in front of the
# globe. Its outer knots remain on the actual moving shared mesh tips.
# All points below stay editable in the saved Blender scene.
def window(o,i,j,weight=1.):
 for name in ('hide_render','hide_viewport'):
  for f,value in ((i-1,True),(i,False),(j,True)):
   kf(o,name,f,value)
 o.color[3]=weight
 return o

def channels(o,name):
 fc=o.animation_data.action.fcurves
 parts=[fc.find(name,index=i) for i in range(len(getattr(o,name)))]
 return lambda f:[p.evaluate(f) for p in parts]

def mouth(n):
 obj0=bpy.data.objects[n+' · head']
 pos,scale,rot0=(channels(obj0,k) for k in ('location','scale','rotation_quaternion'))
 return lambda f:V(pos(f))+Quaternion(rot0(f)).normalized()@V((0,0,scale(f)[2]))

def finish():
 position=channels(cam,'location')
 orient=channels(cam,'rotation_quaternion')
 def optics(f):
  return loc(position(f)),R0.transposed()@Quaternion(orient(f)).normalized().to_matrix()
 # Keep the map readable through the strongest cluster of simultaneous
 # observations without turning off any region or changing its geography.
 for o in sc.objects:
  if not o.name.startswith(('Words | ','English • mean','Spanish • mean','Longitude | ','Latitude | ','Horizon • great field')):continue
  c=tuple(o.color)
  if not o.animation_data:continue
  fc=o.animation_data.action.fcurves
  factor=.61 if o.name.endswith(' | head') else (.105 if '• mean' in o.name else .52)
  for idx in range(3):
   ch=fc.find('color',index=idx)
   def sample0(f):return ch.evaluate(f) if ch else c[idx]
   # Preserve existing animation outside this window, including adjacent
   # Bezier tangents. Only the two means have keyed color gain.
   if ch:
    frames=list(range(1,2395))
   else:frames=[776,793,801,1481,1495,1504]
   samples=[(f,sample0(f)) for f in frames]
   for f,value in samples:
    m=ramp(f,778,797)*(1-ramp(f,1481,1504))
    o.color[idx]=value*(1-m*(1-factor));o.keyframe_insert(data_path='color',index=idx,frame=f)
 for args in featured:strand(*args,optics)
 sc['Translation span']=json.dumps([[frame(r[0]),frame(r[1])-1,r[2],r[4]] for _,r,_,j in featured])

def strand(n,entry,g,j,optics):
 a,b,k,x,l,y=entry
 first,stop=frame(a),frame(b)
 left,right=mouth(n+' | '+k),mouth(n+' | '+l)
 # Two complementary notes sit directly on one central stretch.
 # Hold the reading baseline while a slight drift follows the endpoints.
 below=j in (4,5,6,7)
 yc=610 if below else (69 if j==1 else 98)
 h=sheet('Reading %02d'%(j+1),g,640,yc)
 tags=[]
 for i,(tag,phrase) in enumerate([(k,x),(l,y)]):
  hue=tint(tones[tag],.11)
  for role,word,px,c in [('name',tag,31,hue),('phrase',phrase,49,tint(tones[tag],.64))]:
   d=bpy.data.curves.new(n+' '+role,'FONT');d.body=word;d.font=font;d.size=px;d.align_x=d.align_y='CENTER';d.resolution_u=10;d.materials.append(ink)
   o=obj(n+' • '+tag+' '+role,d,g,h)
   o.color=c;o['pair']=j+1;o['role']=role;o['row']=i
   tags.append(window(o,first,stop))
 bpy.context.view_layer.update()
 def bounds(o):
  xs,ys,_=zip(*o.bound_box)
  return max(xs)-min(xs),(max(xs)+min(xs))/2,(max(ys)+min(ys))/2
 dims=[bounds(o) for o in tags]
 tagw=max(dims[0][0],dims[2][0])
 textw=max(dims[1][0],dims[3][0])
 half=(tagw+22+textw)/2.
 for i,(o,(w,ox,oy)) in enumerate(zip(tags,dims)):
  xx=-half+tagw-w/2 if i%2==0 else -half+tagw+22+w/2
  o.location=(xx-ox,(29 if i<2 else -29)-oy,0)
 # Shallow falloff in the sky around the writing. No frame, no extra text.
 for i in range(5):
  for sign in (-1,1):
   m=bpy.data.meshes.new('Pool of shade')
   tall=50+4*i
   ps=contour(0,sign*(tall/2+2),half*2+21+i*11,tall,11+i*2,-1-i*.1)
   m.from_pydata(ps,[],[list(range(len(ps)))]);m.update();m.materials.append(ink)
   o=obj(n+' veil '+str(i),m,g,h);o.color=(.002,.013,.022,1.)
   window(o,first,stop,(.30,.25,.16,.10,.05)[i])
 data=bpy.data.curves.new(n,'CURVE');data.dimensions='3D';data.bevel_depth=.159;data.bevel_resolution=2;data.resolution_u=28
 data.materials.append(ink)
 spl=data.splines.new('BEZIER');spl.bezier_points.add(3)
 for p in spl.bezier_points:p.handle_left_type=p.handle_right_type='FREE'
 line=obj(n,data,g,map0);line.color=(1.,.834,.523,1);window(line,first,stop)
 line['pair']=j+1;line['role']='highlight'
 for f in range(first,stop):
  eye,Q=optics(f)
  def pix(p):
   v=Q.transposed()@(p-eye);return V((640-F*v.x/v.z,360+F*v.y/v.z,-v.z))
  def unp(x,y,d):return eye+Q@V(((x-640)*d/F,(360-y)*d/F,-d))
  A=left(f);D=right(f)
  u=pix(A);v=pix(D)
  progress=(f-first)/(stop-first)
  pull=ramp(progress,.16,.74)
  cx=640+((u.x+v.x)*.5-640)*.22
  cy=yc+(1 if below else -1)*(1-pull)*(3 if j==1 else 6)
  kf(h,'location',f,(cx-640,360-cy,0))
  span=half+19+38*(1-pull)
  depth=94.
  B=unp(cx-span,cy,depth);C=unp(cx+span,cy,depth)
  def elbow(p,s):
   end=cx+s*span
   rise=abs(cy-p.y)
   bend=min(100,max(56,rise*.34))
   over=end+s*bend
   # Reserve the reading area even when the end knot passes within
   # one line height of the second row. Bow outside the final glyph.
   t=ramp(rise,90,205)
   aim=over+(p.x-over)*(.075+.25*t)
   dy=max(105,rise*.77)
   return (unp(aim,cy+(-dy if below else dy),depth),unp(over,cy,depth))
  r,t=elbow(u,-1);q,w=elbow(v,1)
  for pt,co,hl,hr,rad in zip(spl.bezier_points,(A,B,C,D),(A,t,B.lerp(C,.67),q),(r,B.lerp(C,.33),w,D),(.61,.89,.89,.61)):
   pt.radius=rad
   for name,val in [('co',co),('handle_left',hl),('handle_right',hr)]:kf(pt,name,f,val)
 # Two flecks of light travel from the translated line to both tips.
 for i,tag in enumerate((k,l)):
  d=data.copy();d.animation_data.action=data.animation_data.action.copy()
  d.bevel_depth=.205
  o=obj(n+' • light '+str(i),d,g,map0);o.color=boost(tint(tones[tag],.26),1.52)
  start=first+7;end=first+round(.72*(stop-first))
  window(o,start,end)
  for field,u,v in [('bevel_factor_start',.47,.001),('bevel_factor_end',.53,.061)]:
   kf(d,field,start,u);kf(d,field,end,1.0-(.062 if field.endswith('start') else .002) if i else v)
