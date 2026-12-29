"""Read-only verification of the actual two saved Blender cameras, including the next extrapolated pose."""
from pathlib import Path
import bpy,sys,json,hashlib
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V

def views(path):
    bpy.ops.wm.open_mainfile(filepath=str(path/'filmwork/unit9-final/Picture-09-GEN.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    o=s.camera
    expected=json.loads((path/'filmwork/unit9-build/spec/entrance.json').read_text())['shared_scene']
    boat=V(expected['english_mean'])+V(expected['transfer']['idea_offset_world'])
    result=[]
    for i in range(2551,2702):
        s.frame_set(i)
        q=world_to_camera_view(s,o,boat)
        matrix=lambda ob:[list(row) for row in ob.matrix_world]
        fields={'frame':i,'optical_world':matrix(o),'position':list(o.matrix_world.translation),
                'lens':o.data.lens,'boat_pixel':list(V((1280*q.x,720*(1-q.y))))}
        tips={k:list(s.objects['Tip | '+k].matrix_world.translation) for k in expected['active']}
        result.append((fields,tips))
    return result

a,b=[Path(f).resolve() for f in sys.argv[-2:]]
with (a/'filmwork/unit9-final/Picture-09-GEN.blend').open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='d2afa8b705b00bd99eb718157212dc6722b25ecc9e77ac8fe3ad6626c18d5f88'
base=json.loads((a/'exit.json').read_text())
original,replacement=map(views,[a,b])
tail=base['camera']['last_three']+[base['camera']['next_sample']]
assert [v[0] for v in original[-4:]]==tail
changed=[q[0]['frame'] for q,r in zip(original,replacement) if q[0]!=r[0]]
tips_changed=[q[0]['frame'] for q,r in zip(original,replacement) if q[1]!=r[1]]
print('Final 150 frames + next pose | camera changes',changed,flush=True)
print('Final 150 frames + next pose | 13 endpoint changes',tips_changed,flush=True)
assert [v[0] for v in replacement[-4:]]==tail
assert replacement[-1][1]=={k:v['tip'] for k,v in base['active'].items()}
