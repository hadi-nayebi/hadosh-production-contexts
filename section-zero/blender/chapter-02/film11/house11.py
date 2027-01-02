"""One local orbit through the house neighborhood. All examples are original world-space bearings.
Names, drawings and wall samples remain separate from the voice and follow the shot.
"""
from illustrate6 import *
import illustrate6 as I
from clock11 import line
from mathutils import Matrix
from math import radians
from samples4 import Brush
br=ink['brick']; cool=(.32,.79,.93); ivory=(1.,.93,.74)
three=('villa','high-rise','townhouse')
C3=np.mean([foot(n)for n in three],axis=0)
C4=A.dest['brick'];M=foot('mansion')
def omit():
 for o in list(O):
  if o.type not in ['MESH','CURVE','FONT']:continue
  if o.name.startswith(('Material | R6 ','Wall • ','Type | cue larger','Type | cue smaller','Type | cue earlier','Type | cue later','Transfer | ','Type | keyidea shared again','Type | step brick','Travel trace | brick')):
   R.disable(o)
 # Old wood comparison and its question are retired. Reuse the wood bearing on the return only.
 for k in ['head','shaft']:
  R.alpha(O['arrow/step.wood/'+k],[(236,0),(247.25,0),(248.06,1),(249.,1)])
 R.alpha(O['Type | step wood'],[(239.5,0),(247.3,0),(248.06,1),(249.1,1)])
def orbit():
 # The view turns around the original house normal. Retain all keys outside this local move.
 frames=np.arange(F(168),F(243.95)+1)
 ps=tab(cam,'location',frames);qs=tab(cam,'rotation_quaternion',frames,4)
 P=[];Qout=[];prev=None
 for i,f in enumerate(frames):
  t=(f-1)/30
  w=float(smooth(t,168,177)*(1-smooth(t,235.59,244.14)))
  q=Q(qs[i]).normalized();v=V(ps[i]-H)
  u=Q(V(B[:,2]),radians(28-15*smooth(t,169,190)+25*smooth(t,185,219)+6*smooth(t,215,238)))
  fixed=Matrix((B@A.R.T).tolist()).to_quaternion()
  target=u@fixed
  radius=.238-.025*smooth(t,182,207)-.008*smooth(t,207,232)
  q1=q.slerp(target,w).normalized()
  if prev and q1.dot(prev)<0:q1.negate()
  pos=V(H)+q1@((q.inverted()@v).lerp(V((0.,0.,radius)),w))
  P.append(tuple(pos) if w else tuple(ps[i]));Qout.append(tuple(q1) if w else tuple(qs[i]));prev=q1
 import stage6
 stage6.camera_window('location',frames,P);stage6.camera_window('rotation_quaternion',frames,Qout)
 I.shot()
def spot(n,a,b,color=ivory,delta=(24,29),side='LEFT',fs=41):
 p=foot(n);orbitring(p,a,b,'pick '+n,color,14)
 return label(p,delta,n,color,a,b,fs,side)
def icon(p,n,a,b,col,scale):
 # Shared building curves, no flattened assets.
 idx=D.HOMES.index(n);node=fresh('drawing '+n,p=p);node.scale=(scale,scale,scale*.22);node.location=(0,-11,0)
 for k in ('rim','line','gold','detail'):
  ob=fresh('view '+n+' '+k,O[f'Home {idx:02} | '+k].data,p=node)
  ob.color=(*(gold if k=='gold' else tuple(np.array(col)*(.33 if k=='rim' else 1.))),1.)
  fade(ob,a,b)
 return node
def boat(x,y,n,a,b,col):
 p=plane(None,'echo '+n,(x,y),a,b)
 for k in ('rim','line','gold','detail'):
  ref=O.get('Recall drawing | '+n+' • '+k) or O['Wire boat | '+n+' | '+k]
  o=fresh('boat '+n+' '+k,ref.data,p=p)
  o.color=(*(gold if k=='gold' else col),1);o.scale=(1.42,1.42,.38)
  fade(o,a,b)
 caption(p,n,col,a,b,39,offset=(0,-84,2))
