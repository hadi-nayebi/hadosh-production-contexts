"""Check the clean collection and a local selection after a full file reopen."""
import bpy,sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'filmwork/kit'))
import word_sphere as ws
rig=ws.WordSphere.from_root(bpy.data.objects['Word Sphere | Common origin'])
g=rig.graph
report=ws.validate(g)
report.update(ws.verify_native(rig))
assert not bpy.data.libraries
assert not [q for q in bpy.context.scene.objects if q.type=='CAMERA' or q.animation_data]
assert len(rig.groups)==9 and len(rig.heads)==500
assert len(list(rig.select(['boat','house'])))==8
assert len(list(rig.select(['boat','boat'])))==6
assert len(list(rig.select(['canoe','kayak'])))==8
a=rig.highlight(['boat','house'],start_frame=1,finish_frame=41,hide_frame=60)
assert len(a)==8
bpy.context.scene.frame_set(45);assert all(not o.hide_render for o in a)
bpy.context.scene.frame_set(63);assert all(o.hide_render for o in a)
report['selection_test']={'shared_route':'boat and house','curve_count':6,'tip_count':2,'overlay_shown':45,'overlay_hidden':63}
report['complete']=True
print(json.dumps(report))
if '--record' in sys.argv:(R/'checks/asset.json').write_text(json.dumps(report,indent=2)+'\n')
