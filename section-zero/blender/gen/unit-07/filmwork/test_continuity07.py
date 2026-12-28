"""Counterexamples in memory. Run in a fresh background Blender process from filmwork."""
import bpy, runpy,sys,json
from pathlib import Path
s=bpy.context.scene
base=Path(__file__).resolve().parent.parent/'checks'
base.mkdir(exist_ok=True)
sys.path.insert(0,str(base.parent/'filmwork'))
sys.argv=['blender','--',str(base/'must-not-appear.json')]
results={}
def should_fail(case,reason):
 try:runpy.run_path('reverse07.py',run_name='__main__')
 except AssertionError as error:
  assert reason in str(error),error
  results[case]=str(error)
 else:raise AssertionError('mutation did not fail for '+case)
o=bpy.data.objects.new('Recall | true boat mean',None)
s.collection.objects.link(o)
try:should_fail('dormant replay clone','replay objects')
finally:s.collection.objects.unlink(o)
l=s.objects['Type | word cabin'].data
old=l.body
try:
 l.body='boatness'
 should_fail('unexpected boat label','foreign opening objects')
finally:l.body=old
cam=s.camera
def slide(scene):
 cam.delta_location.x=.005 if scene.frame_current==121 else 0
bpy.app.handlers.frame_change_pre.append(slide)
try:should_fail('one-frame camera slide after landing','registered view drift')
finally:
 bpy.app.handlers.frame_change_pre.remove(slide)
 cam.delta_location.x=0
h=s.objects['House 03 • head']
def tip(scene):
 h.delta_location.x=.002 if scene.frame_current==47 else 0
bpy.app.handlers.frame_change_pre.append(tip)
try:should_fail('tip departs while parent remains anchored','registered view drift')
finally:
 bpy.app.handlers.frame_change_pre.remove(tip)
 h.delta_location.x=0
# Recreate the discarded recap in memory. The production guard must refuse
# even a dormant duplicate and a nine-row variant before sampling animation.
sys.path.insert(0,str(Path('persistent07.py').resolve().parent))
import persistent07
persistent07.identified()
persistent07.material_data()
clone=bpy.data.objects.new('Associated | Home 07 | rim',None)
s.collection.objects.link(clone)
try:
 try:persistent07.identified()
 except AssertionError as error:
  assert 'alternative material drawings' in str(error),error
  results['substitute material drawing']=str(error)
 else:raise AssertionError('admitted a material drawing substitute')
finally:
 s.collection.objects.unlink(clone)
reader=persistent07.read
def reduced(key):
 row=reader(key)
 if key=='material-examples':
  for word in ('cave','cottage','high-rise'):
   del row['words'][word]
  assert len(row['words'])==9
 return row
try:
 persistent07.read=reduced
 try:persistent07.material_data()
 except AssertionError as error:
  assert 'material plot lost vocabulary' in str(error),error
  results['nine rows instead of twelve']=str(error)
 else:raise AssertionError('admitted a nine-dwelling substitute')
finally:
 persistent07.read=reader
persistent07.identified()
persistent07.material_data()
(base/'rejections.json').write_text(json.dumps(results,indent=2)+'\n')
print('NEGATIVE',results)
