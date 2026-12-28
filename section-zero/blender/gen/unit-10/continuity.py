"""Describe or verify the next visual sample, without a title card or a fresh camera."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector as V
p=Path(__file__).resolve().parent
s=bpy.context.scene
m=json.loads((p/'filmwork/audio/mix10.json').read_text())
def pose(f):
 s.frame_set(f)
 c=s.camera
 view=c.matrix_world.inverted()
 def pos(name):
  ob=s.objects[name];v=view@ob.matrix_world.translation
  return [640-c.data.lens*1280/36*v.x/v.z,360+c.data.lens*1280/36*v.y/v.z]
 return dict(frame=f,optical_world=[list(v) for v in c.matrix_world],position=list(c.matrix_world.translation),lens=c.data.lens,sensor=c.data.sensor_width,shift=[c.data.shift_x,c.data.shift_y],center=pos('Occurrence | origin'),boat=pos('Occurrence | boat'),word=pos('Whole word | boatness'))
last=[pose(i) for i in range(s.frame_end-2,s.frame_end+1)]
assert {o.data.body for o in s.objects if o.type=='FONT' and not o.hide_render and o.color[3]>.1}=={'boatness'}
n=pose(s.frame_end+1)
end=m['music']['last_sample_exclusive']
assert end==33843462
out=dict(schema='direction.word-exit.v1',from_beat='B094.1',to_beat='B095',frames=s.frame_end,fps=30,camera=dict(last_three=last,next_sample=n,next_velocity=list(V(n['position'])-V(last[-1]['position']))),score_sample_next=end,score_hash=m['music']['source_sha256'],audio_rate=48000,scene='Picture-10-GEN.blend',map='Outside • shared origin',path='Boat • through every local frame',word='Whole word | boatness',label='Text | Map • word',symbol='Word • one arrow',instruction='Continue the residual widening. Keep the one arrow in its sphere beneath boatness. The silent drift left belongs to B095.')
target=p/'exit.json'
if '--write' in sys.argv:target.write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
else:
 old=json.loads(target.read_text())
 def same(a,b):
  if isinstance(a,dict):return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
  if isinstance(a,list):return len(a)==len(b) and all(same(x,y)for x,y in zip(a,b))
  if isinstance(a,float):return abs(a-b)<.0001
  return a==b
 assert same(old,out)
print('Unit 10 exit',last[-1]['boat'],n['boat'],n['lens'],end)
