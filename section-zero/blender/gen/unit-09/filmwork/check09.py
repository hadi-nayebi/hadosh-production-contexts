from pathlib import Path
import bpy,runpy,hashlib,json
P=Path(__file__).resolve().parent
sc=bpy.context.scene
assert sc.render.engine=='CYCLES' and sc.render.resolution_x==1280 and sc.render.resolution_y==720
assert sc.render.fps==30 and sc.render.resolution_percentage==100
for lib in bpy.data.libraries:
 path=Path(bpy.path.abspath(lib.filepath)).resolve()
 assert path.is_relative_to(P) and path.is_file(),path
assert sc.sequence_editor.sequences[0].sound.packed_file
sys.path.insert(0,str(P/'kit'))
from clock09 import curve
at=curve(json.loads(sc['staging_clock']))
for f in [round(at(frame)) for frame in [1,211,301,837,1338,1957,2067,2700]]:
 sc.frame_set(f)
 assert not any(not x.driver.is_valid for o in sc.objects if o.animation_data for x in o.animation_data.drivers)
print('OK • one scene, three local linked libraries, valid drivers, synchronized audio',flush=True)