def pin(n,a,b,p,col,r=.00115):
 o=dot('pin '+n,a,b,p,r);o.color=(*col,1.)
 return o
def glide(o,p,q,a,b):
 fs=np.arange(F(a),F(b)+1)
 vector(o,'location',fs,p+smooth((fs-1)/30,a,b)[:,None]*(q-p))
def move_anchor(ob,q1,q2,a,b,t0,t1):
 fs=np.arange(F(a),F(b)+1)
 base=tab(ob,'location',fs)
 apply(ob,'location',fs,base+smooth((fs-1)/30,t0,t1)[:,None]*(q2-q1))
def anchored_label(start,stop,points,delta,name,col,size,align):
 # Use the same perspective as the scene, including during the copy's travel.
 fs=np.arange(F(start),F(stop)+1);ix=fs-F(168)
 qs=I.Q0[ix];ps=I.P0[ix]
 o=fresh('guide '+name);o.rotation_mode='QUATERNION';o.empty_display_size=.0005
 z=np.array([-(Q(r).normalized().inverted()@(V(pt)-V(p))).z for r,p,pt in zip(qs,ps,points)])
 unit=36./(35.*1280);x,y=delta
 pos=[tuple(V(pt)+Q(r).normalized()@V((x*d*unit,y*d*unit,d*unit*4)))for r,d,pt in zip(qs,z,points)]
 vector(o,'scale',fs,np.repeat((z*unit)[:,None],3,axis=1));vector(o,'location',fs,pos);vector(o,'rotation_quaternion',fs,qs)
 return caption(o,name,col,start,stop,size,align)
def opening():
 # One family of five names emerges from the moving cluster rather than a 12-item legend.
 marks=[('cabin',172.05,(-25,14),'RIGHT'),('cottage',173.07,(19,53),'LEFT'),('villa',174.25,(22,48),'LEFT'),('mansion',175.32,(33,9),'LEFT'),('cave',177.51,(-27,4),'RIGHT')]
 for n,a,d,al in marks:
  spot(n,a,182.74,cream,d,al)
  x,y={'cabin':(152,179),'cottage':(152,322),'villa':(1124,174),'mansion':(1124,335),'cave':(152,498)}[n]
  p=plane(None,'neighbor '+n,(x,y),a,182.58)
  icon(p,n,a,182.58,pale,1.67)
  if n=='cave':
   light=pin('shelter',178.28,182.42,foot(n),gold,.00115)
   for j in range(3):m.keys(light,'scale',j,[(178.3,.0007),(179.1,.0014),(179.8,.0009),(180.7,.00142),(182.3,.00078)])
 # House survives from the approach and becomes the origin of our comparison.
 orbitring(H,170.65,241.48,'reference',gold,16,.87)
 pin('whole neighborhood',170.68,241.45,H,cream,.00113)
 label(H,(-36,4),'house',cream,170.78,241.53,46,'RIGHT')
 a=line(3)-.08;b=line(4)+.04
 p=plane(None,'phrase',(640,75),a,b)
 o=caption(p,'house',cream,a,b,59)
 fs=np.arange(F(a+1.18),F(a+2.05)+1)
 channel(o,'location',0,list(zip(fs,60*smooth((fs-1)/30,a+1.18,a+2.05))))
 caption(p,'brick',br,a+1.88,b,59,offset=(-79,0,1))
 caption(p,'?',gold,a+2.52,b,59,offset=(152,0,1))
 for start,end,title,n1,n2 in [(187.48,189.84,'SIZE','hut','palace'),(189.84,192.58,'ERA','cave','high-rise')]:
  # The same examples furnish the size and era comparisons. No additional axis score.
  for j,n in enumerate([n1,n2]):
   a=start+.08*j;b=end
   p=plane(None,'comparison '+n,(182,211+259*j),a,b)
   home(p,n,a,b,cream,1.08 if n=='hut' else 1.7,1,41)
   orbitring(foot(n),a,b,n,cream,16)
  label(None,(182,89),title,gold,start,end,38)
  dashed(start,end,181,338,9,True)
 boat(164,216,'houseboat',192.52,195.86,cool)
 boat(164,464,'cutter',192.84,195.91,pale)
