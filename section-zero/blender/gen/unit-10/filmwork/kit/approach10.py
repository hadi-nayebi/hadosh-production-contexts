"""Unit 10 • English return, atlas landing and head-to-tail calculation.

The camera never leaves the Unit 9 coordinate system. All 13 English
positions, the boat map and the carried -ness displacement inhabit the same
space; the inherited 35mm lens remains fixed. Time in local seconds.
"""
from space10 import *
from family08 import bearing, lattice, grid_fade
import cartography08 as atlas
import bmesh
import numpy as np

RECALL='02 • Thirteen in English'
CHART='03 • The surface'
MAP='04 • The boat family'
SUM='05 • Our first calculation'
BASE=Z*L
DELTA=Y*.178
R=E['radius']
C=loc(E['origin'])
N=norm(home-C)
HX=norm(N.cross(Z))
HZ=HX.cross(N)
H=Matrix((HX,N,HZ)).transposed()
# Travel into the curved horizon. Register the boat in projection throughout.
# Pixel x/y, depth measured along the optical axis. A monotone cubic carries
# the existing Unit 9 motion to the first glide and then around the local pole.
def entrance(t):
 p,q=pose09(90+t)
 v=q.transposed()@(home-p)
 return [t,640-F*v.x/v.z,360+F*v.y/v.z,-v.z]
PATH=[entrance(t) for t in (-.3,-.1,-.03,0,.1,.3,.56)]+[
 [1.8,646,343,6.65],[3.5,614,389,3.67],[5.6,610,463,2.49],
 [8.6,649,486,2.10],[10.4,687,466,2.00],[13.,762,436,1.92],
 [16.2,828,421,1.845],[19.7,856,432,1.78],[23.65,836,450,1.69],
 [28.6,814,454,1.58],[31.3,819,440,1.51],[33.6,861,424,1.45],
 [34.2,882,429.6,1.415],[35.,640+.285*F,360+.082*F,1.],
 [35.6,640+.285*F/.628,360+.082*F/.628,.628]]
def pose(t):
 if t<.1:return pose09(90+t)
 x,y,d=pchip(PATH,t)
 # A bank into the surface followed by a long, shallow orbit to the
 # algebra view. The angular and translational handoffs both have C1 joins.
 pitch,bank,angle=pchip([
    [0,0,-.765,30.],[2.8,-.158,-.472,30.],[4.87,-.076,-.105,30.],
    [7.1,.058,-.018,29.],[10.56,.28,.016,26.1],[13.2,.37,.022,24.6],
    [17,.46,.05,23.8],[21.4,.5,.05,23.2],[26,.5,.05,21.6],
    [29,.5,.05,20.5],[31.9,.5,.05,16.8],[35.,.5,.05,0.]],t)
 qh=H@rot('X',-pitch)@rot('Z',bank)
 q0=pose09(90+t)[1]
 qh=q0.to_quaternion().slerp(qh.to_quaternion(),ramp(t,.1,3.9))
 a=math.atan((y-360)/F)*(1.-ramp(t,29.,34.85))
 qb=Q@rot('Y',-radians(angle))@rot('X',a)
 q=qh.slerp(qb.to_quaternion(),ramp(t,8.64,15.07)).to_matrix()
 if t>=33.24:
  # Cubic Hermite rail in the lens basis. Match incoming velocity and
  # arrive beside the step at the continuous speed of the reverse ride.
  if t>=35.:return Q@V((-.285,.082,L+1.-.62*(t-35))),Q
  def eye_offset(w):
   a,b,z=pchip(PATH,w)
   return V(((640-a)*z/F,(b-360)*z/F,z))
  start=33.24;dt=35.-start;phase=(t-start)/dt
  dv=(eye_offset(start+.005)-eye_offset(start-.005))/.01
  p0=eye_offset(start);p1=V((-.285,.082,1.))
  pos=p0.lerp(p1,ease(phase))+dt*phase*(1.-phase)*((1.-phase)*dv+phase*.62*Z)
  return home+q@pos,q
 return home+q@V(((640-x)*d/F,(y-360)*d/F,d)),q

