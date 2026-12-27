from space08 import *
rail=B.spec(str(S),'camera')
G='01 • Camera paths'
cam=obj('Camera • One journey',bpy.data.cameras.new('08 • 35 mm'),G,root);sc.camera=cam
cam.data.type='PERSP';cam.data.sensor_width=E['camera']['sensor_width'];cam.data.sensor_fit='HORIZONTAL'
cam.data.clip_start=.0008;cam.data.clip_end=145.
cam.data.shift_x,cam.data.shift_y=E['camera']['shift']
target=obj('Aim • focus rail',None,G,root)
target.empty_display_type='SPHERE'
path=[]
for t,a,r,s in rail['approach_sec_angle_distance_shift']:
 Q=A@rot('Y',a)
 pos=Q@(Z*r+X*s)
 if t==0:
  m=Matrix(E['camera']['world']);Q=m.to_quaternion().to_matrix();pos=(m.translation-O)/R
 if t==1.4:
  # Ease from the previous stopped orbit. Keep its field of view through
  # the final labels. Couple focal length and distance during the widening.
  m=Matrix(E['camera']['world']);Q=m.to_quaternion().to_matrix()@rot('Y',.018)
  pos=Q@Z*6.414
  path.append((.18,(m.translation-O)/R,m.to_quaternion().to_matrix(),6.18,E['camera']['lens']))
  path.append((1.63,pos,Q,6.414,E['camera']['lens']))
  Q=A@rot('Y',.103)
  path.append((3.74,Q@Z*5.68,Q,5.68,40.8))
 else:path.append((t,pos,Q,r,35 if t else E['camera']['lens']))
for t,u,v,h,p,b,l in rail['flight_sec_longitude_latitude_altitude_pitch_bank_lens']:
 Q=W@rot('Y',u)@rot('X',-v)
 pos=Q@(Z*(1+h)); Q=Q@rot('X',radians(90-p))@rot('Z',radians(b))
 path.append((t,pos,Q,max(h*1.6,.18),l))
for t,a,r,z,l in rail['reveal_sec_angle_deg_orbit_distance_center_Z_lens']:
 Q=A@rot('Y',radians(a));pos=A@(Z*z)+Q@(Z*r)
 path.append((t,pos,Q,r,l))
# The position and aim rails are independently editable. The target lies
# exactly one radius ahead at every knot, preserving the intended tangent.
keys(cam,'location',[(t,p)for t,p,Q,d,l in path])
quatkeys(cam,[(t,Q.to_quaternion())for t,p,Q,d,l in path])
keys(cam.data,'lens',[(t,l)for t,p,Q,d,l in path])
keys(target,'location',[(t,p-Q@Z)for t,p,Q,d,l in path])
track=cam.constraints.new('DAMPED_TRACK');track.target=target;track.track_axis='TRACK_NEGATIVE_Z'
cam['rail']='spec/camera.json • longitude, latitude, altitude, pitch, roll and lens'
# Printable amber stock. Each card is parented in real space with a soft bevel.
ink=emission('Letterpress • midnight','#122334')
paper=emission('Letterpress • ivory','#ffedc6')
rim=emission('Letterpress • gilt','#d49c44')
def bill(o):
 c=o.constraints.new('COPY_ROTATION');c.target=cam;c.owner_space=c.target_space='WORLD'
