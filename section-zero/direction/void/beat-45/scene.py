from pathlib import Path
import bpy, math, json
from mathutils import Vector
from math import pi,sin,cos
D=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
def empty(name,parent=None,pos=(0,0,0)):
 o=bpy.data.objects.new(name,None);s.collection.objects.link(o);o.location=pos;o.parent=parent;return o
def mat(name,color,metal=0,rough=.35):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
def obj(name,m,parent,pos):
 o=bpy.context.object;o.name=name;o.parent=parent;o.location=pos;o.data.materials.append(m);return o
def bevel(o,w):
 mod=o.modifiers.new("Soft ceramic edges","BEVEL");mod.width=w;mod.segments=4
 mod=o.modifiers.new("Face normals","WEIGHTED_NORMAL");return o
def box(name,pos,dimensions,m,parent,r):
 bpy.ops.mesh.primitive_cube_add(size=1);o=obj(name,m,parent,pos)
 for v in o.data.vertices:
  for i in range(3):v.co[i]*=dimensions[i]
 return bevel(o,r)
def disc(name,p,r,h,m,parent):
 bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=h);o=obj(name,m,parent,p);o.rotation_euler.x=pi/2;return bevel(o,min(h*.25,.035))
def shaft(name,a,b,r,m,par,tip=False):
 a,b=Vector(a),Vector(b);vec=b-a
 bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r,radius2=0 if tip else r,depth=vec.length)
 o=obj(name,m,par,(a+b)/2);o.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
 for f in o.data.polygons:f.use_smooth=len(f.vertices)<=4
 return o
font=bpy.data.fonts.load('/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf')
def lettering(name,word,p,size,m,parent):
 c=bpy.data.curves.new(name,'FONT');c.font=font;c.body=word;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=.001
 o=bpy.data.objects.new(name,c);s.collection.objects.link(o);o.parent=parent;o.location=p;o.rotation_euler.x=pi/2;c.materials.append(m);return o
def scaleanim(o,keys):
 for f,k in keys:o.scale=(k,)*3;o.keyframe_insert(data_path='scale',frame=f)
def reveal(o,start,stop):scaleanim(o,[(1,.00001),(start,.00001),(stop,1)])
def orient_cam(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-15,0));cam=bpy.context.object;cam.name='Side camera • orbit about plot origin';orient_cam(cam,(0,0,0));cam.data.type='ORTHO';cam.data.ortho_scale=11;s.camera=cam
plot=empty('VESSEL PLOT • rotate as a single object')
model=empty('Four-dimensional coordinates and three-axis projection',plot)
stone=mat('Nameplate • glazed warm stone',(.79,.76,.61),.12)
ink=mat('Deep marine ink',(.021,.060,.062))
teal=mat('Cutter • blue enamel',(.055,.33,.56),.32)
jade=mat('Houseboat • green enamel',(.13,.53,.28),.30)
rim=mat('Brushed nickel',(.37,.47,.46),.76)
brass=mat('Dark bronze',(.25,.17,.095),.56)
needle=mat('Vermilion pointer',(.62,.115,.055),.27)
pearl=mat('Gauge • ivory porcelain',(.86,.82,.64),.09)
world=json.loads((D/'world.json').read_text())['points']
def project(v):
 boat,size,history,speed=v
 return Vector((3.36*boat+.75*speed,1.9*history,1.05*boat+3.25*size))
center=[(a+b)/2 for a,b in zip(world['cutter'],world['houseboat'])]
for name,color,first,peak,tagx,tagz in [('cutter',teal,6,21,3.24,1.88),('houseboat',jade,23,44,3.31,.43)]:
 v=[1]+[a-b for a,b in zip(world[name],center)];end=project(v);u=end.normalized()
 arrow=empty(name+' • arrow growth',model);arrow['coordinates']=v
 shaft(name+' • shaft',(0,0,0),end-u*.23,.036,color,arrow)
 shaft(name+' • tip',end-u*.27,end,.10,color,arrow,True);reveal(arrow,first,peak)
 # Leaders originate at the endpoint, then reveal toward each plate.
 tag=empty(name+' • callout',model,end);dx=tagx-end.x;dz=tagz-end.z
 shaft(name+' • leader',(0,0,0),(dx,-.02,dz+(-.14 if dz>0 else .14)),.009,rim,tag)
 width=1.80 if name=='houseboat' else 1.22
 box(name+' • ceramic nameplate',(dx,-.035,dz),(width,.075,.37),stone,tag,.068)
 lettering(name+' • letters',name,(dx,-.08,dz+.003),.295,ink,tag);reveal(tag,peak-5,peak+7)
# The instrument is a separate prop. Its reading never controls a vessel endpoint.
g=empty('SPEED DIAL • independent teaching prop',None,(-2.27,-.08,.08))
disc('Rear casing',(0,.17,0),1.145,.33,ink,g)
disc('Metal bezel',(0,-.015,0),1.15,.105,rim,g)
disc('Bezel recess',(0,-.076,0),1.087,.05,brass,g)
disc('Ivory dial face',(0,-.11,0),1.042,.050,pearl,g)
for i in range(21):
 th=math.radians(-125+12.5*i);major=i%5==0;length=.14 if major else .074
 o=box('Graduation %02d'%i,((.90-length/2)*sin(th),-.15,(.90-length/2)*cos(th)),(.028 if major else .014,.014,length),ink,g,.004);o.rotation_euler.y=th
 if major:lettering('Numeral '+str(i),str(i),(.65*sin(th),-.16,.65*cos(th)),.22,ink,g)
lettering('Unit','knots',(0,-.16,-.45),.28,ink,g)
pivot=empty('Needle bearing',g,(0,-.18,0));shaft('Needle',(0,0,-.11),(0,0,.74),.032,needle,pivot,True);disc('Central pin',(0,-.025,0),.073,.044,brass,pivot)
for f,deg in [(1,-125),(72,-125),(112,-39),(121,-42)]:
 pivot.rotation_euler.y=math.radians(deg);pivot.keyframe_insert(data_path='rotation_euler',frame=f)
reveal(g,49,70)
for n,pos,power,size in [('Large softbox',(-3,-6,7),700,6),('Fill',(5,-5,2),470,5),('Rim light',(2,3,4),800,4)]:
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.name=n;o.data.energy=power;o.data.shape='DISK';o.data.size=size;orient_cam(o,(0,0,0))
s.world=bpy.data.worlds.new('Dark studio ambient');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[1].default_value=.38
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.render.film_transparent=True
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.fps=30
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath='//frames/';s.frame_start=1;s.frame_end=162
# Packed reference visible in camera view; rendered as the exact original plate in assembly.
bg=bpy.data.images.load(str(D/'Computer-void-start.png'));bg.pack();cam.data.show_background_images=True;im=cam.data.background_images.new();im.image=bg;im.alpha=1
plot['geometry_note']='The chart can rotate about its common origin. The shared boat direction points toward (3.36,0,1.05); look back along that direction for the residual view. Two endpoints alone do not define the complete family mean.'
model['basis']='[boat, size, history, speed] to [3.36*boat+.75*speed, 1.9*history,1.05*boat+3.25*size]. Original feature coordinates centered on this pair for the first selected view.'
s.frame_set(140);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'Vessel-plot.blend'))