def recall():
 # Recreate the outgoing optics and all still-exposed geometry directly
 # from Unit 9's R7 registration, including the faint English mean.
 for row in [E['distant_marker']]+E['glow']:
  o=item(row['name'],'Origin',RECALL,hub,zero,row['rgba'])
  m=Matrix(row['world']);m.translation-=O;o.matrix_basis=m
  a=o.color[3];exposed(o,[(-1,0),(0,a),(.84,a),(2.21,0)])
 for name,row in E['active'].items():
  a=anchor('Tip | '+name,loc(row['tip']),RECALL);a['concept_id']=name
  isboat=name=='boat'
  for role in ('shaft','head'):
   d=row['arrow'][role]
   o=item('Concept | '+name+' · '+role,'Shared '+role,RECALL,a,zero,d['rgba'])
   m=Matrix(d['world']);m.translation-=V(row['tip']);o.matrix_basis=R0.transposed().to_4x4()@m
   k=1.14 if isboat else 2.6
   gain(o,[(0,k),(.55,k),(2.64,1.60 if isboat else .92)])
   exposed(o,[(-1,0),(0,1),(1.8 if isboat else .81,1),(3.94 if isboat else 2.77,0)])
   s=o.scale.copy();p=o.location.copy()
   for t,fac in [(0,1),(.68,1),(2.8,.63),(4.14,.24)]:
    key(o,'scale',t,(s.x*fac,s.y*fac,s.z*(fac if role=='head' else 1.)))
    if role=='head':key(o,'location',t,p*fac)
 a=anchor('Arithmetic mean of 13',en,RECALL)
 for role in ('shaft','head'):
  d=E['languages']['English'][role]
  o=item('English • mean · '+role,'Shared '+role,RECALL,a,zero,d['rgba'])
  m=Matrix(d['world']);m.translation-=V(E['english_mean']);o.matrix_basis=R0.transposed().to_4x4()@m
  s=o.scale.copy();o.scale=(s.x*.56,s.y*.56,s.z*(.56 if role=='head' else 1.))
  if role=='head':o.location*=.56
  gain(o,[(0,.55)]);exposed(o,[(-1,0),(0,1),(.46,1),(2.08,0)])
 b=anchor('Word | English',en+offset,RECALL)
 yacht0=vessel('English return',b,128,54,fade(-2,-1,2.3,3.89),RECALL)
 size(yacht0,[(0,128),(.69,128),(2.79,157),(3.89,164)])
 keys(yacht0,'location',[(0,(0,54,3)),(.69,(0,54,3)),(3.89,(0,65,3))])
 label('Home','boat',b,(-144,52),56,fade(-2,-1,2.36,3.88),pale,RECALL)
