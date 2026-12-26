"""Run from Blender 4.3.2 with --background --factory-startup --python build.py"""
from pathlib import Path
import bpy,sys,os,json
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
import choreography
sc=choreography.build()
import cues
cues.apply_lead(sc)
cues.attach(sc)
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=15
sc.render.filepath='//frames/'
sc.render.use_sequencer=False
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.region_3d.view_perspective='CAMERA'
  a.spaces.active.overlay.show_overlays=False
  a.spaces.active.shading.color_type='MATERIAL'
  a.spaces.active.shading.light='STUDIO'
  a.spaces.active.shading.show_cavity=True
  a.spaces.active.shading.show_shadows=True
  a.spaces.active.region_3d.view_camera_zoom=10
sc.frame_set(119+cues.LEAD)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
for face in bpy.data.fonts:
 if face.packed_file:face.filepath="//../fonts/"+Path(face.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(R/'Atelier.blend'),compress=True)
