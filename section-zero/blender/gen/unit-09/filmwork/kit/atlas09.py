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
 m=bpy.data.materials.new('R4 • Hairline • Emission');m.use_nodes=True;t=m.node_tree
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
 env=[(16.53,0),(19.4,.67),(22.3,.65),(32.52,.63),(35.27,.27),(55.61,.27),(57.95,0),
      (74.62,0),(76.32,.62),(81.68,.62),(84.14,0)]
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

def cluster(k,index,center,begin):
 # The word tips stay near a sphere, with uneven distances and irregular
 # subgroups. Each bank's reveal is independent of the language mean.
 rng=random.Random(cfg['seed']+107*index)
 g='05c • '+k
 aim=anchor('Cone | '+k,zero,g)
 aim['axis_target']=k
 aim.rotation_quaternion=Z.rotation_difference(tips[k].normalized())
 lock=aim.constraints.new('DAMPED_TRACK');lock.target=center;lock.track_axis='TRACK_Z'
 c=tones[k];opening=begin+.13
 for b in range(cfg['banks']):
  rows=[]
  for j in range(cfg['per_bank']):
   m=(j*cfg['banks']+b)
   phi=m*pi*(3-sqrt(5))+index*1.07+rng.uniform(-.15,.15)
   spread=cfg['spread'][index]*(.19+.83*sqrt((m+.2)/(cfg['banks']*cfg['per_bank'])))
   spread*=.89+.17*cos(3*phi+.61*index)+.08*sin(5*phi)
   d=V((spread*cos(phi),spread*sin(phi),1)).normalized()
   length=R*rng.uniform(.91,1.074)
   w=rng.uniform(.033,.051)*(1.19 if index in (4,5) else 1.)
   rows.append((d,length,w,rng.uniform(.68,1.16)))
  # Hold a core, cycle the smaller groups with overlapping fades. There
  # is no random visibility evaluation, and every returning sample is the same word.
  start=opening+.16*b
  events=[(start,0),(start+.83,1.)]
  if b:
   for center_t in (start+2.4+.52*b,start+7.35+.46*b):
    if center_t+1.56<32.2:
     events.extend([(center_t-.49,1.),(center_t+.07,0.),(center_t+.85,0.),(center_t+1.5,1.)])
  events.append((32.25,1.))
  if index<4:
   events += [(34.94,.47 if index<2 else .25),(47.66,.47 if index<2 else .25),
              (50.61,.51),(55.66,.51),(57.67,0.)]
  else:events.extend([(33.91,0.)])
  events.extend([(74.58+b*.12,0),(76.73+.09*b,.93)])
  if b in [1,2,3]:
   at=77.55+.95*b
   events.extend([(at-.62,.93),(at,0),(at+.5,0),(at+1.06,.86)])
  events.extend([(82.1,1.),(83.37 if k!='English' else 84.25,0)])
  for part in ('shaft','head'):
   name='Words | %s | %d | %s'%(k,b,part)
   layer=obj(name,mesh_packet(name,rows,part),g,aim)
   layer['words']=len(rows)
   layer['directions']=json.dumps([list(d) for d,r,w,h in rows])
   layer.color=boost(c,(.40+.057*b) if part=='shaft' else (1.15+.1*b))
   factor=(.36 if not b else .26) if part=='shaft' else .96
   exposed(layer,[(t,a*factor) for t,a in events])

def shared(bases):
 for i,(a,b,word) in enumerate(cfg['shared']):
  # One illustrative ray, shared spelling and meaning. Place the word
  # precisely between its two families of word tips rather than on either mean.
  p=(tips[a].normalized()+tips[b].normalized()).normalized()*(R*1.03)
  end=anchor('Shared word | '+word,p,NEAR)
  end['languages']=a+' / '+b
  env=fade(19.43+i*.44,20.28+i*.44,23.01,23.68)+fade(75.24,76.63,77.74,78.36)
  arr=arrow('Between | '+word,NEAR,map0,zero,p,pale,.073,1.21,.317)
  allparts(arr,env)
  for k in (a,b):
   q=norm(tips[k])*R
   points=[norm(q.lerp(p,j/12))*interp(R,p.length,j/12) for j in range(13)]
   o=arc('Common spelling | '+k,NEAR,map0,points,tint(tones[k],.29),.063)
   exposed(o,env)
  label('Between | '+word,word,end,(-97 if i==0 else 94,0),51,env,pale,NEAR)
