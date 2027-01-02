import bpy,sys,json,numpy as np,csv
from pathlib import Path
d=Path(__file__).resolve().parent
s=bpy.context.scene
sys.path[:0]=[str(d),str(d/'r2')]
from clock3 import map_time,anchors
cam=s.camera
assert len(bpy.data.scenes)==len(bpy.data.cameras)==1
assert len(s.sequence_editor.sequences)==1 and s.sequence_editor.sequences[0].type=='SOUND'
assert not any(m.camera for m in s.timeline_markers)
assert all(i.source not in ('MOVIE','SEQUENCE') for i in bpy.data.images)
points=[];samples=[]
with open(d/'r2/proof/records/camera-reference.csv') as f:
 for t in csv.DictReader(f):
  frm=float(t['chapter_time_frame'])
  if frm.is_integer():
   samples.append([float(t[k]) for k in ['m%d%d'%(i,j)for i in range(3)for j in range(4)]+['lens_mm','width_mm','shift_x','shift_y']])
for i in range(1,s.frame_end+1):
 s.frame_set(i)
 assert cam==s.camera and cam.data.type=='PERSP'
 M=cam.matrix_world.normalized()
 points.append([M[r][c]for r in range(3)for c in range(4)]+[cam.data.lens,cam.data.sensor_width,cam.data.shift_x,cam.data.shift_y])
 if i%1000==0:print(i,flush=True)
poses=np.array(points)
diff=abs(poses-np.array(samples))
step=np.max(abs(np.diff(poses[:,:12],axis=0)),axis=1)
pick=np.r_[0:5480,8314:11608]
mask=np.arange(5529,8292)
out=dict(samples=len(points),cameras=1,sequences=['SOUND'],clipping=[cam.data.clip_start,cam.data.clip_end],outside_max_abs=np.max(diff[pick],axis=0).tolist(),max_move=float(np.max(step[mask])),max_frame=int(mask[step[mask].argmax()]+2),max_lens_step=float(abs(np.diff(poses[:,12]))[mask].max()),original_max_move=float(abs(np.diff(np.array(samples)[:,:12],axis=0))[mask].max()),max_step_at_seams=[float(step[i-1])for i in (2808,5154,8314)],nodes=anchors)
print(out)
(d/'r3/review/camera.json').write_text(json.dumps(out,indent=1))
