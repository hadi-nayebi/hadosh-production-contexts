"""Open the revised saved file, check local geometries, seams, audio and exposure."""
from pathlib import Path
import bpy,json,hashlib,sys,math
import numpy as np
root=Path(__file__).resolve().parent
s=bpy.context.scene
u=s['unit']
p=Path(bpy.data.filepath);expected=f'Picture-0{u}-R6.blend';assert p.name==expected
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
record=root/f'scene0{u}.json';facts=json.loads(record.read_text())
assert facts['sha256']==sha(p)
target=2808 if u==5 else 2346
assert (s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y)==(1,target,30,1280,720)
assert s.render.resolution_percentage==100 and s.camera.name=='Camera • continuous'
assert not [x.name for x in s.objects if x.is_missing]
assert set(x.filepath for x in bpy.data.libraries)==set(facts['libraries'])
for x in bpy.data.libraries: assert not x.is_missing and x.filepath.startswith('//') and sha(Path(bpy.path.abspath(x.filepath)))==facts['libraries'][x.filepath]
for x in bpy.data.fonts:
 if x.filepath!='<builtin>':assert x.packed_file and x.filepath.startswith('//') and x.packed_file.data==Path(bpy.path.abspath(x.filepath)).read_bytes()
for obj in s.objects:assert not obj.name.startswith(('Pin | ','Average | glint','Ending |','Root |','Suffix |')),obj.name
for obj in facts['removed']:assert obj not in s.objects
heads=[obj for obj in s.objects if obj.name.startswith('Head | ')]
assert len(heads)==13 and len([o for o in s.objects if o.name.startswith('Distant | hearth')])>0
for obj in heads:
 k=obj.name[7:];assert obj.parent==s.objects['Tip | '+k],k
 assert max(v.co.z for v in obj.data.vertices)<.000001
 tip=[v.co[:] for v in obj.data.vertices if abs(v.co.z)<1.e-6]
 assert len(tip)>0 and np.linalg.norm(np.mean(tip,axis=0))<1.e-6
assert len([obj for obj in s.objects if obj.name.startswith('Shaft | ')])==13
out={'unit':u,'frames':target,'scene_sha256':sha(p),'camera':s.camera.name,'fleet_heads':len(heads),'pins':0,'shared_links':facts['libraries'],'fonts_verified':[x.name for x in bpy.data.fonts if x.filepath!='<builtin>']}
if '--silent' not in sys.argv:
 assert s.render.use_sequencer and len(s.sequence_editor.sequences)==1
 a=s.sequence_editor.sequences[0]
 assert a.type=='SOUND' and (a.frame_final_start,a.frame_final_duration,a.volume,a.mute)==(1,s.frame_end,1.,False)
 assert a.sound.filepath.startswith('//') and sha(Path(bpy.path.abspath(a.sound.filepath)))==facts['audio']['sha256']
 out['audio']=facts['audio']
 for img in bpy.data.images:
  if img.name[:4] not in ('B033','B040'):continue
  assert img.filepath.startswith('//') and img.packed_file.data==Path(bpy.path.abspath(img.filepath)).read_bytes()
  assert all(item.filepath.startswith('//') for item in img.packed_files)
seam=json.loads((root/'six/filmwork/unit6-build/spec/entrance.json').read_text())
f=target if u==5 else 1
s.frame_set(f)
errors={}
def compare(k,m,n,tol=1e-5):
 d=float(np.max(np.abs(np.asarray(m)-np.asarray(n))))
 errors[k]=d;assert d<tol,(k,d)
compare('camera',s.camera.matrix_world,seam['camera'])
compare('lens',s.camera.data.lens,seam['lens'])
compare('sensor',s.camera.data.sensor_width,seam['sensor_width'])
compare('local',s.objects['Hub | local'].matrix_world,seam['local'])
compare('distant',s.objects['Hub | '+('distant' if u==5 else 'common')].matrix_world,seam['distant'])
for k,where in seam['tips'].items():compare('tip '+k,s.objects['Tip | '+k].matrix_world.translation,where)
out['five_six_join']={'frame':f,'source':'six/filmwork/unit6-build/spec/entrance.json','max_absolute_error':errors}
if u==5:
 word=s.objects['Name • boatness']
 assert word.data.body=='boatness'
 levels={};camera={}
 for f in range(2495,2551):
  s.frame_set(f)
  camera[f]=np.asarray(s.camera.matrix_world).copy()
  levels[f]=float(word.color[3]) if not word.hide_render else 0.
 assert min(f for f,v in levels.items() if v>0)==2498
 assert [f for f,v in levels.items() if v>=.99999]==list(range(2508,2535))
 assert max(f for f,v in levels.items() if v>0)==2544
 c0=camera[2528]
 first=next(f for f,a in camera.items() if np.max(np.abs(a-c0))>1e-5)
 assert first==2545
 s.frame_set(2710)
 q0=s.camera.matrix_world.to_quaternion()
 s.frame_set(2528)
 angle=math.degrees(q0.rotation_difference(s.camera.matrix_world.to_quaternion()).angle)
 out['boatness']={'first_visible':2498,'fully_visible':[2508,2534],'last_visible':2544,'first_movement':first,'degrees_by_2710':angle}
else:
 faces={}
 for f in (625,750,802,858):
  s.frame_set(f);faces[f]=sorted(o.data.body for o in s.objects if 'engraved' in o.name and not o.hide_render and o.color[3]>.99)
 assert faces[625]==['AGE','SIZE','SPEED'],faces
 assert faces[750]==['AGE','PRICE','SPEED'],faces
 assert faces[802]==['CAPACITY','PRICE','SPEED'],faces
 assert faces[858]==['CAPACITY','PRICE','TIME ABOARD'],faces
 out['axes']=faces
 for f in (2086,2150,2275,2346):
  s.frame_set(f)
  for part in ('shaft','head'):
   castle,palace=[s.objects['House '+tag+' • '+part] for tag in ('00','02')]
   assert tuple(castle.color)==tuple(palace.color)
   assert np.max(np.abs(np.asarray(castle.matrix_world)-np.asarray(palace.matrix_world)))<1.e-7
 out['shared_coordinate']=facts['shared_coordinate']
(root/f'checked0{u}.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print('Verified',p.name,'seam error',max(errors.values()),'audio' in out)
