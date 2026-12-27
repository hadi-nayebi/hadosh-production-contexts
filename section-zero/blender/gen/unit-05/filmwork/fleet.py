"""Scene generation for the computer space. All dimensions are Blender world units."""
import bpy, json, sys, math, hashlib, pathlib
from mathutils import Vector as V, Matrix, Quaternion
from math import sin,cos,radians,pi
P=pathlib.Path(__file__).resolve().parent
sys.path[:0]=[str(P),str(P/'kit')]
import build_unit as B, film_frame as FF, hubgrid as G
unit=int(pathlib.Path(sys.argv[sys.argv.index('-P')+1]).stem[-2:]) if '-P' in sys.argv else 5
D=P/f'unit{unit}-build'; S=D/'spec'
spec=B.spec(str(S),'map')
O=V(spec['origin']); d4=V(spec['direction']).normalized();FAR=O-d4*spec['distance']
names=spec['fleet']; end=spec['timing_edit']['rig_frames']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
B.L0_render(sc,str(S));sc.cycles.transparent_max_bounces=24
sc.frame_end=end
sc.render.use_sequencer=False;sc.render.threads_mode='AUTO'
sc.render.filepath=f'//exports/{unit:02d}/'
sc['map_spec']=str(S.relative_to(P));sc['unit']=unit
sc['source_sha256']=hashlib.sha256((P/spec['assets']).read_bytes()).hexdigest()
assert sc['source_sha256']==spec['sha256']
groups={}
def group(n):
 if n not in groups:
  c=groups[n]=bpy.data.collections.new(n);sc.collection.children.link(c)
 return groups[n]
def add(o,n):group(n).objects.link(o);return o
def empty(n,pos=(0,0,0),g='01 • Coordinates'):
 o=add(bpy.data.objects.new(n,None),g);o.empty_display_size=.002;o.location=pos;o.hide_render=True;return o
def ob(name):return bpy.data.objects[name]
def curve(o,k,i=0):
 a=o.animation_data
 return a.action.fcurves.find(k,index=i) if a and a.action else None
def keys(o,k,i,pts,how='BEZIER'):
 ad=o.animation_data_create()
 if not ad.action:ad.action=bpy.data.actions.new(o.name+' • motion')
 old=curve(o,k,i)
 if old:ad.action.fcurves.remove(old)
 c=ad.action.fcurves.new(k,index=i);ks=c.keyframe_points
 pts=sorted(dict(pts).items());ks.add(len(pts));ks.foreach_set('co',[x for p in pts for x in p])
 for q in ks:
  q.interpolation=how
  if how=='BEZIER':q.handle_left_type=q.handle_right_type='AUTO_CLAMPED'
 c.update()
def vec(o,k,pts,how='BEZIER'):
 for i in range(len(pts[0][1])):keys(o,k,i,[(f,x[i]) for f,x in pts],how)
def alpha(o,points):keys(o,'color',3,points)
def visible(o,windows):
 pts=[(0,1)]
 for a,b in windows:pts.extend([(a,0),(b+1,1)])
 keys(o,'hide_render',0,pts,'CONSTANT')
def solid(o,rgba):
 o.animation_data_clear();o.constraints.clear();o.parent=None;o.matrix_parent_inverse=Matrix.Identity(4)
 o.delta_location=(0,0,0);o.delta_scale=(1,1,1);o.rotation_mode='QUATERNION';o.rotation_quaternion=Quaternion();o.location=(0,0,0);o.scale=(1,1,1);o.hide_render=False;o.hide_viewport=False;o.color=rgba;o.visible_shadow=False
 return o