def surface():
 # Recover the same fixed English shell. Only the ink and contrast change.
 atlas_root=anchor('ATLAS • English',C,CHART)
 atlas_root.rotation_quaternion=Matrix((HX,-HZ,N)).transposed().to_quaternion()
 atlas_root.scale=(R,)*3
 assert (C+N*R-home).length<.00001
 bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=200,v_segments=120,radius=1.)
 mesh=bpy.data.meshes.new('ATLAS • English paper');bm.to_mesh(mesh);bm.free()
 for p in mesh.polygons:p.use_smooth=True
 mat=ink.copy();mat.name='Atlas • ocean with grazing light'
 tree=mat.node_tree;nodes=tree.nodes;link=tree.links.new
 layer=nodes.new('ShaderNodeLayerWeight')
 grad=nodes.new('ShaderNodeValToRGB');r=grad.color_ramp
 r.elements[0].color=(.004,.022,.039,1);r.elements[1].color=(.073,.359,.388,1)
 r.elements.new(.88).color=(.005,.041,.064,1)
 link(layer.outputs['Facing'],grad.inputs[0])
 link(grad.outputs[0],next(n for n in nodes if n.type=='EMISSION').inputs[0])
 mesh.materials.append(mat)
 paper=obj('English • fixed shell',mesh,CHART,atlas_root)
 exposed(paper,fade(.84,2.84,10.92,13.50))
 # Reuse the Unit 8 contour field in a larger footprint appropriate to the
 # wider view. The chart normal at (0,0) is the real English word tip.
 us=np.linspace(-1.58,1.58,177);vs=np.linspace(-1.525,.45,117)
 u,v=np.meshgrid(us,vs);h,rgb,c=atlas._levels(u*.33,v*.33,[dict(word='boat',u=0.,v=0.)],[])
 dy,dx=np.gradient(h,vs,us)
 width=np.clip(np.hypot(dx,dy)*.00066,.002,.047)
 a=np.arange(u.size,dtype=np.int32).reshape(u.shape)
 faces=np.column_stack([z.ravel()for z in (a[:-1,:-1],a[:-1,1:],a[1:,1:],a[1:,:-1])])
 mesh=bpy.data.meshes.new('ATLAS • English chart')
 mesh.from_pydata(atlas._sphere(u.ravel(),v.ravel()).tolist(),[],faces.tolist());mesh.update()
 for k,arr in [('Cartogram',h),('Ink spacing',width),('Type clearance',c)]:
  att=mesh.attributes.new(k,'FLOAT','POINT');att.data.foreach_set('value',arr.astype(np.float32).ravel())
 att=mesh.color_attributes.new(name='Printing ink',type='FLOAT_COLOR',domain='POINT')
 att.data.foreach_set('color',np.column_stack([rgb.reshape(-1,3),np.ones(u.size)]).astype(np.float32).ravel())
 for kind,rad,power in [('wash',1.00020,1.35),('lines',1.00044,.92)]:
  m=atlas._ink('Boat | '+kind,[(1.38,0),(3.49,power),(9.65,power),(12.66,0)],frame,kind)
  a=atlas._link(atlas_root,'Map of English | '+kind,mesh)
  a.scale=(rad,)*3
  if not mesh.materials:mesh.materials.append(m)
  a.material_slots[0].link='OBJECT';a.material_slots[0].material=m
  vis(a,[(1.38,12.66)])
 # Hold the surface addresses at the same fixed radius while skimming them.
 rng=random.Random(228031);groups=[([],[]) for _ in range(6)];phi=pi*(3-sqrt(5))
 for i in range(11520):
  u=phi*i+rng.uniform(-.009,.009);v=math.asin(1-2*(i+.5)/11520.)
  d=sphere(u,v)
  k=round(3*sin(4*d.x+2*d.y)+1.5*sin(5*d.z-2*d.y)+sin(7*d.y)+.14*rng.gauss(0,1))%6
  radius=.00186+.0041*rng.random()**3
  if d.y>.04:continue
  vv,ff=groups[k];a=len(vv)
  vx=d.orthogonal().normalized()*radius;vy=d.cross(vx)
  vv.extend(d*1.001+vx*cos(i*pi/3)+vy*sin(i*pi/3) for i in range(6))
  ff.append(tuple(range(a,a+6)))
 for k,cc in enumerate(['#ffe6a0','#bde5ff','#62edda','#ef98ce','#f7ebcb','#bda9fa']):
  m=bpy.data.meshes.new('Surface • printed tips')
  m.from_pydata(groups[k][0],[],groups[k][1]);m.update();m.materials.append(ink)
  o=obj('Surface tips | '+cc,m,CHART,atlas_root)
  o.color=color(cc,.88)
  exposed(o,[(1.12,0),(3.08,1),(4.86,.86),(8.57,.45),(10.17,.39),(12.14,0)])