def rounded(n,g,par,w,h,z,material):
 ps=[];r=min(h*.19,w*.16)
 for j,(xx,yy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
  for i in range(5):
   a=(j+i/4)*pi/2;ps.append((xx*(w*.5-r)+r*cos(a),yy*(h*.5-r)+r*sin(a),z))
 m=mesh(n,ps,[tuple(range(len(ps)))],material)
 return obj(n,m,g,par)
def tag(n,word,par,p,sizes,offset=(0,0),g='07 • Names',gold=False):
 o=obj('Tag | '+n,None,g,par,p);bill(o)
 d=bpy.data.curves.new('Lora | '+n,'FONT');d.body=word;d.size=1.;d.font=font;d.align_x=d.align_y='CENTER';d.resolution_u=7
 d.materials.append(ink);k=obj('Text | '+n,d,g,o);k.location=(offset[0],offset[1]+.025,.015)
 # Local typography metrics from evaluated body with no inherited transforms.
 d2=k.data
 from bpy_extras.object_utils import world_to_camera_view
 # Lora advance measurements are cached by character rather than depsgraph calls.
 ww=0
 for c in word:
  ww+=.30 if c in 'iljrtf' else .855 if c in 'wm' else .565
 ww=ww+.42
 bg=rounded('Ivory | '+n,g,o,ww,1.085,0,paper);bg.location=(offset[0],offset[1],0)
 if gold:
  edge=rounded('Gilt | '+n,g,o,ww+.13,1.215,-.012,rim);edge.location=bg.location
 size(o,sizes);spans=[];last=None
 for t,v in sizes:
  if v>0 and last is None:last=prev if 'prev' in locals() else t
  if v==0 and last!=None:spans.append((last,t));last=None
  prev=t
 if last!=None:spans.append((last,100))
 for a in [k,bg]+([edge] if gold else []):vis(a,spans)
 return o
def fit_cards():
 sc.frame_set(1);bpy.context.view_layer.update()
 for o in list(sc.objects):
  if not o.name.startswith('Text | '):continue
  n=o.name.split(' | ',1)[1];bounds=[V(q) for q in o.bound_box];xs=[b.x for b in bounds];ys=[b.y for b in bounds]
  ww=max(xs)-min(xs)+.45;h=max(1.05,max(ys)-min(ys)+.30)
  for prefix in ['Ivory','Gilt']:
   a=bpy.data.objects.get(prefix+' | '+n)
   if not a:continue
   m=a.data
   f=ww+(.13 if prefix=='Gilt' else 0.)
   a.scale.x=f/(max(v.co.x for v in m.vertices)-min(v.co.x for v in m.vertices));a.scale.y=h/1.05
  if o.animation_data is None:
   bg=bpy.data.objects['Ivory | '+n];o.location.x=bg.location.x-(max(xs)+min(xs))*.5;o.location.y=bg.location.y-(max(ys)+min(ys))*.5
def canoe():
 g='04 • One number'
 # A spatial photographic print, sampled from the approved opening at f1531.
 n='Unit 2 • canoe at two'
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();nd=nt.nodes.new;ln=nt.links.new
 tex=nd('ShaderNodeTexCoord');uv=tex.outputs['Generated'];pic=nd('ShaderNodeTexImage');pic.image=bpy.data.images.load(str(P/'sources/Canoe-02-R5.png'));ln(uv,pic.inputs[0])
 em=nd('ShaderNodeEmission');ln(pic.outputs[0],em.inputs[0])
 sep=nd('ShaderNodeSeparateXYZ');ln(uv,sep.inputs[0])
 def mathnode(op,a,b=None):
  q=nd('ShaderNodeMath');q.operation=op;ln(a,q.inputs[0])
  if hasattr(b,'node'):ln(b,q.inputs[1])
  elif b is not None:q.inputs[1].default_value=b
  return q.outputs[0]
 x,y=[mathnode('POWER',mathnode('ABSOLUTE',mathnode('SUBTRACT',q,.5)),6.) for q in list(sep.outputs)[:2]]
 rr=nd('ShaderNodeValToRGB');rr.color_ramp.elements[0].position=.0020;rr.color_ramp.elements[0].color=(1,)*4;rr.color_ramp.elements[1].position=.015;rr.color_ramp.elements[1].color=(0,0,0,1);ln(mathnode('ADD',x,y),rr.inputs[0])
 mix=nd('ShaderNodeMixShader');ln(mathnode('MULTIPLY',rr.outputs[0],nd('ShaderNodeObjectInfo').outputs['Alpha']),mix.inputs[0]);ln(nd('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1]);ln(em.outputs[0],mix.inputs[2]);ln(mix.outputs[0],nd('ShaderNodeOutputMaterial').inputs[0])
 o=obj(n,mesh(n,[(-.63,-.884,0),(.63,-.884,0),(.63,.884,0),(-.63,.884,0)],[(0,1,2,3)],m),g,root)
 o.rotation_quaternion=(A@rot('Y',.40)).to_quaternion()
 keys(o,'location',[(t,A@rot('Y',.4)@(X*x+Z*.06))for t,x in [(10.4,2.42),(11.7,2.01),(13.36,1.95),(15.68,3.36)]]);fade_window(o,10.46,11.45,13.65,15.27)

