"""Mansion prediction. Apply to a freshly opened Chapter 2 R6, never to an exported movie."""
import bpy,sys,hashlib,json
from pathlib import Path as P
base=P(__file__).resolve().parent.parent
sys.path[:0]=[str(base),str(base/'r2')]
from illustrate6 import *
from math import acos,degrees
scene_path=P(bpy.data.filepath)
assert hashlib.sha256(scene_path.read_bytes()).hexdigest()=='0af6f19d22288b28ba143c62c2ac5d4c5c55f829e8a0b94ac23e79ae72bb77f7'
names=['villa','high-rise','townhouse']
other='mansion'
red=ink['brick']
neutral=(.43,.74,.83)
first,last=196,242
assert len(bpy.data.scenes)==1 and len([o for o in s.objects if o.type=='CAMERA'])==1
assert len(s.sequence_editor.sequences)==1 and s.sequence_editor.sequences[0].type=='SOUND'
s.sequence_editor.sequences[0].mute=True
s.frame_preview_start=F(first);s.frame_preview_end=F(last)-1;s.use_preview_range=True
for o in list(O):
 if o.name.startswith(('Material | R6 ','Wall • ')) and o.type in ['MESH','CURVE','FONT']:
  R.disable(o)
shot()
C3=np.array([foot(n) for n in names]).mean(0)
C4=A.dest['brick']
M=foot(other)
def direction_angle(a,b):
 return degrees(acos(np.clip(((a-H)@(b-H))/(np.linalg.norm(a-H)*np.linalg.norm(b-H)),-1,1)))
def move(o,start,end,t1,t2):
 fs=np.arange(F(t1),F(t2)+1)
 vector(o,'location',fs,start+smooth((fs-1)/30,t1,t2)[:,None]*(end-start))
def connected(pt,delta,n,c,start,end,fs=43,align='LEFT'):
 label(pt,delta,n,c,start,end,fs,align)
def sample(n,x,y,a,b,t,width=141,scale=1.25,gap=155):
 p=plane(None,'study7 '+n,(x,y),a,b)
 home(p,n,a,b,pale,scale,1.,38)
 surface=plane(None,'wall7 '+n,(x+gap,y),t,b)
 wall6.wall(s,surface,'R7 sample '+n,n,width,width*.68,F(t),F(b))
def screen(txt,xy,c,a,b,fs):
 return label(None,xy,txt,c,a,b,fs)
def center_arrow():
 # Movement of the destination after the fourth point is admitted is exactly 1/4 of its offset.
 fs=np.arange(F(220.45),F(241.92)+1)
 t=(fs-1)/30
 start,end=220.55,222.40
 v=C3-H+smooth(t,235.7,237.8)[:,None]*(C4-C3)
 gg=.002+.998*smooth(t,start,end)
 path=H+gg[:,None]*v
 for part in ('shaft','head'):
  ob=fresh('R7 estimate '+part,O['arrow/step.wood/'+part].data)
  ob.rotation_mode='QUATERNION'
  rotations=[tuple(arrows.orient(a,None))for a in v]
  vector(ob,'rotation_quaternion',fs,rotations)
  ob.color=(*red,1)
  fade(ob,220.45,241.98,1.,.32,.46)
  shaft=part=='shaft'
  rad=.00048 if shaft else .00168
  height=(np.linalg.norm(v,axis=1)-.00545 if shaft else .00545)*gg
  vector(ob,'scale',fs,[(rad*min(1.,z*5),rad*min(1.,z*5),l)for z,l in zip(gg,height)])
  if shaft:ob.location=V(H)
  else:vector(ob,'location',fs,path)
def moving_label(thing,base,a,b,start,end):
 # Existing anchor offset remains in screen units, label follows the evolving world-space mean.
 frames=np.arange(F(start),F(end)+1)
 for j in range(3):
  fc=curve(thing,'location',j)
  pos=[fc.evaluate(int(f))for f in frames]
  R.replace(thing,'location',j,F(start),F(end),frames,pos+(b-a)[j]*smooth((frames-1)/30,235.7,237.8))
def markdot(n,t1,t2,pt,col,r):
 ob=dot('R7 '+n,t1,t2,pt,r);ob.color=(*col,1);return ob
# Keep all twelve world locations and camera keys. Quiet the individual arrows during the comparison.
for n in D.HOMES:
 for k in ('head','shaft'):
  ob=O['arrow/home.'+n+'/'+k]
  isHead=k=='head'
  early=196.4 if n=='villa' else 197.32 if n=='high-rise' else 203.86 if n=='townhouse' else None
  rows=[(195.8,(*neutral,.63)),(196.4,(*neutral,.34))]
  if early:
   if early>196.4:rows += [(early-.2,(*neutral,.34))]
   rows +=[(early+.49,(*cream,.98)),(max(201.49,early+.55),(*cream,1)),(max(202.15,early+1.09),(*red,1))]
  rows += [(208.9,(*red,1)if early else(*neutral,.28)),(210.1,(*neutral,.92 if isHead else .72)),(211.5,(*neutral,.84 if isHead else .57)),(212.62,(*neutral,.14 if isHead else .13)),(214.3,(*neutral,.14 if isHead else .13)),(215,(*neutral,.23 if isHead else .08)),(216,(*neutral,.23 if isHead else .08))]
  if early:
   rows +=[(216.84,(*red,1)),(217.57,(*red,1)),(218.1,(*red,0.))]
  else:
   rows +=[(218.35,(*neutral,.23 if isHead else .08)),(219.73,(*neutral,.37 if isHead else .11))]
  if n==other:
   rows +=[(220.19,(*neutral,.33 if isHead else .0)),(224.60,(*neutral,.31 if isHead else .0)),(225.25,(*cream,0)),(237.4,(*red,0.))]
  rows +=[(241.83,(*neutral,.09 if not early else 0.))]
  tint(ob,rows)
