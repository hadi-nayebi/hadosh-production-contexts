"""Apply the R6 film pass to the evaluated Unit 5 R5 and Unit 6 R9 Blender sources.

Every change is made in the editable 3D scenes. Re-run against the pinned baseline
.blend files only. Do not modify the baseline scene or its shared mesh libraries.
"""
from pathlib import Path
import sys, bpy, json, hashlib,math
from mathutils import Vector
s=bpy.context.scene
u=s['unit']
folder=Path(__file__).resolve().parent
source=Path(bpy.data.filepath)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def assert_libraries():
 assert len(bpy.data.libraries)>=2 and not [l.name for l in bpy.data.libraries if l.is_missing]
 assert not [o.name for o in s.objects if o.is_missing]
assert_libraries()
facts={'base':source.name,'base_sha256':sha(source),'unit':u,'base_frames':s.frame_end,'fps':s.render.fps,'blender':bpy.app.version_string}
assert facts['base_sha256']=={5:'7fcacf25950fef663d159832be0d0c0c3819caed7bfa069836a99e53307efb38',6:'09ea4a2f75a90984a842ca92fe6697d3267b18fa35745cf68309b4d6c24aacc4'}[u]
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
s.frame_set(1)
pins=[o.name for o in s.objects if o.name.startswith('Pin | ')]
assert len(pins)==13
# The linked sharp cone already terminates at the tip transform; no substitute cap is needed.
for pin in pins:
 suffix=pin[6:]
 assert s.objects['Head | '+suffix].parent==s.objects['Tip | '+suffix]
 assert s.objects[pin].parent==s.objects['Tip | '+suffix]
assert len([o for o in s.objects if o.name.startswith('Distant | hearth')])>0
remove=pins+[o.name for o in s.objects if o.name.startswith(('Average | glint','Ending |','Root |','Suffix |'))]
facts['removed']=remove
for name in remove:
 bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
if u==5:
 sys.path.insert(0,str(folder))
 from word05 import revise
 revise(s,facts,source)
else:
 assert s.frame_end==2346
 # Two names share a single measured coordinate until the next unit.
 # Coincident fills must agree, independently of the renderer's tie order.
 for f in (2086,2150,2346):
  s.frame_set(f)
  assert (s.objects['Tip | Home 00'].matrix_world.translation-s.objects['Tip | Home 02'].matrix_world.translation).length<1.e-8
 for part in ('shaft','head'):
  castle,palace=[s.objects['House '+tag+' • '+part] for tag in ('00','02')]
  assert all(c.array_index==3 for c in palace.animation_data.action.fcurves if c.data_path=='color')
  palace.color[:3]=castle.color[:3]
 facts['shared_coordinate']={'names':['castle','palace'],'rgb_linear':list(castle.color[:3]),'first_frame':2086,'through':2346}
 s.frame_set(1)
 # Preserve the tested exposure, variable roll and easing of all three measured axes.
 data=json.loads((source.parent/'spec/map.json').read_text())['drums']
 assert data['roll']==[[686,750],[753,802],[805,858]]
 facts['axes']=dict(zip(['price','capacity','time aboard'],data['roll']))
 for name,frame in [('Question: What are the boats used for?',625),('Price',750),('Load',802),('Time aboard',858)]:
  s.timeline_markers.new(name,frame=frame)
s['direction_cut']='R6 • through-nine continuity'
s['endpoint_policy']='Cone apex at each tip; preserve local and shared origins'
s.frame_set(1)
s.render.resolution_percentage=100
s.render.use_sequencer=False
s.cycles.samples=3;s.cycles.use_denoising=False
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
assert_libraries()
dest=source.with_name(f'Picture-0{u}-R6.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True)
facts.update(scene=dest.name,frames=s.frame_end,sha256=sha(dest),libraries={lib.filepath:sha(Path(bpy.path.abspath(lib.filepath))) for lib in bpy.data.libraries})
(folder/f'scene0{u}.json').write_text(json.dumps(facts,indent=2,ensure_ascii=False)+'\n')
print('REVISED',dest.name,s.frame_end,len(s.objects),len(remove))
