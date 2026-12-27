"""Lettering and wire drawings for the four groups and the near and far views."""
from fleet import *
from mathutils import Euler
from bisect import bisect_right
M={};offsets={};focal={}
FPX=1280*35/36
def sample():
 import camera06 as view
 # Cache points for type only. The diagram and its axes are built in the fixed film frame.
 for f in sorted(set(range(1,end+1,6))|set(range(1340,1893))|{end}):
  n,d,k,xy,target=view.shot(f)
  a,q=view.camera_pose(f)
  M[f]=Matrix.Translation(a)@q.to_matrix().to_4x4()
  offsets[f]=tuple(xy)
  focal[f]=k
 sc.frame_set(1)
def world(x,y,z,f):
 f=min(M,key=lambda a:abs(f-a));m=M[f];u,v=offsets[f];k=focal[f]
 return m@V(((x-u)*z/k,(v-y)*z/k,-z))
def place(root,tracks,depth=.080):
 times=[p[0] for p in tracks]
 def seek(f):
  j=min(len(tracks)-2,max(0,bisect_right(times,f)-1))
  a,x,y=tracks[j];b,u,v=tracks[j+1];t=smooth((f-a)/(b-a))
  cx,cy=offsets[f]
  return V(((x+(u-x)*t-cx)*depth/FPX,(cy-y-(v-y)*t)*depth/FPX,0))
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
def tag(name,x,y,h,col,a,b,track=None,leader=None,side=-1,type_scale=None,baseline=0):
 face=ob(name);bb=[V(v) for v in face.bound_box]
 width=max(v.x for v in bb)-min(v.x for v in bb);height=max(v.y for v in bb)-min(v.y for v in bb)
 # Letter-height matching distorts actual type size when one word has a
 # descender. Use a common font scale and a real baseline for paired captions.
 factor=type_scale/face.data.size if type_scale else h/height
 w=width*factor
 ctrl=empty('Lettering | '+name,g='04 • Lettering');place(ctrl,track or [(a-17,x,y),(b,x,y)])
 mount=empty('Entry | '+name,g='04 • Lettering');mount.parent=ctrl;pop(mount,a,b)
 solid(face,(*col[:3],1));face.parent=mount;face.location=-sum(bb,V())*(factor/8);face.scale=(factor,)*3
 if type_scale:
  face.data=face.data.copy()
  face.data.align_y='TOP_BASELINE'
  face.data.offset_y=0.
  face.location.y=-baseline
 reveal(face,a,b)
 print('LABEL',name,round(w,1),x,y,('em',type_scale) if type_scale else ('height',h),flush=True)
 if leader:
  edge=empty('Label edge | '+name);edge.parent=mount;edge.location.x=side*(w*.5+13)
  if name.startswith('Follow '):
   # Match the two leaders to one body size as the selector view
   # settles. The original locked selector shot ends before this cue.
   target=44./face.data.size
   times=[(1010,factor),(1080,target)]
   vec(face,'scale',[(f,(q,)*3) for f,q in times])
   vec(face,'location',[(f,-sum(bb,V())*(q/8)) for f,q in times])
   keys(edge,'location',0,[(f,side*(width*q*.5+13)) for f,q in times])
  line=add(ob('Shaft | canoe').copy(),'04 • Lettering');line.name='Leader | '+name
  solid(line,(*col[:3],1.))
  shaft(line,leader,edge,[(a,.000117 if b<1450 else (.000118 if a==1931 else .000077)),(b,.000117 if b<1450 else .000119)])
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
 pop(root,start,finish,width*z/focal[min(M,key=lambda f:abs(f-origin))]/w)
 if start>=1084:
  # Give the comparison plates and the close-up a constant reading size.
  mount=empty('Illustration mount | '+name+str(start))
  place(mount,[(start-19,x,y),(finish,x,y)])
  root.parent=mount;root.location=(0,0,0)
  vec(root,'rotation_quaternion',[(f,Euler((-.085,i,0)).to_quaternion()) for f,i in [(start-16,-turn),(finish,turn)]])
  pop(root,start,finish,width/w)
 for part in parts:
  child=add(part.copy(),'05 • Wire fleet');child.name='Illustration | '+name+' '+str(start)+' '+part.name.split(' | ')[1]
  if child.animation_data:child.animation_data_clear()
  rgb=tuple(part.color[:3])
  solid(child,(*rgb,1));child.parent=root;child.location=-sum(bb,V())/8
  reveal(child,start,finish)
