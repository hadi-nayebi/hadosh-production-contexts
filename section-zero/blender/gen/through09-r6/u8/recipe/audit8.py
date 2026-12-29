"""Evaluate the reopened Unit 8 scene, including all speaker timings and visibility transitions."""
from pathlib import Path
import sys,json,hashlib,struct
sys.path.insert(0,str(Path(__file__).resolve().parent))
from direction8 import *
def camera_fingerprint():
 c=s.camera
 assert c.parent==master
 d=hashlib.sha256()
 d.update(json.dumps([c.name,c.rotation_mode,c.data.sensor_width,c.data.sensor_fit,c.data.clip_start,c.data.clip_end,c.data.shift_x,c.data.shift_y,[list(x) for x in master.matrix_world]]).encode())
 for ob in (c,c.data,obs['Aim • focus rail']):
  for fc in sorted(ob.animation_data.action.fcurves,key=lambda fc:(fc.data_path,fc.array_index)):
   d.update(str((fc.data_path,fc.array_index)).encode())
   d.update(struct.pack('<3294f',*(fc.evaluate(f) for f in range(1,3295))))
 return d.hexdigest()
def visible(o):
 if not o:return [False]*3294
 fc=o.animation_data.action.fcurves.find('hide_render') if o.animation_data and o.animation_data.action else None
 if fc:return [fc.evaluate(f)<.5 for f in range(1,3295)]
 return [not o.hide_render]*3294
def geometry():
 checks=0
 for name in names:
  point,head,shaft,rig,tip=coordinates(name)
  lit=obs.get('Recall highlight | '+name)
  for f,(p,h,r,l) in enumerate(zip(*(visible(o) for o in (point,head,shaft,lit))),start=1):
   assert not (p and (h or r)) and not l and (not r or h),(f,name,p,h,r,l)
   checks+=1
 field=obs['ATLAS • Surface dots']
 assert len(field.data.vertices)==6*11520
 for w in range(1,13):
  c=obs[f'Crowns • wave {w:02d}'];stem=obs[f'Rays • wave {w:02d}']
  assert len(c.data.vertices)==48*16 and len(stem.data.vertices)==48*16
  assert not any(a and b for a,b in zip(visible(stem),visible(field)))
  for fc in c.animation_data.action.fcurves:
   if fc.data_path=='scale':
    assert all(abs(fc.evaluate(f)-1)<1e-6 for f in range(179,316)),(w,fc.evaluate(179))
 control=master.animation_data.action.fcurves.find('["Trace the sphere"]')
 assert control and all(0<=control.evaluate(f)<=.762 for f in range(1,3295))
 assert all(control.evaluate(f)==0 for f in range(1,3295) if f<179 or f>315)
 samples=sorted({1,45,132,146,178,179,185,190,210,219,224,225,233,241,262,277,300,315,316,540,567,820,821,832,844,856,875,894,898,914,915,964,1032,1098,1279,2257,2385,2395,2396,2400,2408,2412,2416,2419,2420,2421,2423,2433,2446,2459,2461,2470,2471,2655,2856,2981,2982,2991,3000,3005,3009,3018,3027,3030,3055,3068,3086,3087,3137,3294})
 max_tip_error=max_seat_error=max_radius_error=0.
 live=0
 focus=[]
 for f in samples:
  s.frame_set(f)
  dg=bpy.context.evaluated_depsgraph_get()
  for n in names:
   opal,head,shaft,rig,tip=(ob.evaluated_get(dg) for ob in coordinates(n))
   if not head.hide_render:
    live+=1
    end=head.matrix_world@Z
    max_tip_error=max(max_tip_error,(end-tip.matrix_world.translation).length)
    if not shaft.hide_render:
     max_seat_error=max(max_seat_error,((shaft.matrix_world@Z)-head.matrix_world.translation).length)
    if 179<=f<=315:max_radius_error=max(max_radius_error,abs((master.matrix_world.inverted()@end).length-1))
   if f in (821,2419):
    assert not opal.hide_render and head.hide_render and shaft.hide_render
    p=[opal.matrix_world@v.co for v in opal.data.vertices]
    endpoint=tip.matrix_world.translation
    assert min((q-endpoint).length for q in p)<1e-4
    assert max((q-endpoint).length for q in p)>.048
   if f==2420:assert opal.hide_render and not head.hide_render and not shaft.hide_render and head.scale.z>.058
   if f in (899,2395):
    assert not opal.hide_render and head.hide_render
    assert max(abs(v.co.length-1) for v in opal.data.vertices)<1e-4
  if 178<=f<=316:
   ray=obs['Rays • wave 01']
   v=ray.data.shape_keys.key_blocks['Hairline'].value
   a=master['Retract shafts'];b=master['Trace the sphere']
   assert abs(v-(a+(1-a)*b))<1e-5
   focus.append([f,round(v,5)])
  if f in (179,224,241,300,315):
   for i in range(1,13):
    o=obs[f'Crowns • wave {i:02d}'].evaluated_get(dg)
    assert not o.hide_render
    M=master.matrix_world.inverted()@o.matrix_world
    for j in range(48):
     p=sum((o.data.vertices[16*j+k].co for k in range(8,16)),V((0,0,0)))/8
     max_radius_error=max(max_radius_error,abs((M@p).length-1))
  for n in ('boat','house','sport'):
   assert obs['Recall highlight | '+n].hide_render
 for ob in [o for n in names for o in coordinates(n)[:3]]+[obs[f'Rays • wave {i:02d}'].data.shape_keys for i in range(1,13)]:
  if ob.animation_data:
   assert all(fc.is_valid and fc.driver.is_valid for fc in ob.animation_data.drivers),ob.name
 assert max_tip_error<.0001 and max_seat_error<.0001 and max_radius_error<.0002,(max_tip_error,max_seat_error,max_radius_error)
 return dict(one_tip_only_checks=checks,simultaneous_terminal_objects=0,additional_wave_tips=576,named_tips=13,map_points=11520,poses=samples,measured_visible_heads=live,peak_tip_position_error=max_tip_error,peak_seat_error=max_seat_error,peak_unit_radius_error=max_radius_error,measured_stem_retraction=focus)