def dashed(a,b,x,y,count,vertical=False):
 brush=Brush();fr=((0,0,0),(1,0,0),(0,1,0))
 for i in range(count):
  t=(i-(count-1)*.5)*10.
  if vertical:brush.line(fr,[(0,t-2.7),(0,t+2.7)],1.7)
  else:brush.line(fr,[(t-2.7,0),(t+2.7,0)],1.7)
 ob=fresh('guide dashes',brush.mesh('comparison',O['Home 01 | detail'].active_material),p=plane(None,'comparison guide',(x,y),a,b))
 ob.color=(*gold,1);fade(ob,a,b,.78)
def sample(n,j,a,b,reveal):
 y=118+156*j
 p=plane(None,'compare '+n,(106,y),a,b)
 home(p,n,a,b,pale,1.21,1.,38)
 sw=plane(None,'wall '+n,(261,y),reveal,b)
 return wall6.wall(s,sw,'Study 11 • '+n,n,133,94,F(reveal),F(b))
def estimate():
 # Three examples first, never four before the viewer has guessed.
 for j,n in enumerate(three):
  a=[196.27,197.37,204.63][j];show=[198.3,199.31,205.3][j]
  sample(n,j,a,241.06,show)
  xy=[(30,34),(25,-39),(26,30)][j]
  spot(n,a,210.98,cream,xy,'LEFT',40)
  p=foot(n);o=pin('average '+n,210.13,215.23,p,br,.00138)
  glide(o,p,C3,211.23,214.5)
 # Re-establish the first mean by drawing only the copies inward.
 for n in D.HOMES:
  p=foot(n);o=pin('all '+n,216.8,219.63,p,pale,.00091)
  glide(o,p,H,217.09,219.23)
 pivot=pin('three to four',214.07,241.7,C3,cream,.00148)
 glide(pivot,C3,C4,238.83,240.55)
 circle=orbitring(C3,214.07,241.65,'brick center',br,16)
 move_anchor(circle.parent,C3,C4,214.07,241.65,238.83,240.55)
 tx=label(C3,(0,55),'brick house',cream,219.85,241.28,45)
 move_anchor(tx.parent,C3,C4,219.85,241.28,238.83,240.55)
 # Do not color, texture, or classify the mansion before the answer.
 sample('mansion',3,231.36,241.32,line(11))
 label(None,(261,588),'?',cream,231.89,line(11),66)
 spot('mansion',231.32,240.5,ivory,(27,-17),'LEFT',42)
 fourth=pin('fourth',231.55,240.76,M,cream,.00116)
 for j in range(3):m.keys(fourth,'color',j,[(231.55,cream[j]),(238.3,cream[j]),(238.68,br[j])])
 glide(fourth,M,C4,238.83,240.55)
 # One exact arrow, including the slight relaxation of the estimate after the reveal.
 fs=np.arange(F(219.95),F(243.68)+1);ts=(fs-1)/30
 d=C3-H+smooth(ts,238.83,240.55)[:,None]*(C4-C3)
 growth=.003+.997*smooth(ts,220.03,222.42)
 length=np.linalg.norm(d,axis=1)
 for part in ['shaft','head']:
  shaft=part=='shaft'
  o=fresh('estimate '+part,O['arrow/step.brick/'+part].data);o.rotation_mode='QUATERNION'
  vector(o,'rotation_quaternion',fs,[tuple(arrows.orient(v,None)) for v in d])
  o.color=(*br,1.)
  fade(o,219.95,243.68,1.,.29,.5)
  r=(.00045 if shaft else .0016)*np.minimum(growth*4,1)
  h=(length-.00515 if shaft else .00515)*growth
  vector(o,'scale',fs,np.column_stack((r,r,h)))
  if shaft:o.location=V(H)
  else:vector(o,'location',fs,H+d*growth[:,None])
 tx=label((H+C3)/2,(0,-38),'brick',br,222.77,241.35,43)
 move_anchor(tx.parent,(H+C3)/2,(H+C4)/2,222.77,241.35,238.83,240.55)