def family():
 # The thirteen vessels from Unit 5. Preserve the familiar left/right
 # relationships, giving the shorter examples their own depth and angle.
 g=MAP
 origin=anchor('Boat | registered address',home,g)
 origin.rotation_quaternion=H.to_quaternion()
 lamp=anchor('Boat | local map',zero,g,origin)
 keys(lamp,'location',[(4.03,.002*Y),(5.52,.141*Y),(10.67,.141*Y),(12.71,.001*Y)])
 lift=stick('Map • lifted bearing',g,origin,zero,Y*.141,pale,.00229)
 keys(lift,'scale',[(4.03,(.00229,.00229,.002)),(5.52,(.00229,.00229,.141)),(10.67,(.00229,.00229,.141)),(12.71,(.00229,.00229,.001))])
 exposed(lift,fade(4.03,4.55,11.76,12.65,.88))
 for j,(r,v) in enumerate([(.012,1),(.018,.33),(.026,.12),(.038,.067),(.054,.032)]):
  a=dot('Boat family • lamp '+str(j),g,lamp,zero,boost('#ffcb78',1.7),r)
  exposed(a,fade(4.04,4.78,12.31,13.13,v))
 for grid in lattice('Boat • local tangent grid',g,lamp,X,-Z,.62,4.83,6.54,.72):
  vis(grid,[(4.83,12.72)])
  grid_fade(grid,fade(4.83,5.49,11.,12.72))
 anchors=[
  ('canoe',-.486,.136,.151,'water'),('kayak',-.417,.243,.052,'size'),
  ('longship',-.256,.325,-.067,'sport'),('coracle',-.354,.028,-.090,'wood'),
  ('runabout',-.542,-.045,.066,'age'),('speedboat',.173,.337,.143,'speed'),
  ('galleon',.435,.226,-.125,'transport'),('yacht',.538,.072,.107,'water'),
  ('hovercraft',.466,-.021,-.024,'patrol'),('houseboat',.238,-.050,.139,'house'),
  ('cutter',.267,.062,.024,'sport'),('carrack',.287,.269,-.163,'brick'),
  ('trireme',.107,.163,-.218,'stone')]
 for i,(word,x,y,z,cc) in enumerate(anchors):
  c=tuple(E['active'][cc]['arrow']['shaft']['rgba'])
  a=5.03+.138*((i*7)%13);b=a+1.17
  p=V((x,y,z))
  sides=bearing('Familiar | '+word,g,lamp,p,boost(c,2.09),.00374,a,b,normal=Y,bend=.181)
  for o in sides:exposed(o,fade(a,a+.31,10.22+(i%4)*.08,11.15+(i%4)*.09))
  if word in ('canoe','yacht','longship','houseboat','speedboat'):
   target=anchor('Recall • '+word,p,g,lamp)
   xy={'canoe':(-69,5),'yacht':(68,0),'longship':(-26,31),'houseboat':(107,-6),'speedboat':(34,33)}[word]
   label('Family • '+word,word,target,xy,39,fade(b-.09,b+.33,9.92+.13*(i%3),10.73+.12*(i%3)),tint(c,.77),g)
 # What all boats share. This is a name for the recovered average.
 center=anchor('Mean of fleet • name',zero,g,lamp)
 lift=[(4.85,zero),(6.93,Y*.436),(11.00,Y*.436),(12.46,zero)]
 keys(center,'location',lift)
 avg=arrow('Fleet • shared bearing',g,lamp,zero,Y*.436,pale,.005,.049,.016)
 for f in range(frame(4.85),frame(12.46)+1):
  t=(f-1)/30; size0=max(.0001,sample(t,lift).y)
  weight=ease(size0/.10)
  morph(avg,t,zero,Y*size0,max(.00001,.005*weight),max(.00001,.049*weight),max(.00001,.016*weight))
 allparts(avg,fade(4.85,5.63,11.94,12.47))
 label('The name we gave it','boatness',center,(0,49),62,fade(4.25,4.84,11.63,12.27),pale,g)

def token(tag,word,point,side):
 # Wrap the existing lettering. Both rims then travel into contact and
 # return along their own tracks. All positions remain related to the tip.
 g=SUM
 scale=bpy.data.objects['Optical size | '+tag]
 stroke=anchor('Piece • '+word,zero,g,scale)
 env=fade(21.99+.47*side,23.19+.55*side,26.93-.62*side,28.29-.79*side)
 txt=bpy.data.objects['Text | '+tag];shade=bpy.data.objects['Shade | '+tag]
 target=V(((-76 if not side else 76)/56,(-114 if not side else -184)/56,.08))
 start=txt.location.copy()
 for o in (txt,shade):
  delta=o.location-start;o.parent=stroke;o.location=delta
 # Start the two borders on each indivisible piece, keeping them legible.
 c=mint if side else pale
 keys(stroke,'location',[(21.93+side*.97,start),(23.11+side*.87,target),(27.27-side*.90,target),(28.39-side*.91,start)])
 pts=[]
 for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for j in range(10):
   angle=(i+j/9.)*pi/2
   pts.append(V(((u*56+14*cos(angle))/56,(v*20+14*sin(angle))/56,-.035)))
 border=arc('Token rim | '+word,g,stroke,pts+[pts[0]],boost(c,.59),.019,env[0][0],env[1][0])
 exposed(border,env)
 m=bpy.data.meshes.new('Piece • face');m.from_pydata([p-Z*.015 for p in pts],[],[list(range(len(pts)))]);m.update()
 m.materials.append(ink);face=obj('Token | '+word,m,g,stroke);face.color=(.011,.058,.067,1) if side else (.060,.051,.034,1)
 exposed(face,env)

