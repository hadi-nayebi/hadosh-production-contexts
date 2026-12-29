import bpy,sys,json
from pathlib import Path
root=Path(__file__).resolve().parent
src=root/'Chapter-1';sys.path[:0]=[str(src),str(src/'kit')]
def remove(scene):
 pins=[o for o in scene.objects if o.parent and o.parent.name.startswith("Map pin | ") and o.name.startswith("Porcelain pin")]
 for p in pins:
  # The first 18 Unit 4 frames key shadow visibility back on.
  # Mute that curve on marker meshes only, leaving the origin and real props intact.
  action=p.animation_data and p.animation_data.action
  if action:
   for curve in action.fcurves:
    if curve.data_path=='visible_shadow':curve.mute=True
  for k in ('visible_camera','visible_shadow','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter'):setattr(p,k,False)
 print('Excluded endpoints',len(pins),flush=True)
 assert len(pins) in (24,26)
 return pins
if __name__=='__main__':
 target=root/'check'
 target.mkdir(exist_ok=True)
 sc=bpy.context.scene
 pins=remove(sc)
 if sc.frame_end==4084:
  from u3.exposure import capture
  capture(sc,target/'B033.png',json.load(open(src/'unit3-build/layout.json'))['shutter'],0)
 else:
  from map4 import capture
  capture(sc,target/'B040.png',697)
