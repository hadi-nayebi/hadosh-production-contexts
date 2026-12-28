"""Reject an opening replay. Check the evaluated R7 scene against the R8 handoff.

blender -b unit7-build/Picture-07-GEN.blend -P reverse07.py [-- result.json]
No generator or other check is imported. No scene is saved.
"""
import hashlib, json, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
source = (here/'unit7-build/spec/entrance.json').read_bytes()
signature = hashlib.sha256(source).hexdigest()
assert signature == '584d5a34097ab60e9971a190cf2cbdebda94105e3378222b1c0a76647d684789'
landing = json.loads(source)['next_entrance']
assert landing['frame'] == 2346 and len(landing['homes']) == 12
scene = bpy.context.scene
objects = scene.objects
cam = scene.camera
assert [o for o in objects if o.type=='CAMERA'] == [cam]
assert scene.get("unit_revision")=='R8-candidate'
assert scene.frame_start == 1 and scene.frame_end==3160 and scene.render.fps==30
assert not scene.render.use_sequencer
# Reject even dormant copies of the former opener. The inherited fleet assets
# needed later are permitted in the file, but must stay off screen here.
replay = ('Recall ', 'Neighbor | ', 'Word ray | ', 'Echo | ', 'Canoe | stroke ',
          'Associated | ', 'Associated word | ', 'Type | echo ', 'Type | keyidea mean', 'Type | keyidea neighborhood')
extra = [o.name for o in objects if o.name.startswith(replay)]
assert not extra, ('replay objects', extra)
homes = landing['homes']
words = {item['word'] for item in homes}|{'SIZE','ERA','small','large','long ago','today'}
grid = objects[landing['grid']['name']]
allowed = {grid.name, 'Mean • shaft edge', 'House mean • shaft', 'House mean • head', 'Word to material', 'Farther neighbor'}
pins = []
for i,row in enumerate(homes):
    name = row['id']
    drawing = objects[name+' | building']
    pins.append((drawing, Matrix(row['drawing']).translation))
    pins.append((objects[f'House {i:02} • head'], Vector(row['tip'])))
    allowed.update(name+' | '+part for part in ('rim','line','detail','gold'))
    allowed.update(f'House {i:02} • '+part for part in ('head','shaft'))
effects = ('Word light ', 'Match ', 'Read read ', 'Seat read ', 'Timber at cabin ', 'Hearth in cave ')
foreign = [o for o in objects if o.type not in ('EMPTY','CAMERA','LIGHT')
           and o.name not in allowed and not o.name.startswith(effects)
           and not (o.type=='FONT' and o.data.body in words)]
expected = landing['camera']
matrices = [(cam, Matrix(expected['world'])), (grid, Matrix(landing['grid']['world'])),
            (objects['Hub | house map'], Matrix(landing['world']))]
layer = scene.view_layers[0].layer_collection.children['Origin grid']
old, frame = layer.exclude, scene.frame_current
art = [objects[h['id']+' | '+part] for h in homes for part in ('rim','line','detail','gold')]
shafts = [objects[f'House {i:02} • shaft'] for i in range(12)]
assert len(set(art))==48 and len(set(shafts))==12
peak = 0.
try:
    layer.exclude = False
    for f in range(1,975):
        scene.frame_set(f)
        assert scene.camera==cam and grid['grid_alpha']>.85 and not grid.hide_render, (f,'lost landing')
        assert all(not o.hide_render and o.color[3]>.1 for o,_ in pins if o.type=='MESH'),(f,'missing cone')
        assert all(not part.hide_render and not part.hide_viewport and part.visible_camera and part.color[3]>.095
                   for part in art), (f,'drawing lost')
        assert all(not part.hide_render and not part.hide_viewport and part.visible_camera and part.color[3]>.1
                   for part in shafts), (f,'shaft lost')
        unexpected = [o.name for o in foreign if not o.hide_render and o.color[3]>.001]
        assert not unexpected, (f,'foreign opening objects',unexpected)
        error = max(abs(cam.data.lens-expected['lens']), abs(cam.data.sensor_width-expected['sensor_width']),
                    abs(cam.data.shift_x-expected['shift'][0]), abs(cam.data.shift_y-expected['shift'][1]),
                    max((o.matrix_world.translation-pos).length for o,pos in pins),
                    max(abs(x-y) for o,m in matrices for a,b in zip(o.matrix_world,m) for x,y in zip(a,b)))
        assert error<2e-6, (f,'registered view drift',error)
        peak=max(peak,error)
finally:
    layer.exclude = old
    scene.frame_set(frame)
out = Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else here.parent/'checks/reverse.json'
out.parent.mkdir(parents=True,exist_ok=True)
report = dict(inherited_frame=2346, entrance_sha256=signature, held_frames=[1,974], drawings=12,
              visible_arrowheads=12, visible_shafts=len(shafts), drawing_parts=len(art), replay_objects=extra, max_registration_error=peak)
out.write_text(json.dumps(report,indent=2)+'\n')
print('OPENING LOCK', report)
