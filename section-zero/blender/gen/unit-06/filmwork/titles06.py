"""Lettering and wire drawings for the four groups and the near and far views."""
from fleet import *
from mathutils import Euler
from bisect import bisect_right
M={}
FPX=1280*35/36
def sample():
 # Cache points for type only. The diagram and its axes are built in the fixed film frame.
 for f in sorted(set(range(1,end+1,6))|{end}):
  sc.frame_set(f);M[f]=sc.camera.matrix_world.copy()
 sc.frame_set(1)
def world(x,y,z,f):
 m=M[min(M,key=lambda a:abs(f-a))]
 return m@V(((x-640)*z/FPX,(360-y)*z/FPX,-z))
def place(root,tracks,depth=.080):
 times=[p[0] for p in tracks]
 def seek(f):
  j=min(len(tracks)-2,max(0,bisect_right(times,f)-1))
  a,x,y=tracks[j];b,u,v=tracks[j+1];t=smooth((f-a)/(b-a))
  return V(((x+(u-x)*t-640)*depth/FPX,(360-y-(v-y)*t)*depth/FPX,0))
 root.parent=sc.camera
 for i in range(2):
  keys(root,'location',i,[(f,seek(f)[i])for f in M if times[0]-7<=f<=times[-1]+7])
 root.scale=(depth/FPX,)*3
 d=root.driver_add('location',2).driver;d.type='SCRIPTED'
 v=d.variables.new();v.name='lens';v.type='SINGLE_PROP';v.targets[0].id_type='CAMERA'
 v.targets[0].id=sc.camera.data;v.targets[0].data_path='lens'
 d.expression='-lens*'+repr(depth/35)
def pop(o,a,b,scale=1.):
 vec(o,'scale',[(f,(scale*q,)*3) for f,q in [(a-17,.03),(a,1.08),(a+6,.957),(a+11,1.028),(a+17,.99),(a+23,1),(b-12,1),(b,.9)]])
def reveal(o,a,b,l=1.):
 visible(o,[(a-16,b-1)])
 alpha(o,[(a-17,0),(a-7,l),(b-12,l),(b,0)])
def tag(name,x,y,h,col,a,b,track=None,leader=None,side=-1):
 face=ob(name);bb=[V(v) for v in face.bound_box]
 width=max(v.x for v in bb)-min(v.x for v in bb);height=max(v.y for v in bb)-min(v.y for v in bb)
 factor=h/height;w=width*factor
 ctrl=empty('Lettering | '+name,g='04 • Lettering');place(ctrl,track or [(a-17,x,y),(b,x,y)])
 mount=empty('Entry | '+name,g='04 • Lettering');mount.parent=ctrl;pop(mount,a,b)
 solid(face,(*col[:3],1));face.parent=mount;face.location=-sum(bb,V())*(factor/8);face.scale=(factor,)*3
 reveal(face,a,b)
 print('LABEL',name,round(w,1),x,y,h,flush=True)
 if leader:
  edge=empty('Label edge | '+name);edge.parent=mount;edge.location.x=side*(w*.5+13)
  line=add(ob('Shaft | canoe').copy(),'04 • Lettering');line.name='Leader | '+name
  solid(line,(*col[:3],1.))
  shaft(line,leader,edge,[(a,.000117),(b,.000117)])
  alpha(line,[(a-10,0),(a+2,.85),(b-12,.85),(b,0)]);visible(line,[(a-9,b-1)])
 return ctrl
def drawing(name,origin,px,width,start,finish,source_frame,turn=.16):
 # These miniature wire hulls sit in the scene at the keyed view's resting position.
 sc.frame_set(source_frame)
 parts=[ob(name+' | '+p) for p in ('detail','line','gold','rim')]
 bb=[V(v)for v in parts[-1].bound_box];w=max(x.x for x in bb)-min(x.x for x in bb)
 root=empty('Illustration | '+name+str(start),g='05 • Wire fleet')
 x,y,z=px;root.location=world(x,y,z,origin)
 q=M[min(M,key=lambda f:abs(f-origin))].to_quaternion()
 root.rotation_mode='QUATERNION'
 vec(root,'rotation_quaternion',[(f,q@Euler((-.085,i,0)).to_quaternion())for f,i in [(start-16,-turn),(finish,turn)]])
 pop(root,start,finish,width*z/FPX/w)
 for part in parts:
  child=add(part.copy(),'05 • Wire fleet');child.name='Illustration | '+name+' '+str(start)+' '+part.name.split(' | ')[1]
  if child.animation_data:child.animation_data_clear()
  rgb=tuple(part.color[:3])
  solid(child,(*rgb,1));child.parent=root;child.location=-sum(bb,V())/8
  reveal(child,start,finish)
def install(tips,local,far,mean,house):
 tea=(.23,1,.79);blue=(.39,.8,1.);gold=(1,.61,.16);ivory=(1,.89,.62)
 for k,x,co,role,time,side in [('houseboat',283,tea,'a home',215,1),('cutter',1020,blue,'patrol',277,-1)]:
  tag('ID '+k,x,580,20,co,76 if side>0 else 90,407,leader=tips[k],side=side)
  drawing(k,201,(202 if side>0 else 1078,337,.159),224,84 if side>0 else 103,394,335)
  tag('Role '+k,202 if side>0 else 1078,453,36 if side>0 else 27,gold,time,394)
 tag('Follow houseboat',1020,225,20,tea,865,1343,[(848,1043,261),(918,1050,227),(1344,1050,227)],tips['houseboat'],-1)
 tag('Follow cutter',1042,537,20,blue,869,1343,[(852,1045,523),(914,1045,527),(1344,1045,527)],tips['cutter'],-1)
 for i,(x,y) in enumerate([(173,237),(175,466),(1090,575),(1086,302)]):
  tag('Use '+str(i),x,y,20,spec['group_colors'][i],spec['group_cues'][i],1341)
 for k,x,y,size,a in [('carrack',173,331,187,1084),('kayak',178,548,188,1140),('cutter',1090,634,151,1176),('houseboat',1085,397,198,1301),('liner',647,214,179,1241)]:
  drawing(k,1230,(x,y,.137),size,a,1341,1300)
 tag('Voyage',645,290,20,tea,1241,1341)
 drawing('houseboat',1530,(1066,323,.104),203,1463,1635,335,.105)
 for k in ['houseboat','cutter','liner','kayak','carrack']:
  for part in ('detail','line','gold','rim'):
   bpy.data.objects.remove(ob(k+' | '+part),do_unlink=True)
 tag('Destination',1050,180,20,tea,1362,1676,track=[(1345,1050,217),(1465,1070,181),(1676,1072,198)],leader=tips['houseboat'],side=-1)
 tag('Boatness',452,504,33.4,gold,1472,1701,track=[(1455,439,505),(1625,439,505),(1701,603,540)],leader=local,side=1)
 tag('Common origin',231,574,33.4,ivory,1892,1962)
 tag('House',1046,145,40,gold,1931,2098,leader=house,side=-1)
 sc.frame_set(1)