def install(tips,local,far,mean,house):
 tea=(.23,1,.79);blue=(.39,.8,1.);gold=(1,.61,.16);ivory=(1,.89,.62)
 for k,x,co,role,time,side in [('houseboat',283,tea,'a home',215,1),('cutter',1020,blue,'patrol',277,-1)]:
  tag('ID '+k,x,580,20,co,76 if side>0 else 90,407,leader=tips[k],side=side,type_scale=41,baseline=9)
  drawing(k,201,(202 if side>0 else 1078,337,.159),224,84 if side>0 else 103,394,335)
  tag('Role '+k,202 if side>0 else 1078,453,34,gold,time,394,type_scale=62,baseline=14)
 tag('Follow houseboat',1030,270,23,tea,649,1335,[(632,1016,564),(750,1040,600),(800,1039,565),(838,951,385),(882,1011,274),(1230,1011,274),(1335,1011,274)],tips['houseboat'],-1)
 tag('Follow cutter',1030,430,23,blue,655,1334,[(638,986,468),(790,1018,406),(838,1164,418),(893,935,460),(1334,935,460)],tips['cutter'],-1)
 for i,(x,y) in enumerate([(190,348),(190,628),(1090,628),(1090,430)]):
  tag('Use '+str(i),x,y,20,spec['group_colors'][i],spec['group_cues'][i],1325,type_scale=31,baseline=5)
 for k,x,y,size,a in [('carrack',190,246,185,1084),('kayak',190,574,189,1140),('cutter',1090,549,156,1176),('houseboat',1090,355,158,1301),('liner',1090,109,173,1241)]:
  drawing(k,1230,(x,y,.137),size,a,1325,1300)
 tag('Voyage',1090,180,20,tea,1241,1325,type_scale=31,baseline=5)
 drawing('houseboat',1530,(1094,179,.253),178,1455,1640,335,.105)
 for k in ['houseboat','cutter','liner','kayak','carrack']:
  for part in ('detail','line','gold','rim'):
   bpy.data.objects.remove(ob(k+' | '+part),do_unlink=True)
 import camera06 as view
 def local_xy(f):
  n,d,k,shift,aim=view.shot(f)
  delta=O-aim
  xy=view.uv(n,delta)*(k/(d-delta.dot(n)))
  return V((shift.x+xy.x,shift.y-xy.y))
 dest=[];label=[]
 for f in range(1340,2217,2):
  n,d,k,shift,aim=view.shot(f)
  if f<=2065:x,y=local_xy(f)
  else:
   # Keep the original arrow's caption clear of the departing fleet.
   # Ease alongside the shaft when the far tip leaves the frame.
   ramp=smooth((f-2065)/54)
   x=879.7+49*ramp
   y=440.9+126*ramp-85*smooth((f-2121)/85)
  if f<=1640:
   u=V(spec['chosen_tips']['houseboat'])-aim
   xy=view.uv(n,u)*(k/(d-u.dot(n)))
   dest.append((f,shift.x+xy.x+111,shift.y-xy.y-18))
  if f>=1440:
   u=smooth((f-1660)/130)
   label.append((f,x+137-18*u+16*smooth((f-2028)/37),y+73-32*u))
 tag('Destination',1090,133,23,tea,1360,1640,track=dest)
 tag('Boatness',620,168,29,gold,1458,2204,track=label)
 anchors=[(f,view.shot(f)[3].x,view.shot(f)[3].y+62) for f in range(1690,2051,3)]
 tag('Common origin',246,644,24,ivory,1718,2050,track=anchors)
 track=[]
 for f in range(1914,2188,2):
  # Follow the height of the actual target. Give its twelve homes room
  # to open in the plane before the caption yields to the drawings.
  u=smooth((f-2065)/187)
  track.append((f,393-80*smooth((f-2124)/63),85+277*u))
 tag('House',393,85,38,gold,1931,2187,track=track)
 sc.frame_set(1)
