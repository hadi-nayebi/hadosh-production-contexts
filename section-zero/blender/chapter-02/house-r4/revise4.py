"""Rehearsal on the Chapter 2 A scene. Reuse the house paths, drawings,
local and departing bearings and the native camera. Supply the new comparison
in property coordinates. Must run once on the unmodified R3 scene.
"""
from pathlib import Path
import sys,json,hashlib,subprocess
p=Path(__file__).resolve().parent
sys.path[:0]=[str(p),str(p/'r2')]
import bpy,numpy as np
from mathutils import Vector as V
import materials as m, samples4 as samples, motion, arrows, r4data as D
from layout4 import B,XY,XYZ,FINAL,T,old
from animate import channel,visible,vector
s=bpy.context.scene; O=s.objects; F=m.tick; H=motion.H
def fc(o,k,i):
 if o.animation_data and o.animation_data.action:return o.animation_data.action.fcurves.find(k,index=i)
def remove(o,k,i=0):
 c=fc(o,k,i)
 if c:o.animation_data.action.fcurves.remove(c)
def disable(o):
 for k in ('hide_render','hide_viewport'):
  remove(o,k)
  setattr(o,k,True)
def get(o,k,i,f):
 c=fc(o,k,i)
 return c.evaluate(f) if c else getattr(o,k)[i]
def replace(o,k,i,a,b,t,v):
 c=fc(o,k,i)
 if c:
  pts=c.keyframe_points;z=np.empty((len(pts),2),np.float32);pts.foreach_get('co',z.ravel())
  remove(o,k,i)
 else:
  z=np.asarray([[1,getattr(o,k)[i]],[13000,getattr(o,k)[i]]])
 rows=np.vstack((z[z[:,0]<a-.01],np.column_stack((t,v)),z[z[:,0]>b+.01]))
 assert np.min(np.diff(rows[:,0]))>0,(o.name,k,i)
 channel(o,k,i,rows)
def edit(o,k,i,pairs):
 t,v=zip(*pairs)
 t=list(map(F,t));replace(o,k,i,t[0],t[-1],t,v)
def alpha(o,rows):edit(o,'color',3,rows)
def ease(x):
 x=np.clip(x,0,1);return x*x*(3.-2.*x)
def retime():
 # The middle changes length. The entrance, downstream travel and
 # nonvisual interruptions are left on the original timebase.
 anchors=[(0,0),(184.35,184.35),(187.7,185.8),(198.6,186.37),(204.1,189.45),
 (204.63,202.55),(206.5,205.5),(210.2,215.9),(214.3,219.95),(215.05,221.1),
 (216.5,227.7),(216.67,228.34),(217.77,230.23),(218.3,231.03),(218.9,232.06),
 (219.4,233.46),(220.14,236.94),(221.7,240.2),(228.8,250),(229,250.2),(400,421.2)]
 x,y=np.array(anchors).T*30+1
 def warp(x0):return np.interp(x0,x,y)
 for action in bpy.data.actions:
  for c in action.fcurves:
   q=c.keyframe_points
   if not len(q) or q[-1].co.x<=x[1]:continue
   z=np.empty((len(q),2),np.float32)
   for field in ('co','handle_left','handle_right'):
    q.foreach_get(field,z.ravel());z[:,0]=warp(z[:,0]);q.foreach_set(field,z.ravel())
   c.update()
 for marker in list(s.timeline_markers):
  if 4261<=marker.frame<=7470 and marker.name.startswith(('VO •','B0')):s.timeline_markers.remove(marker)
  else:marker.frame=round(float(warp(marker.frame)))
 for row in json.loads((p/'rev/cues4.json').read_text()):s.timeline_markers.new('VO • '+row['text'][:48],frame=F(row['start']))
 return lambda t:float((warp(F(t))-1)/30)

def stationary(name,loc):
 o=m._new(s,'R4 '+name,None,'Drawing');o.location=V(loc)
 return o
def newpath(name,fs,loc):
 o=stationary(name,loc[0]);vector(o,'location',fs,loc)
 return o
def show(o,start,end):
 disable(o);visible(o,[(F(start),F(end))])
