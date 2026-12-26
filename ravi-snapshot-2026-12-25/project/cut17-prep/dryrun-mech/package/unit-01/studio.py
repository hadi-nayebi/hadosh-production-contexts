"""Workshop primitives for Blender. All returned objects are ordinary editable data."""
import bpy, math, os
from mathutils import Vector, Euler, Quaternion
from math import sin,cos,pi,radians as rad
from pathlib import Path
R=Path(__file__).resolve().parent
FPS=30
def frame(t):return round(t*FPS)+1
def color(c):
 if not isinstance(c,str):return (*c,1.) if len(c)==3 else c
 a=[int(c.strip('#')[i:i+2],16)/255. for i in (0,2,4)]
 return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in a)+(1.,)
def surf(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.cycles.emission_sampling='NONE';n=m.node_tree.nodes;n.clear()
 out=n.new('ShaderNodeOutputMaterial');out.location=(510,0)
 return m,n,m.node_tree.links.new,out
def emit(name,c,strength=1):
 m,n,l,out=surf(name);m.diffuse_color=color(c)
 s=n.new('ShaderNodeEmission');s.inputs['Color'].default_value=color(c);s.inputs['Strength'].default_value=strength
 s.name='Glow';l(s.outputs[0],out.inputs[0]);return m
def mat(name,c,rough=0.5,metal=0):
 m,n,l,out=surf(name);c=color(c);m.diffuse_color=c
 # Directional diffuse sun, soft studio fill and a broad view-dependent highlight.
 df=n.new('ShaderNodeBsdfDiffuse');df.inputs['Color'].default_value=c;df.name='Body';df.location=(-120,80)
 glow=n.new('ShaderNodeEmission');glow.inputs[0].default_value=c;glow.inputs[1].default_value=.36;glow.name='Bounce';glow.location=(-120,-80)
 add=n.new('ShaderNodeAddShader');add.location=(250,10)
 l(df.outputs[0],add.inputs[0]);l(glow.outputs[0],add.inputs[1]);l(add.outputs[0],out.inputs[0])
 m.roughness=rough;m.metallic=metal
 return m
def coll(name):
 global active
 active=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(active)
 return active
active=None
def move(o,parent,loc,rot=(0,0,0)):
 if active is not None and o.name not in active.objects:
  for a in list(o.users_collection):a.objects.unlink(o)
  active.objects.link(o)
 if parent is not None:o.parent=parent
 o.location=loc;o.rotation_euler=rot
 return o
def empty(name,loc=(0,0,0),parent=None):
 o=bpy.data.objects.new(name,None);(active or bpy.context.scene.collection).objects.link(o)
 o.empty_display_type='PLAIN_AXES';o.empty_display_size=.18
 return move(o,parent,loc)
def obj(name,data,loc,mat,parent=None,rot=(0,0,0)):
 o=bpy.data.objects.new(name,data);(active or bpy.context.scene.collection).objects.link(o)
 if mat:data.materials.append(mat)
 return move(o,parent,loc,rot)
def mesh(name,verts,faces,loc,mat,parent=None,rot=(0,0,0)):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 return obj(name,me,loc,mat,parent,rot)
def bevelobj(o,w):
 if w>0:
  b=o.modifiers.new('Roundover','BEVEL');b.width=w;b.segments=3;b.harden_normals=True
  b.use_clamp_overlap=True
  b=o.modifiers.new('Surface normals','WEIGHTED_NORMAL');b.keep_sharp=True
 return o
def box(name,loc,size,mat,bevel=0,parent=None,rot=(0,0,0)):
 x,y,z=[v/2 for v in size]
 return bevelobj(mesh(name,[(i*x,j*y,k*z) for k in [-1,1] for j in [-1,1] for i in [-1,1]],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],loc,mat,parent,rot),bevel)
def cyl(name,loc,r,depth,mat,parent=None,rot=(0,0,0),bevel=0):
 n=32 if r>.04 else 16
 v=[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for z in [-depth/2,depth/2] for i in range(n)]
 f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
 o=mesh(name,v,f+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],loc,mat,parent,rot)
 for p in list(o.data.polygons)[:n]:p.use_smooth=True
 return bevelobj(o,bevel)
def ball(name,loc,r,mat,parent=None):
 n=24;z=14
 v=[(r*cos(2*pi*i/n)*sin(pi*j/z),r*sin(2*pi*i/n)*sin(pi*j/z),r*cos(pi*j/z)) for j in range(z+1) for i in range(n)]
 f=[(i+j*n,i+(j+1)*n,(i+1)%n+(j+1)*n,(i+1)%n+j*n) for j in range(z) for i in range(n)]
 o=mesh(name,v,f,loc,mat,parent)
 for p in o.data.polygons:p.use_smooth=True
 return o
def text(name,body,loc,size,mat,parent=None,rot=(0,0,0),font=None,extrude=.008,bevel=.002):
 data=bpy.data.curves.new(name,'FONT');data.body=body;data.size=size;data.align_x='CENTER';data.align_y='CENTER'
 if font:
  if isinstance(font,(str,Path)):font=bpy.data.fonts.load(str(font),check_existing=True)
  data.font=font
 data.extrude=extrude;data.bevel_depth=bevel;data.bevel_resolution=2;data.resolution_u=8
 return obj(name,data,loc,mat,parent,rot)
def key(o,prop,seconds,value):
 setattr(o,prop,value);o.keyframe_insert(data_path=prop,frame=frame(seconds))
def curve(name,pts,thick,mat,parent=None,smooth=False,closed=False):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=12;cu.bevel_depth=thick;cu.bevel_resolution=2
 sp=cu.splines.new('BEZIER' if smooth else 'POLY')
 if smooth:
  sp.bezier_points.add(len(pts)-1)
  for p,c in zip(sp.bezier_points,pts):p.co=c;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 else:
  sp.points.add(len(pts)-1)
  for p,c in zip(sp.points,pts):p.co=(*c,1)
 sp.use_cyclic_u=closed;cu.use_fill_caps=True
 return obj(name,cu,(0,0,0),mat,parent)
def reset():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.name='Direction  •  01  |  The workshop'
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=3;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0;sc.cycles.use_adaptive_sampling=False;sc.cycles.transparent_max_bounces=5
 sc.render.resolution_percentage=100;sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.fps=30;sc.frame_start=1;sc.frame_end=1264
 sc.render.use_persistent_data=True;sc.view_settings.view_transform='Standard';sc.render.filter_size=1.15
 sc.world=bpy.data.worlds.new('Atelier');sc.world.color=(0,0,0)
 coll('00  •  Camera & light')
 d=bpy.data.cameras.new('Perspective 35 mm');d.lens=35
 cam=obj('Camera | Wide → Tray',d,(0,-11,8.3),None);sc.camera=cam
 cam.rotation_euler=(Vector((0,0,1.2))-cam.location).to_track_quat('-Z','Y').to_euler()
 a=bpy.data.lights.new('Late morning','SUN');a.angle=rad(.6);a.energy=2.87;a.color=(1,.93,.82)
 sun=obj('Window wash',a,(-6,-3,9),None);sun.rotation_euler=Vector((.64,.3,-.86)).to_track_quat('-Z','Y').to_euler()
 return sc