def audit():
 source=Path(bpy.data.filepath)
 root=source.parent.parent
 assert s['R6 camera signature']==camera_fingerprint()
 assert s['R6 code SHA-256']==sha(Path(__file__).parent/'direction8.py')
 records=json.loads(s['build'])
 assert all(sha(root/k)==v for k,v in records.items())
 strip,=[strip for strip in s.sequence_editor.sequences_all if strip.type=='SOUND']
 assert not strip.mute and strip.frame_final_duration==3294 and strip.frame_final_start==1
 assert strip.sound.packed_file and hashlib.sha256(strip.sound.packed_file.data).hexdigest()==s['R6 recording SHA-256']
 assert sha(root/'audio/Direction-08-R6.json')==s['R6 timing SHA-256']
 assert json.loads(s['R6 transcript'])==json.loads((root/'audio/Direction-08-R6.json').read_text())['cues']
 assert len(bpy.data.libraries)==2 and all(not lib.is_missing for lib in bpy.data.libraries)
 linked=[]
 for cl in (bpy.data.libraries,bpy.data.images,bpy.data.fonts,bpy.data.sounds):
  for it in cl:
   path=it.filepath
   if path in ('','<builtin>'):continue
   if hasattr(it,'packed_file') and it.packed_file:continue
   assert path.startswith('//') and Path(bpy.path.abspath(path,library=it.library)).exists(),(it.name,path)
   linked.append(path)
 result=dict(scene_sha256=sha(source),camera_frames_compared=3294,camera_fingerprint=camera_fingerprint(),packed_listening_mix_sha256=s['R6 recording SHA-256'],cues=len(json.loads(s['R6 transcript'])),links=linked,restorable_assets=len(records),**geometry())
 import tipcheck
 result['map_registration']=tipcheck.survey()
 print('Verified Unit 8',result['scene_sha256'])
 return result
if __name__=='__main__':
 path=Path(sys.argv[sys.argv.index('--')+1])
 path.write_text(json.dumps(audit(),indent=2)+'\n')