def run():
 warp=retime()
 for o in O:
  if o.name.startswith(('Level ','Type | level ','Type | score ','Type | reading ','Type | pair cabin','Type | pair hut','Type | Size','Type | Era','Type | Third axis','Type | cabin question','Word light 7 28.54','Timber at cabin','Word to material','Read wood ','Match ','Find hut','Find cabin','Compare hut','Compare cabin','Material | Find ','Type | local wood','Type | local stone','Type | local brick','Material | around castle','Material | around townhouse','Material | around bungalow','Material | around cottage','Material | bungalow','Material | cottage','Material | castle','Material | townhouse')):disable(o)
 s.frame_set(F(210))
 kmap={n:k for k,v in D.GROUPS.items() for n in v}
 tips={};ft={};colors={}
 a=F(186.1); b=F(247.54);fs=np.arange(a,b+1);t=(fs-1)/30
 u=ease((t-186.47)/2.94)[:,None]
 rise=ease((t-202.53)/2.92)[:,None]
 rel=ease((t-216.1)/3.8)[:,None]
 for i,n in enumerate(D.HOMES):
  head,shaft,bend=[O['arrow/home.'+n+'/'+k] for k in ('head','shaft','bend')]
  ori=np.array([get(head,'location',j,a) for j in range(3)])-H
  qxy,qxyz,qmat=[B@arr[i]for arr in (XY,XYZ,FINAL)]
  loc=H+ori+u*(qxy-ori)+rise*(qxyz-qxy)+rel*(qmat-qxyz)
  tips[n]=newpath('point '+n,fs,loc)
  ft[n]=stationary('foot '+n,H+qxy)
  colors[n]=tuple(get(head,'color',j,F(196))for j in range(3))
  lengths=np.array([get(head,'scale',2,int(f)) for f in fs])
  norms=np.linalg.norm(loc-H,axis=1)
  lengths=np.minimum(norms*.39,lengths)
  zaxis=(loc-H)/norms[:,None]
  prior=None;rots=[]
  for v in zaxis:
   prior=arrows.orient(v,prior)
   rots.append(list(prior))
  rots=np.asarray(rots)
  for o in (head,shaft):
   rot0=np.array([get(o,'rotation_quaternion',j,a) for j in range(4)])
   r1=rots*(1 if np.dot(rot0,rots[0])>=0 else -1)
   for j in range(4):replace(o,'rotation_quaternion',j,a,b,fs,r1[:,j])
   prop=lengths if o==head else norms-lengths
   replace(o,'scale',2,a,b,fs,prop)
   pair=n in ('cabin','villa');wood=n in D.GROUPS['wood']
   aa=[(184.2,get(o,'color',3,F(184.2))),(185.15,1 if pair else .43),(189.35,1 if pair else .31),
       (191,1 if pair else .20),(205.42,1 if pair else .20),(206.76,.83),(215.6,.88),(219.8,.98),
       (220.99,.99 if wood else .26),(229.25,.99 if wood else .26),(230.55,.30 if wood else .18),
       (236.94,.3 if wood else .18),(warp(221.7),get(o,'color',3,F(warp(221.7))))]
   alpha(o,aa)
  for j in range(3):replace(head,'location',j,a,b,fs,loc[:,j])
  # Carry the new positions through the turn. The moving tails are untouched.
  curve=bend.data
  start=F(238.1);end=F(247.8);times=np.arange(start,end+1)
  tails=np.array([[get(shaft,'location',j,int(f))for j in range(3)]for f in times])
  # Resolve the first approach exactly at the key on which the bend appears.
  tailcurve=[fc(curve,'splines[0].bezier_points[0].co',j)for j in range(3)]
  if all(tailcurve):tails=np.array([[c.evaluate(int(f))for c in tailcurve]for f in times])
  if np.linalg.norm(tails[0]-H)<1e-6:tails[0]=H+1e-5*(motion.C-H)
  bad=np.linalg.norm(tails-H,axis=1)<1e-6;tails[bad]=H+1e-5*(motion.C-H)
  lens=np.asarray([get(head,'scale',2,int(f))for f in times])
  _,path=motion._house_turn(tails,np.broadcast_to(H+qmat,tails.shape),lens)
  assert np.isfinite(path).all()
  for index in range(4):
   for off,key in ((-1,'handle_left'),(0,'co'),(1,'handle_right')):
    r=index*3+off
    if r<5 or r>9:continue
    field=f'splines[0].bezier_points[{index}].{key}'
    for j in range(3):
     remove(curve,field,j)
     channel(curve,field,j,list(zip(times,path[:,r,j])))
  # Keep the original on-screen dashed projections, bound to the new endpoints.
  dash=O['Wood displacement Home %02d'%i]
  mod=dash.modifiers['Screen dash'];mod['Socket_2']=ft[n];mod['Socket_3']=tips[n]
  show(dash,202.6,216.22)
  alpha(dash,[(202.55,0),(203.5,.85 if pair else .29),(205.8,.85 if pair else .29),(206.9,.56),(215.69,.56),(216.2,0)])
  if wood:
   dot=O['Material | average '+n]
   tt=np.arange(F(228.34),F(230.23)+1)
   vals=(H+qmat)+ease((tt-tt[0]-5)/(len(tt)-10))[:,None]*(motion._dwelling_map()[1]['wood']-qmat)
   for j in range(3):
    remove(dot,'location',j);channel(dot,'location',j,list(zip(tt,vals[:,j])))
  for o in [O['Type | word '+n]]+[O['Home %02d | '%i+k]for k in ('line','detail','gold','rim')]:
   label=o.type=='FONT'
   dur=189.78 if label else 185.1
   levels=[(dur,1 if pair else .67),(190.6,1 if pair else .58),(205.5,1 if pair else .58),(206.5,.97),
           (219.85,.98),(221,.99 if wood else .38),(235.7,.99 if wood else .38),(warp(221.65),get(o,'color',3,F(warp(221.65))))]
   if label:levels=[(189.01,0)]+levels
   else:levels=[(184.4,get(o,'color',3,F(184.4)))]+levels
   alpha(o,levels)
 for sign in (-1,1):
  o=O['Wood stem '+str(sign)]
  show(o,199.74,220.73)
  alpha(o,[(199.74,0),(200.74,.84),(216.35,.74),(219.72,.45),(220.69,0)])

 # Trace the matched pairs in the original plane before adding depth.
 for j in range(2):
  start=190.03+j*1.51
  root=H+B@XY[7]
  foot=root-B[:,j]*XY[7,j]
  times=np.arange(F(start),F(start+1.46)+1)
  ref=newpath('projection '+str(j),times,root+(foot-root)*ease((times-times[0])/(len(times)-1))[:,None])
  mark=O['Wood displacement Home 07'].copy()
  mark.name='Matched dimensions '+str(j)
  bpy.data.collections['Drawing'].objects.link(mark)
  mark.animation_data.action=mark.animation_data.action.copy()
  mod=mark.modifiers['Screen dash'];mod['Socket_2']=ft['cabin'];mod['Socket_3']=ref
  for k in range(4):remove(mark,'color',k)
  mark.color=(*m.CREAM,1)
  show(mark,start,202.69)
  alpha(mark,[(start,0),(start+.33,.96),(193.51,.86),(195.12,.36),(196.7,.92),(199,.65),(202.67,0)])
 samples.install(s)
 s.frame_set(F(214))
 origin=stationary('center',H)
 bpy.context.view_layer.update()
 def cap(o,ink,word,a,b,x,y,size=39,align='CENTER'):
  return m.caption(s,o,ink,word,a,b,(x,y),align,size)
 for word,x,a,b,tint in [('HEIGHT',-300,189.22,213.27,(.58,1,.87)),('FLOOR AREA',300,189.28,211.51,m.STONE),
                          ('DENSITY',0,200.03,220.66,m.CREAM),('HEAT FLOW',300,211.62,220.66,m.STONE),('JOINTS',-300,213.36,220.66,(.58,1,.87))]:
  cap(origin,tint,word,a,b,x,310,40)
 # Emphasise the shared point in time with the question about the boats.
 for name in ('cabin','villa'):
  o=tips[name];ink=colors[name]
  start=189.61 if name=='cabin' else 189.92
  halo=m.ring(s,o,ink,'pair '+name,start,206.37,.00265 if name=='cabin' else .0036,.98)
  for j in range(3):
   r=.00265 if name=='cabin' else .0036
   edit(halo,'scale',j,[(190.41,r),(191.7,r),(192.6,1.27*r),(193.53,r),(194.42,r),(195.24,1.30*r),(196.44,r)])
  cap(o,ink,name,start,206.32,135,23 if name=='cabin' else -24,41,'LEFT')
 # The two names tag the same point, then travel with their respective tips.
 for name,sgn in [('cabin',1),('villa',-1)]:
  tag=tips[name]
  mat=s.camera.matrix_world.normalized()
  px=-(mat.inverted()@tag.matrix_world.translation).z*36/(35*1280)
  v=mat.to_3x3()@V((1.,0.,0.))
  tilt=mat.to_3x3()@V((0.,sgn,0.))
  coord=np.array(v)*px;shift=np.array(tilt)*px
  line=m._new(s,'lead '+name,O['arrow/home.'+name+'/shaft'].data,'Drawing')
  line.parent=tag;line.rotation_mode='QUATERNION'
  line.color=(*colors[name],1.)
  show(line,189.93,206.32)
  alpha(line,[(189.93,0),(190.24,.87),(205.94,.87),(206.32,0)])
  line.location=coord*25+shift*6
  line.rotation_quaternion=arrows.orient(coord*96+shift*17,None)
  line.scale=(px*.76,px*.76,px*97.)
 for name,x,y,a,align in [('hut',33,0,220.84,'LEFT'),('bungalow',-30,-49,221.7,'CENTER'),('cabin',-29,3,224.03,'RIGHT'),('cottage',18,42,225.22,'CENTER')]:
  o=tips[name]
  m.ring(s,o,m.WOOD,'kind '+name,a,229.73,.00222,.98)
  cap(o,m.WOOD,name,a,228.4,x,y,40,align)
 cap(origin,m.WOOD,'wood',227.24,237.63,-172,291,50)
 for name,label in [('4','wooden homes'),('12','all homes')]:
  o=O['Material | average of '+name]
  o.data.body=label
  if name=='4':
   o.data.body='group center'
   o.location.y+=o.data.size*1.12
  else:
   o.location.x-=o.data.size*.54
   o.location.y+=o.data.size*.42
 if (p/'transfer4.py').exists():
  import transfer4
  transfer4.install(s)
 s.frame_start=4261;s.frame_end=8106
 q=s.sequence_editor.sequences
 oldsound=q[0].sound;q.remove(q[0]);bpy.data.sounds.remove(oldsound)
 file=p/'rev/sound/Passage.flac'
 strip=q.new_sound('Chapter 2 • House and material study',str(file),1,4261)
 strip.show_waveform=True
 assert abs(strip.frame_final_end-8107)<=1
 s.sync_mode='AUDIO_SYNC'
 s['timing_edition']='Chapter 2 R4 • discovery excerpt'
 s['audio_pcm_sha256']=subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-f','hash','-hash','sha256','-']).decode().strip().split('=')[-1]
 s['audio_cue_count']=23
 s['comparison']='Twelve illustrative dwellings • Ward clustering on joint length per area, conductivity and density'
 s['fixtures']=json.dumps(D._FIXTURE)
 s['display_coordinates']=json.dumps(T.tolist())
 for key,path in [('R4 spoken passage','cues4.json'),('R4 clock','timing.json')]:bpy.data.texts.new(key).write((p/'rev'/path).read_text())
 s.frame_set(s.frame_start)
 bpy.context.preferences.filepaths.save_version=0
 target=str(p/'rev/Chapter-2.blend')
 bpy.ops.wm.save_as_mainfile(filepath=target,compress=True,relative_remap=True)
 bpy.ops.file.make_paths_relative()
 print('paths',set(bpy.utils.blend_paths(absolute=False,packed=False)))
 bpy.ops.wm.save_as_mainfile(filepath=target,compress=True,relative_remap=False)
if __name__=='__main__':run()
