import bpy, math,json
from mathutils import Vector,Quaternion
from pathlib import Path
D=Path(__file__).resolve().parent
src=D.parent/'work/src'
world=json.loads((src/'world.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
def mat(name,col,rough=.33,met=.0,glow=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=rough;p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=glow;return m
blue=mat('Workshop blue enamel',(.09,.32,.39),.29,.28,.12)
muted=mat('Receding teal enamel',(.065,.16,.19),.35,.20,.08)
jade=mat('Pair • jade',(.055,.43,.30),.27,.22,.20)
lightjade=mat('Pair • celadon',(.11,.54,.40),.26,.22,.16)
amber=mat('Speedboat • burnt ochre',(.58,.26,.092),.30,.23,.10)
quietamber=mat('Receding ochre',(.25,.15,.085),.37,.18,.07)
stone=mat('Glazed inscribed stone',(.65,.75,.60),.42,.06)
ink=mat('Green inscription',(.015,.045,.035))
rim=mat('Tray • celadon rim',(.135,.32,.26),.27,.10)
clay=mat('Tray • ivory bed',(.69,.63,.48),.38)
grid=mat('Reference plane • soft teal',(.055,.14,.135),.38,.08,.18)
originmat=mat('Remembered point',(.66,.87,.72),.30,0,.55)
def mesh(name,verts,faces,material):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob);ob.data.materials.append(material);return ob
def rings(name,rings,material):
 n=len(rings[0]);faces=[tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))]
 for j in range(len(rings)-1):
  for i in range(n):faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
 return mesh(name,[tuple(v) for ring in rings for v in ring],faces,material)
def pipe(name,a,b,r,m):
 a,b=Vector(a),Vector(b);v=b-a
 bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=v.length,location=(a+b)/2)
 o=bpy.context.object;o.name=name;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
def slab(name,w,d,r,z0,z1,m):
 ps=[]
 for cx,cy,start in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
  for i in range(11):
   a=math.radians(start+i*9);ps.append((cx+r*math.cos(a),cy+r*math.sin(a)))
 return rings(name,[[(x,y,z) for x,y in ps] for z in (z0,z1)],m)
def bevel(ob,w):
 mod=ob.modifiers.new('Soft rounded edge','BEVEL');mod.width=w;mod.segments=3;ob.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
tray=[slab('Celadon tray',6.55,4.05,.30,-1.92,-1.78,rim),slab('Inset ivory stoneware',6.32,3.82,.22,-1.79,-1.769,clay)]
# Raised rolled lip, surrounding the inset (no solid top across the well).
def rounded_loop(w,d,r,z):
 pts=[]
 for cx,cy,t0 in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
  for i in range(11):
   t=math.radians(t0+9*i);pts.append((cx+r*math.cos(t),cy+r*math.sin(t),z))
 return pts
loops=[rounded_loop(*v) for v in [(6.55,4.05,.30,-1.81),(6.55,4.05,.30,-1.73),(6.36,3.86,.22,-1.73),(6.29,3.79,.19,-1.77)]]
nn=len(loops[0]);faces=[(j*nn+i,j*nn+(i+1)%nn,(j+1)*nn+(i+1)%nn,(j+1)*nn+i) for j in range(3) for i in range(nn)]
tray.append(mesh('Rolled rim',sum(loops,[]),faces,rim))
for o in tray:bevel(o,.017)
O=Vector(world['origin'])
tips={n:Vector((v[0]-O.x,v[1]-O.y,v[2])) for n,v in world['points'].items()}
def arrow(n,v,m):
 length=v.length;u=v.normalized();a=u.cross(Vector((0,1,0))).normalized();b=u.cross(a)
 profile=[(0,.011),(.50*length,.019),(length-.16,.032),(length-.16,.067),(length,.001)]
 return rings(n,[[u*l+(math.cos(i*math.tau/24)*a+math.sin(i*math.tau/24)*b)*r for i in range(24)] for l,r in profile],m)
arrows={n:arrow(n,v,blue) for n,v in tips.items()}
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.043);bpy.context.object.data.materials.append(originmat)
gridlines=[]
for k in range(-4,5):
 q=k*.55
 for ax in range(2):
  a=(q,-2.35,0) if ax==0 else (-2.35,q,0);b=(q,2.35,0) if ax==0 else (2.35,q,0)
  gridlines.append(pipe('Open grid',a,b,.0034 if k else .0062,grid))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.lens=99;cam.data.sensor_width=36
for name,loc,power,size in [('Warm key',(-4,-6,8),750,7),('Fill',(6,-6,5),600,7),('Soft rim',(1,4,6),850,6)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
s.world=bpy.data.worlds.new('Volume');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[1].default_value=.30
font=bpy.data.fonts.load('/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf')
def plate(n,pos,rot,width):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name='Nameplate '+n
 for v in o.data.vertices:
  for k,d in enumerate((width,.26,.055)):v.co[k]*=d
 o.location=pos;o.rotation_euler=rot.to_euler();o.data.materials.append(stone);bevel(o,.030)
 cu=bpy.data.curves.new(n,'FONT');cu.body=n;cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.242
 txt=bpy.data.objects.new(n+' inscription',cu);s.collection.objects.link(txt);txt.location=pos+rot@Vector((0,0,.034));txt.rotation_euler=o.rotation_euler;cu.materials.append(ink);return [o,txt]
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.render.film_transparent=True
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA'
for code in 'ABC':
 for step in range(1,4):
  turn=(0 if step<3 else math.radians(27))
  back=-Vector(world['view'])
  if step==3:
   back=Quaternion(Vector((0,0,1)),turn)@back;back.z=.32;back.normalize()
  target=Vector((0,0,0));distance=26.0 if code=='A' else 21.5
  if step==2 and code in 'AB':
   target=tips['houseboat']*.56;distance*=.84
  if step==3 and code=='A':target.z=-.40;distance*=1.12
  cam.location=target+back*distance
  cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
  rot=cam.rotation_euler.to_quaternion();labels=[]
  for o in tray:o.hide_render=code!='A'
  for o in gridlines:o.hide_render=code!='B'
  for n,o in arrows.items():
   pair=n in ('houseboat','cutter')
   o.hide_render=code=='C' and step==1 and not pair
   focus=step==2 and code!='C'
   o.data.materials[0]=(jade if n=='houseboat' else lightjade) if pair else (quietamber if focus else amber) if n=='speedboat' else muted if focus else blue
  tags=[('houseboat',-.82,-.27,1.33),('cutter',.72,-.27,.92)]
  if step==1 and code!='C':tags.extend([('speedboat',-.54,.19,1.34),('galleon',.49,.24,1.04)])
  for n,dx,dy,width in tags:
   v=tips[n];pos=v+rot@Vector((dx,dy,.09));labels.extend(plate(n,pos,rot,width));end=pos+rot@Vector((0,.13 if dy<0 else -.13,0));labels.append(pipe('Short leader',v,end,.007,lightjade))
  s.render.filepath=str(D/f'{code}{step}.png');bpy.ops.render.render(write_still=True)
  for ob in labels:bpy.data.objects.remove(ob,do_unlink=True)