def smooth(t):t=min(1,max(0,t));return t*t*(3-2*t)
def load_assets(keep):
 with bpy.data.libraries.load(str(P/spec['assets']),link=False) as (a,d):
  d.objects=[n for n in a.objects if keep(n)]
 for o in d.objects:
  g='02 • Fleet'
  if o.name.startswith(('Memory','Amber','Print ')):g='03 • Film strips'
  if o.type=='FONT' or o.name.startswith(('Tag ','Axis pill','Keystone','Suffix','Root','Ending')):g='04 • Lettering'
  if o.name.startswith('Wire boat'):g='05 • Wire fleet'
  if o.type=='CAMERA' or o.type=='EMPTY':g='01 • Coordinates'
  add(o,g)
 for img in bpy.data.images:
  if img.name.startswith(('B033','B040')):
   if img.packed_file:img.unpack(method='REMOVE')
   img.filepath=str(P/'prints'/spec['photos'][img.name[:4]]);img.reload()
   assert img.size[0]
   img.pack();assert img.packed_file.data==pathlib.Path(img.filepath).read_bytes()
 for font in bpy.data.fonts:
  if font.filepath!='<builtin>':
   f=P/'kit/fonts'/pathlib.Path(font.filepath).name
   if not f.exists():f=P/'kit/fonts'/('Oswald_700Bold.ttf' if 'Oswald' in font.name else 'Fraunces_700Bold-merged.ttf')
   font.filepath=str(f)
 for lib in list(bpy.data.libraries):
  if not lib.users:bpy.data.libraries.remove(lib)
 print('ASSET IMPORT',len(sc.objects),flush=True)
def night():
 w=sc.world;w.use_nodes=True;w.cycles.sampling_method='NONE';sc.cycles.use_light_tree=False;t=w.node_tree;t.nodes.clear();new=t.nodes.new;link=t.links.new
 tex=new('ShaderNodeTexCoord');sub=new('ShaderNodeVectorMath');sub.operation='DISTANCE'
 link(tex.outputs['Window'],sub.inputs[0]);sub.inputs[1].default_value=(.5,.52,0)
 ramp=new('ShaderNodeValToRGB');r=ramp.color_ramp;r.elements[0].color=(.004,.024,.036,1);r.elements[1].position=.68;r.elements[1].color=(.0012,.004,.009,1)
 link(sub.outputs['Value'],ramp.inputs[0]);bg=new('ShaderNodeBackground');link(ramp.outputs[0],bg.inputs[0]);link(bg.outputs[0],new('ShaderNodeOutputWorld').inputs[0])
def look(eye,target):
 return (eye-target).to_track_quat('Z','Y')
def orbit(a,e,r):a,e=radians(a),radians(e);return V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*r
def camera(cam,points):
 solid(cam,(1,1,1,1));sc.camera=cam;cam.data.clip_start=.0005;cam.data.clip_end=65;cam.data.dof.use_dof=False
 aim=empty('Aim | camera')
 vec(aim,'location',[(f,t) for f,p,t in points])
 vec(cam,'location',[(f,p) for f,p,t in points])
 c=cam.constraints.new('TRACK_TO');c.target=aim;c.track_axis='TRACK_NEGATIVE_Z';c.up_axis='UP_Y'
 return aim
def follow(o,t):
 c=o.constraints.new('DAMPED_TRACK');c.target=t;c.track_axis='TRACK_Z'
def length(o,a,b,expr='d'):
 c=o.driver_add('scale',2);drv=c.driver;drv.type='SCRIPTED';v=drv.variables.new();v.name='d';v.type='LOC_DIFF';v.targets[0].id=a;v.targets[1].id=b;drv.expression=expr
def shaft(o,hub,neck,radii):
 o.parent=hub;o.location=(0,0,0);follow(o,neck);length(o,hub,neck)
 for i in [0,1]:keys(o,'scale',i,radii)
def cap(h,tail,tip,scales):
 # Cone origin at its apex. A child empty identifies its neck exactly.
 mesh=h.data=h.data.copy();mesh.transform(Matrix.Translation((0,0,-1)))
 h.parent=tip;h.location=(0,0,0)
 c=h.constraints.new('DAMPED_TRACK');c.target=tail;c.track_axis='TRACK_NEGATIVE_Z'
 neck=empty('Neck | '+h.name);neck.parent=h;neck.location=(0,0,-1)
 vec(h,'scale',[(f,(r,r,l)) for f,r,l in scales])
 return neck
def save():
 sc.frame_set(1);bpy.context.view_layer.update()
 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
 assert not [l.name for l in bpy.data.libraries if l.is_missing]
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
 bpy.ops.wm.save_as_mainfile(filepath=str(D/f'Picture-{unit:02d}-GEN.blend'),compress=True,relative_remap=True)
 print('SAVED',sc.frame_end,len(sc.objects),[l.filepath for l in bpy.data.libraries],flush=True)