def colors():
 for n in D.HOMES:
  for part in ['head','shaft']:
   o=O['arrow/home.'+n+'/'+part];orig=vals(o,'color',F(169.67),4)
   target=tuple(orig[:3])if n!='mansion' else cool
   on=1 if part=='head' else .85;silent=.28 if part=='head' else .115
   selected=n in three
   def c(shade,opacity):return (*shade,opacity)
   rows=[(169.67,orig),(171.12,c(target,.8)),(172.05,c(target,.58))]
   for k,ts in [('cabin',172.34),('cottage',173.34),('villa',174.65),('mansion',175.8),('cave',178.05)]:
    if n==k:rows.extend([(ts-.23,c(target,.61)),(ts+.23,c(target,1)),(ts+.85,c(target,1))])
   rows.append((182.69,c(target,.81)))
   for a,b,family in [(187.52,189.53,('hut','palace')),(189.91,192.19,('cave','high-rise'))]:
    val=c(cream,1) if n in family else c(target,.27)
    rows.extend([(a+.12,val),(b,val)])
   rows.extend([(192.9,c(target,.92)),(196,c(cool,.58))])
   if selected:
    first=[196.34,197.48,204.7][three.index(n)]
    rows +=[(first,c(cool,.48)),(first+.5,c(cream,.98)),(max(203.1,first+.6),c(cream,1)),(max(203.55,first+.97),c(br,1)),(210.35,c(br,1)),(211.94,c(br,.29)),(214.62,c(br,.21))]
   else:rows+=[(197.5,c(cool,.28)),(214.63,c(cool,.26))]
   shade=br if selected else cool
   rows +=[(216.34,c(shade,.61)),(219.4,c(shade,.4)),(220.9,c(shade,.145 if not selected else .000001)),(230.32,c(shade,.17 if not selected else .000001))]
   if selected:rows +=[(240.55,c(br,.000001))]
   if n=='mansion':rows.extend([(231.46,c(cream,.035)),(238.3,c(cream,.035)),(238.71,c(br,.96)),(240.63,c(br,.35))])
   g=next(k for k in D.GROUPS if n in D.GROUPS[k])
   rows+=[(241,c(br,.11)if g=='brick'else c(cool,.19)),(242.8,c(ink[g],.65)),(244.4,c(ink[g],.59))]
   tint(o,rows)
def install():
 omit();ease_return();orbit();opening();colors();estimate();departure()
def ease_return():
 # Retime position, orientation, focal length and both shifts together.
 # Ease the two inherited rate changes on the way back to the large grid.
 for owner,fields in [(cam,['location','rotation_quaternion']),(cam.data,['lens','shift_x','shift_y'])]:
  for fc in owner.animation_data.action.fcurves:
   if fc.data_path not in fields:continue
   pts=fc.keyframe_points
   sel=[i for i,k in enumerate(pts)if 7400<=k.co.x<=7510]
   ts=np.array([pts[i].co.x for i in sel])
   w=np.array([1,2,3,4,5,6,5,4,3,2,1])/36.
   for j,t in enumerate(ts):
    if not 7422<t<7488:continue
    k=pts[sel[j]]
    assert k.interpolation=='LINEAR'
    fade=smooth(t,7422,7438)*(1.-smooth(t,7472,7488))
    k.co.x=t+fade*(w@ts[j-5:j+6]-t)
   fc.update()