for j,(n,start,reveal,of) in enumerate(zip(names,[196.15,197.28,203.75],[200.28,200.43,204.81],[(-15,37),(29,-29),(30,26)])):
 sample(n,115,160+194*j,start,209.76,reveal,width=163,gap=171)
 orbitring(foot(n),start,209.53,'R7 '+n,cream,15)
 connected(foot(n),of,n,cream,start,209.53,41)
screen('What do these two have in common?',(737,75),cream,197.45,200.56,44)
screen('brick',(640,75),red,202.41,205.43,55)
# The word alone, then the modifier. No wall examples are left when all twelve positions are averaged.
phrase=plane(None,'sentence7',(640,75),205.78,211.28)
caption(phrase,'house',cream,205.78,211.28,56,offset=(63,0,0))
caption(phrase,'brick',red,205.78,211.28,56,offset=(-69,0,0))
for n in D.HOMES:
 p=foot(n)
 ob=markdot('all '+n,211.27,215.87,p,cream,.00108)
 move(ob,p,H,212.66,215.35)
markdot('center',215.28,241.94,H,cream,.0014)
orbitring(H,215.39,241.94,'R7 all',gold,16)
connected(H,(-31,34),'house',cream,215.4,241.94,48,'RIGHT')
for n in names:
 p=foot(n)
 ob=markdot('brick '+n,216.48,220.29,p,red,.00124)
 move(ob,p,C3,217.82,219.91)
for j,n in enumerate(names):
 sample(n,103,122+j*155,216+j*.20,241.94,216.3+j*.20,132,1.15,149)
marker=markdot('C3',219.92,241.94,C3,cream,.00135)
move(marker,C3,C4,235.7,237.8)
ring=orbitring(C3,219.95,241.94,'R7 mean3',red,16)
moving_label(ring.parent,C3,C3,C4,219.95,241.94)
label3=label(C3,(0,46),'brick house',cream,220.2,241.94,44)
moving_label(label3.parent,C3,C3,C4,220.2,241.94)
center_arrow()
lab=label((H+C3)/2,(0,-39),'brick',red,222.35,241.94,40)
moving_label(lab.parent,H,(H+C3)/2,(H+C4)/2,222.35,241.94)
# Withhold the mansion wall texture, hue and answer until after the question.
sample(other,103,587,225.13,241.94,232.0,132,1.15,149)
screen('One more example. Nearly the same direction.',(748,77),cream,237.45,241.88,42)
screen('?',(253,587),cream,225.56,232.02,64)
screen('What are the mansion’s walls made of?',(750,77),cream,226.5,232,42)
orbitring(M,225.0,235.82,'R7 unknown',cream,16)
connected(M,(31,-13),'mansion',cream,225.25,235.92,42)
ob=markdot('fourth',224.85,238.20,M,cream,.00118)
for j in range(3):m.keys(ob,'color',j,[(224.85,cream[j]),(232,cream[j]),(232.4,red[j])])
move(ob,M,C4,235.7,237.80)
for m in list(s.timeline_markers):
 if F(first)<=m.frame<F(last):s.timeline_markers.remove(m)
for t,what in [(196,'Villa and high-rise'),(200.3,'Inspect walls'),(203.8,'Townhouse'),(211.27,'All homes'),(216.4,'Three examples'),(220.45,'Step'),(225.13,'Guess'),(232,'Reveal'),(235.7,'Update average')]:
 s.timeline_markers.new('Study • '+what,frame=F(t))
s.frame_set(F(first))
s['study7']='Silent local test only, preview range 196 s to 242 s. The R6 film and original recording remain unchanged.'
out=base/'study7'
report={'scene':scene_path.name,'first':F(first),'last':F(last)-1,'angle_deg':direction_angle(C3,M),'change_deg':direction_angle(C3,C4),'tips':[]}
assert len(bpy.data.scenes)==1 and len([o for o in O if o.type=='CAMERA'])==1
from bpy_extras.object_utils import world_to_camera_view
for sec in [196.3,201,207,213.3,217.3,220.3,221.5,225.5,230,234,238,240]:
 s.frame_set(F(sec))
 def xy(pt):
  v=world_to_camera_view(s,cam,V(pt))
  return np.array([v.x*1280,(1-v.y)*720])
 for n in D.HOMES:
  assert np.linalg.norm(np.array(O['arrow/home.'+n+'/head'].location)-foot(n))<.000002
 row={n:xy(p).round(1).tolist() for n,p in [('H',H),('3',C3),('4',C4),('M',M)]}
 row['time']=sec;report['tips'].append(row)
s.frame_set(F(first));bpy.context.preferences.filepaths.save_version=0
(out/'evidence.json').write_text(json.dumps(report,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Study.blend'),compress=True,relative_remap=True)
