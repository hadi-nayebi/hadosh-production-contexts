"""Sparse word populations on the one common sphere. Bearings are editable design examples."""
from space09 import *
FIELD='05 • Language space'
SHELL='05a • Bearings and open water'
NEAR='05b • Shared words'
cfg=spec['atlas']
R=cfg['radius']
# The banks contain many overlapping hairs at the origin. Use the same
# emission color and dim toward the measured sky, avoiding stacked alpha
# bounces through a dozen tapered rims on each camera ray.
def silk_ink():
 m=bpy.data.materials.new('R5 • Hairline • Emission');m.use_nodes=True;t=m.node_tree
 t.nodes.clear();new=t.nodes.new;link=t.links.new
 ob=new('ShaderNodeObjectInfo');blend=new('ShaderNodeMixRGB')
 blend.inputs[1].default_value=(.003,.017,.028,1)
 link(ob.outputs['Alpha'],blend.inputs[0]);link(ob.outputs['Color'],blend.inputs[2])
 em=new('ShaderNodeEmission');link(blend.outputs[0],em.inputs[0]);link(em.outputs[0],new('ShaderNodeOutputMaterial').inputs[0])
 return m
silk=silk_ink()
def build():
 # Latitude and longitude share the origin of every word. Use the same
 # camera to reveal the back side through the unoccupied neighborhoods.
 env=[(16.23,0),(19.64,.67),(22.3,.65),(32.52,.63),(35.27,.27),(55.61,.27),(57.95,0),
      (74.62,0),(76.32,.62),(80.51,.62),(83.18,0)]
 # A few meridians on the back shell are visible between the cones.
 tilt=rot('Z',-.183)@rot('X',.257)
 for i in range(8):
  points=[tilt@sphere(i*pi/8,j*pi/80)*R for j in range(161)]
  o=arc('Longitude | %02d'%i,SHELL,map0,points,(.011,.063,.081,1),.035)
  exposed(o,env)
 for i in range(-3,4):
  points=[tilt@sphere(j*pi/80,i*pi/8)*R for j in range(161)]
  o=arc('Latitude | %+02d'%i,SHELL,map0,points,(.013,.084,.106,1),.047 if not i else .034)
  exposed(o,env)
 # A real spherical horizon. The tangent circle lies on the surface,
 # not on a graphic plane attached to the screen.
 eye=anchor('Horizon • pole',zero,SHELL)
 rim=arc('Horizon • great field',SHELL,eye,[(cos(j*pi/96)*R,sin(j*pi/96)*R,0) for j in range(193)],(.056,.206,.23,1),.076)
 exposed(rim,env)
 q0=None
 for first,last in [(16,58.25),(74.2,84.6)]:
  for f in range(frame(first),frame(last)+1,3):
   v,_=pose((f-1)/30)
   n=v.normalized()
   q=Z.rotation_difference(n)
   if q0 and q.dot(q0)<0:q.negate()
   q0=q.copy()
   kf(eye,'rotation_quaternion',f,q)
   kf(eye,'location',f,n*R*R/v.length)
   kf(eye,'scale',f,(sqrt(1.-(R/v.length)**2),)*3)

def mesh_packet(name,rows,part):
 # Bake small groups using the two actual linked profiles. Each bank
 # is separately keyed and can be inspected in local mesh coordinates.
 profile=profiles['Shared '+part]
 coords=[v.co.copy() for v in profile.vertices]
 faces=[tuple(p.vertices) for p in profile.polygons]
 # Short axial sections keep ray traversal local in dense cones. Use
 # the linked shaft's cross section and only duplicate internal rings.
 if part=='shaft':
  ring=sorted([v for v in coords if v.z<.0001],key=lambda v:atan2(v.y,v.x))
  n=len(ring);steps=10
  coords=[V((v.x,v.y,i/steps)) for i in range(steps+1) for v in ring]
  faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(steps) for i in range(n)]
  faces.extend([tuple(reversed(range(n))),tuple(range(steps*n,(steps+1)*n))])
 vs=[];fs=[]
 for d,length,w,h in rows:
  start=len(vs);q=d.to_track_quat('Z','Y')
  sz=V((w,w,length-.92*h)) if part=='shaft' else V((w*4.8,w*4.8,h))
  point=zero if part=='shaft' else d*(length-h)
  vs.extend([point+q@(v*sz) for v in coords])
  fs.extend([tuple(start+i for i in face) for face in faces])
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(vs,[],fs);mesh.materials.append(silk);mesh.update()
 return mesh