def plate(name,xy,a,b):
 p=fresh('echo '+name);p.empty_display_size=.001;p.rotation_mode='QUATERNION'
 fs=np.arange(F(a),F(b)+1);q=I.Q0[fs-F(168)];eye=I.P0[fs-F(168)]
 optics=cam.data
 def param(field):
  k=curve(optics,field,0)
  return np.array([k.evaluate(int(f))for f in fs]) if k else np.full(len(fs),getattr(optics,field))
 scale=.115*optics.sensor_width/1280/param('lens')
 x,y=xy;xs=(x-640+1280*param('shift_x'))*scale;ys=(360-y+1280*param('shift_y'))*scale
 vector(p,'scale',fs,np.repeat(scale[:,None],3,axis=1))
 vector(p,'rotation_quaternion',fs,q)
 vector(p,'location',fs,[tuple(V(v)+Q(r).normalized()@V((x,y,-.115)))for v,r,x,y in zip(eye,q,xs,ys)])
 return p
def departure():
 # Move the actual brick concept along the inferred direction. Match its later
 # spherical direction exactly and keep the physical join at the head's base.
 for part in ('head','shaft'):R.disable(O['arrow/step.brick/'+part])
 start=240.51; end=253.30
 fs=np.arange(F(start),F(end)+1);t=(fs-1)/30
 travel=smooth(t,243.63,245.89)
 # A faster increase in scale as we leave the local neighborhood.
 zoom=smooth(t,242.01,244.34)
 base=H+travel[:,None]*(C-H)
 h=O['arrow/concept.brick/head'];rod=O['arrow/concept.brick/shaft']
 head_exit=vals(h,'location',fs[-1])
 v=C4-H;length=np.linalg.norm(v);unit=v/length
 assert np.linalg.norm(np.cross(unit,head_exit-C))<.00001
 final=np.linalg.norm(head_exit-C)
 span=length+(.299-length)*zoom+(final-.299)*travel
 tip=base+span[:,None]*unit
 hh=.00515+(.056-.00515)*zoom+(vals(h,'scale',fs[-1])[2]-.056)*travel
 for ob,xyz in [(h,tip),(rod,base)]:
  for k in ['hide_render','hide_viewport']:
   fc=curve(ob,k,0);pts=fc.keyframe_points
   key=next(q for q in pts if 7450<=q.co.x<=F(end))
   key.co.x=float(fs[0]);fc.update()
  apply(ob,'location',fs,xyz)
  q=arrows.orient(unit,None)
  if q.dot(Q(vals(ob,'rotation_quaternion',fs[-1],4)))<0:q.negate()
  fixed(ob,'rotation_quaternion',fs,tuple(q))
  enter=.0016 if ob==h else .00045
  mid=.02 if ob==h else .0066
  radius=enter+zoom*(mid-enter)+(vals(ob,'scale',fs[-1])[0]-mid)*travel
  apply(ob,'scale',fs,np.column_stack((radius,radius,hh if ob==h else span-hh)))
  last=vals(ob,'color',fs[-1],4)
  apply(ob,'color',fs,np.column_stack((np.array(br)+travel[:,None]*(last[:3]-br),smooth(t,240.69,241.26))))
 anchored_label(241.12,253.21,tip[F(241.12)-fs[0]:F(253.21)-fs[0]+1],(23,14),'brick',br,46,'LEFT')
 # Guided return to the common origin. One scene. No copy of the camera.
 label(C,(0,-42),'common origin',cream,245.54,248.05,38)
 for group,names,x,yy,a,b in [
  ('wood',('cabin','cottage'),122,95,246.86,251.98),
  ('stone',('cave','castle'),1135,95,248.27,252.52)]:
  for j,n in enumerate(names):
   start=a+.25*j
   p=plate('echo '+n,(x-43,yy+116*j-6),start,b)
   home(p,n,start,b,pale,1.03,1.,32)
   sw=plate('material '+n,(x+53,yy+116*j-6),start+.26,b)
   wall6.wall(s,sw,'Study 11 • '+n,n,90,53,F(start+.26),F(b))