def addition():
 g=SUM
 # The full center-to-tip vector is represented by the same linked profile
 # as Unit 9. Fade in the original glow at its actual center.
 for i,(rad,v) in enumerate([(.244,1),(.341,.31),(.485,.15),(.67,.083),(.875,.045)]):
  j=dot('Calculation • distant glow '+str(i),g,road,zero,boost('#ffcc81',1.63),rad)
  exposed(j,fade(13.44,14.86,27.97,31.72,v))
 base=anchor('Calculation | boat',BASE,g,road)
 result=anchor('Calculation | boatness',BASE+DELTA,g,road)
 side=anchor('Calculation | suffix',BASE+.5*DELTA,g,road)
 # Original tip geometry is fixed. A world-space taper preserves optical
 # weight over the long shared shaft; it resolves to the ride gauge.
 def long_axis(s,tip,c,r,h,w,env):
  v=tip.normalized()
  shaft=arc('Calculation | '+s+' · shaft',g,road,[zero,tip-v*h*.91],c,r)
  data=shaft.data.splines[0].points
  data[0].radius=9.;data[1].radius=1.
  head=item('Calculation | '+s+' · head','Shared head',g,road,tip-v*h,c)
  quat(head,v);head.scale=(w,w,h)
  if s=='boat':
   for t,x in [(27.8,9.),(33.7,1.)]:
    data[0].radius=x;data[0].keyframe_insert(data_path='radius',frame=frame(t))
   for t,p in [(29.77,tip-v*h*.91),(32.2,tip)]:
    data[1].co=(*p,1.);data[1].keyframe_insert(data_path='co',frame=frame(t))
   # As the camera turns down the shaft, haze closes the distant
   # section. Its last visible point is precisely the first crossing.
   boat_junction=B.spec(str(S),'route')['stations'][0][1]
   for t,start in [(30.47,zero),(34.82,Z*boat_junction)]:
    data[0].co=(*start,1.);data[0].keyframe_insert(data_path='co',frame=frame(t))
   keys(shaft.data,'bevel_depth',[(29.4,r),(33.33,.009)])
   exposed(shaft,env);vis(shaft,[(env[0][0],35)])
   exposed(head,fade(env[0][0],env[1][0],30.8,32.25))
  else:
   allparts((shaft,head),env)
  return shaft,head
 shaft,head=long_axis('boat',BASE,pale,.0076,.102,.019,[(11.97,0),(13.02,.82),(15.5,.83),(18.88,1),(35.,1)])
 gain(head,[(13.,.75),(18.,1),(18.91,1.69),(19.64,1)])
 # A light follows the long arrow in projected distance. Its illumination
 # peaks at the word. The tip remains at the inherited point at every frame.
 trace=arc('Boat • trace',g,road,[zero,BASE-Z*.08],boost('#ffaf43',2.15),.00885)
 taper=trace.data.splines[0].points
 for f in range(frame(16.15),frame(18.98)+1):
  t=(f-1)/30;p,q=pose(t);k=ramp(t,16.15,18.98)
  d0=(q.transposed()@p).z;d1=(q.transposed()@(p-home)).z+.075
  for i,u in enumerate((max(0.,k-.184),max(.00001,k))):
   a=u*d0/((1.-u)*d1+u*d0)
   pt=taper[i]
   pt.co=(*(a*(BASE-Z*.08)),1.);pt.radius=9.-8.*a
   for prop in ('co','radius'):pt.keyframe_insert(data_path=prop,frame=f)
 exposed(trace,fade(16.15,16.76,18.91,19.52))
 # The three edges are one actual right triangle, with the perpendicular
 # displacement having its own identity and unscaled parent.
 n=arrow('Calculation | added ness',g,road,BASE,BASE+DELTA,mint,.0054,.032,.014)
 for f in range(frame(19.29),frame(20.13)+1):
  t=(f-1)/30;u=max(.0001,ramp(t,19.29,20.13));w=max(.0001,ease(3*u))
  morph(n,t,BASE,BASE+u*DELTA,.0054*w,.032*w,.014*w)
 for o in n:
  vis(o,[(19.29,35.)]);gain(o,[(20.12,1),(28.38,1),(29.39,1.73),(30.29,1)])
 n[0]['suffix']='ness';n[0]['world_displacement']=list(R0@Q@DELTA)
 c=boost('#ffd479',1.66)
 other,top=long_axis('boatness',BASE+DELTA,c,.0056,.104,.017,fade(19.95,20.77,29.78,31.53))
 # Keep the word at the mean until it becomes two actions.
 label('First part','boat',base,(1,-57),56,fade(12.07,12.92,32.91,34.67),pale,g)
 label('Second part','ness',side,(95,0),56,fade(19.44,20.08,32.92,34.67),mint,g)
 label('Recomposed','boatness',result,(0,60),62,fade(20.04,20.84,29.29,30.8),c,g)
 token('First part','boat',base,0)
 token('Second part','ness',side,1)

def create():
 recall();surface();family();addition()