def coastline(index,region):
 # A deterministic local chart. Each tip belongs to one lobe, with
 # offset coves, a narrow neck, a peninsula and an outlying island.
 # Reject near duplicates in two dimensions before varying depth.
 rng=random.Random(cfg['seed']+107*index)
 hand=(-1)**index
 angle=region['tilt']
 c,s=cos(angle),sin(angle)
 w=region['width']
 u=rng.uniform(-.12,.12)
 lobes=[(-.43,.13,.47,.32),(0,-.025,.34,.19),(.37,-.16,.31,.34),
        (.66,-.39,.27,.17),(-.68,.46+u,.24,.22),(-.08,.38,.16,.30),
        (.87,.22+u,.145,.125),(-.37,-.52,.143,.095)]
 out=[];coords=[]
 for j in range(region['words']):
  best=-1.
  for attempt in range(55):
   i=rng.choices(range(len(lobes)),[27,13,23,11,9,8,5,4])[0]
   x,y,a,b=lobes[i]
   r=rng.random()**.48;phi=rng.uniform(0,2*pi)
   x+=r*a*cos(phi); y+=r*b*sin(phi)+.068*sin(7*x+.63*index)
   if (.95*x)**2+y*y>1.12 or ((x+.22-u)/.21)**2+((y-.38)/.116)**2<1:continue
   if index==0 and x*x+y*y<.031:continue
   d=min(((x-X)**2+(y-Y)**2 for X,Y in coords),default=4.)
   if d>best:best=d;candidate=x,y,i
   if d>1.0/region['words']:break
  x,y,i=candidate;coords.append((x,y))
  y*=hand
  d=V((w*(c*x-s*y),w*(s*x+c*y),1)).normalized()
  length=R*(1+.028*sin(1.4*i+index)+rng.uniform(-.047,.047))
  scale=(1.24 if index in (4,5,12) else 1.)*rng.uniform(.81,1.11)
  out.append((d,length,.044*scale,.86*scale))
 return out

def cluster(k,index,center,begin):
 g='05c • '+k
 aim=anchor('Cone | '+k,zero,g)
 aim['axis_target']=k
 aim.rotation_quaternion=Z.rotation_difference(tips[k].normalized())
 lock=aim.constraints.new('DAMPED_TRACK');lock.target=center;lock.track_axis='TRACK_Z'
 c=tones[k];points=coastline(index,cfg['regions'][k])
 for b in range(cfg['banks']):
  rows=points[b::cfg['banks']]
  start=begin+.16*b
  events=[(start,0),(start+1.05,1.)]
  if b>1:
   for t in (20.91+1.61*(b-2)+.13*(index%4),27.81+.55*(b-2)+.17*(index%3)):
    if t-.49>start+1.05:
     events.extend([(t-.49,1.),(t+.23,0.),(t+.74,0.),(t+1.48,1.)])
  events.append((31.6,1.))
  if index<4:
   events += [(33.96,.14 if index<2 else .108),(37.16,.14),(40.63,.25),(47.7,.25),
              (49.02,.135),(55.66,.135),(57.67,0.)]
  else:events.extend([(33.06,0.)])
  events.extend([(74.46+b*.12,0),(76.61+.11*b,.92)])
  if b in (2,3,4):
   at=76.48+.61*b
   events.extend([(at-.34,.92),(at+.21,0),(at+.52,0),(at+1.06,.93)])
  # The peripheral words disappear in stages. The original thirteen
  # are independent native objects and never leave the scene.
  release=84.05-.44*b if index==0 else 80.54+.23*(index%5)-.092*b
  events.extend([(release,.97),(release+(2.27 if index==0 else 1.74),0.)])
  # Recess the neighboring banks when a different group is speaking.
  # Retain their irregular silhouettes instead of flashing whole bearings off.
  if index>=8:
   for t in (19.91,21.48,24.92,26.57,31.46,76.82,80.):
    j=next((n for n,(u,_) in enumerate(events) if u>t),len(events))
    if j==0 or j==len(events) or events[j-1][0]==t:continue
    x,a=events[j-1];y,beta=events[j]
    events.insert(j,(t,interp(a,beta,(t-x)/(y-x))))
   def emphasis(t):
    if t<=19.91:return .36
    if t<=21.48:return interp(.36,.92,(t-19.91)/1.57)
    if t<=24.92:return .98
    if t<=26.57:return interp(.98,.37,(t-24.92)/1.65)
    return .41 if t<60 else .46
   events=[(t,a*emphasis(t)) for t,a in events]
  for part in ('shaft','head'):
   name='Words | %s | %d | %s'%(k,b,part)
   layer=obj(name,mesh_packet(name,rows,part),g,aim)
   layer['words']=len(rows)
   layer['directions']=json.dumps([list(d) for d,r,w,h in rows])
   layer['word_ids']=json.dumps([k+'-'+str(j) for j in range(b,len(points),cfg['banks'])])
   layer.color=boost(c,(.34+.046*b) if part=='shaft' else (1.05+.072*b))
   factor=(.32 if not b else .238) if part=='shaft' else .96
   exposed(layer,[(t,a*factor) for t,a in events])

def shared(bases):
 for i,(a,b,word) in enumerate(cfg['shared']):
  p=(tips[a].normalized()+tips[b].normalized()).normalized()*(R*1.03)
  end=anchor('Shared word | '+word,p,NEAR)
  end['languages']=a+' / '+b
  start=18.54+.34*i
  env=fade(start,start+.7,21.91,22.54)+fade(75.45,76.63,77.74,78.52)
  arr=arrow('Between | '+word,NEAR,map0,zero,p,pale,.078,1.26,.355)
  allparts(arr,env)
  for j,k in enumerate((a,b)):
   q=norm(tips[k])*R
   points=[norm(q.lerp(p,m/16))*interp(R,p.length,m/16) for m in range(17)]
   t=start+.84*j
   o=arc('Common spelling | '+k,NEAR,map0,points,tint(tones[k],.39),.077,t,t+.77)
   exposed(o,env)
   pulse=dot('Acknowledge | '+k,NEAR,map0,q,tint(tones[k],.62),.249)
   for z,pos in enumerate(points):key(pulse,'location',t+.05*z,pos)
   exposed(pulse,fade(t,t+.15,t+.75,t+1.22,.96))
  label('Between | '+word,word,end,(-222 if i==0 else 213,0),51,env,pale,NEAR)
