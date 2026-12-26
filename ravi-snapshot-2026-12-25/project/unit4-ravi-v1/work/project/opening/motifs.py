"""Shared geometry for the ceramic workshop. Units are the original Blender scene units."""
import bpy, studio as h, boats
from studio import empty,box,cyl,mesh,curve,ball
from mathutils import Vector,Quaternion
from math import pi,cos,sin,sqrt,atan2
from pathlib import Path
P=Path(__file__).resolve().parent
INK='#132B39';TEAL='#00595B';HONEY='#E69F37';PAPER='#FFF0CA';COPPER='#B23E23';GRAY='#937D5C';GUIDE='#BAA483';MINT='#81E1BB';BLUE='#235079'
PALETTE=dict(canoe='#00615D',kayak='#087975',runabout='#3958A0',hovercraft='#B84027',houseboat='#0B635D',speedboat='#BA3921',yacht='#254C7E',galleon='#9C3D23',cutter='#234679',longship='#7A4954',trireme='#724F83',coracle='#746123',carrack='#965E26')
def m(col):
 if not isinstance(col,str):return col
 tag='Inlay | '+col
 return bpy.data.materials.get(tag) or h.mat(tag,col)
def font(f):
 path=P/'fonts'/(dict(label='Oswald_700Bold',book='Lora_700Bold',number='Fraunces_700Bold',mono='DMMono_400Regular')[f]+'.ttf')
 for fo in bpy.data.fonts:
  if Path(fo.filepath).name==path.name:return fo
 return bpy.data.fonts.load(str(path),check_existing=True)
def group(title):
 h.coll(title)
 return empty(title+' • origin',(.1,-.58,.084))
def typ(parent,word,pos,size,col=INK,face='label',wide=None,name=None,depth=.0015):
 t=h.text(name or 'Ink | '+word,word,pos,1,m(col),parent,font=font(face),extrude=depth,bevel=0)
 t.data.resolution_u=5
 t.data.space_character=1.035 if face=='label' else 1.0
 # Scale by cap height, preserving tracking across label groups.
 cap=dict(label=.59,book=.53,number=.55,mono=.55)[face]
 s=size/cap
 t.scale=(s,s,s)
 if wide:
  bpy.context.view_layer.update()
  if t.dimensions.x>wide:t.scale.x*=wide/t.dimensions.x
 return t
def plate(parent,title,pos,w,ht,tint=INK,roundness=.04,dep=.02):
 # Rounded extruded tablet. Hand-built outline keeps the silhouette independent of thickness.
 r=min(roundness,ht*.48,w*.48)
 pts=[(sx*(w*.5-r)+r*cos(a),sy*(ht*.5-r)+r*sin(a)) for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for a in [(i+j/6)*pi/2 for j in range(7)]]
 n=len(pts)
 v=[(x,y,z) for z in (-dep/2,dep/2) for x,y in pts]
 f=[list(reversed(range(n))),list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 return mesh(title,v,f,pos,m(tint),parent)
def pill(p,word,pos,w,ht,bg=INK,fg=PAPER,face='label',title=None,sz=None):
 a=empty(title or 'Tag | '+word,pos,p)
 plate(a,word+' | enamel',(0,0,.011),w,ht,bg,ht*.235)
 typ(a,word,(0,0,.025),sz or ht*.555,fg,face,w*.91)
 return a
def fleet(parent,kind,pos,length,angle=-.98,name=None):
 a=empty(name or 'Model | '+kind,pos,parent)
 b=boats.make(kind,parent=a)
 b.rotation_euler.x=angle
 b.scale=(length,)*3
 b.location.z=.185*length*abs(sin(angle))+.006
 return a
def rod(p,name,a,b,r,col):
 a=Vector(a);b=Vector(b);d=b-a
 o=cyl(name,(a+b)/2,r,d.length,m(col),p)
 o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
 return o
def pin(p,pos,r,col=INK,thick=.015):
 return cyl('Porcelain pin',pos,r,thick,m(col),p)
def stroke(p,name,pts,weight,col):
 return curve(name,pts,weight,m(col),p)
def key(o,k,f,v,kind='BEZIER'):
 setattr(o,k,v);o.keyframe_insert(k,frame=f)
 for fc in o.animation_data.action.fcurves:
  if fc.data_path==k:
   kf=fc.keyframe_points[-1];kf.interpolation=kind
   if kind=='BEZIER':kf.handle_left_type=kf.handle_right_type='AUTO_CLAMPED'
def loc(o,*poses):
 for f,xyz in poses:key(o,'location',f,xyz)
def scl(o,*poses):
 for f,v in poses:key(o,'scale',f,tuple(v) if isinstance(v,(tuple,list,Vector)) else (max(.00001,v),)*3)
def on(o,f,d=13):
 scl(o,(f,0),(f+d,1))
def off(o,f,d=11):
 scl(o,(f,1),(f+d,0))
def tap(o,f,d=17,power=1.12):
 scl(o,(f,1),(f+d//2,power),(f+d,1))
def sweep(o,f,d,axis=0):
 v=[1,1,1];v[axis]=.0001;scl(o,(f,tuple(v)),(f+d,1))
def rim(p,r,col=HONEY,x=0,y=0,z=.016,weight=.009):
 return h.curve('Focus ring',[(x+r*cos(a*pi/24),y+r*sin(a*pi/24),z) for a in range(48)],weight,m(col),p,closed=True)
def labelboat(p,k,x,y,length,w,when=0):
 a=empty('Token | '+k,(x,y,0),p)
 pill(a,k.upper(),(0,0,.004),w,.238,PALETTE[k],PAPER,sz=.132)
 boat=fleet(a,k,(0,.236,.009),length)
 if when:on(a,when,14)
 return a

# Fade geometry as a single photographic layer, including its contact shadow.
# Only a true dimensional reveal ever needs to rotate a print.
def fade(parent,first,last,enter=False):
 assert first<last
 for ob in [parent,*parent.children_recursive]:
  if ob.type not in {'FONT','MESH','CURVE'}:continue
  if not enter and ob.get("dissolves") and not ob["dissolves"][-1]:continue
  seq=list(ob.get('dissolves',[]))+[first,last,int(enter)]
  ob['dissolves']=seq
  for frame,opacity in [(first,int(not enter)),(last,int(enter))]:
   ob.color[3]=opacity
   ob.keyframe_insert(data_path='color',index=3,frame=frame,group='Dissolve')
  for k in next(c for c in ob.animation_data.action.fcurves if c.data_path=='color' and c.array_index==3).keyframe_points:
   k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
  for frame,hidden in ([(first,True),(first+1,False)] if enter else [(last-1,False),(last,True)]):
   ob.hide_render=hidden
   ob.keyframe_insert('hide_render',frame=frame)
