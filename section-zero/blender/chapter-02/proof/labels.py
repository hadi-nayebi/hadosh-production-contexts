"""Test the visible hulls of the paired examples, their neighbors and the two journey maps."""
import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import families
from mathutils import Vector
s=bpy.context.scene
G=s.objects
heads=[o for o in G if o.name.endswith(' · head') and (o.get('family_word') or o.name.startswith('Interior '))]
texts=[G['Text | '+x] for spec in families.settings()for x in spec['pair']]+[o for o in G if o.type=='FONT' and (o.get('family_word') or o.name.startswith('Text | Inside '))]
worst=[1.,0]
hits=[];count=0
for f in list(range(9379,9520))+list(range(9813,10273))+list(range(10326,10559)):
 s.frame_set(f);count+=1
 dg=bpy.context.evaluated_depsgraph_get()
 cam=s.camera;P=cam.calc_matrix_camera(dg,x=1280,y=720)@cam.matrix_world.inverted()
 def xy(p):
  q=P@Vector(tuple(p)+(1,))
  return ((1+q.x/q.w)*640,(1-q.y/q.w)*360)
 labels=[]
 for t in texts:
  if t.hide_render or t.color[3]<.04:continue
  xs,ys=zip(*(xy(t.matrix_world@Vector(p))for p in t.bound_box))
  l,r,a,b=min(xs),max(xs),min(ys),max(ys)
  if l<32 or r>1248 or a<24 or b>696:hits.append((f,'edge',t.name,l,r,a,b))
  for l2,r2,a2,b2,n in labels:
   if max(l,l2)<min(r,r2) and max(a,a2)<min(b,b2):hits.append((f,'labels',t.name,n))
  labels.append((l,r,a,b,t.name))
 for h in heads:
  if h.hide_render or h.color[3]<.04:continue
  s2=G[h.name[:-4]+'shaft']
  end=s2.matrix_world@s2.data.splines[0].bezier_points[-1].co
  err=(h.matrix_world.translation-end).length
  if err>worst[1]:worst=[f,err]
  x,y=xy(h.matrix_world@Vector((0,0,1)))
  for l,r,a,b,n in labels:
   if l-1<x<r+1 and a-1<y<b+1:hits.append((f,'overlap',h.name,n))
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(dict(frames=count,labels=len(texts),heads=len(heads),worst_joint=worst,contacts=hits),indent=1))
assert len(heads)==91 and len(texts)==31 and not hits and worst[1]<.000003,(len(heads),len(texts),hits[:6],worst)
print('Verified all projected label bounds in',count,'frames')
