"""Create a visual walkthrough from four linked native Blender scenes."""
from pathlib import Path
import bpy,os
root=Path(os.environ.get('OPENING_DIR',str(Path(__file__).resolve().parent))).resolve()
out=root/'Direction-Picture.blend'
s=bpy.context.scene
s.name='Direction • Opening • Picture'
ed=s.sequence_editor_create()
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1280,720,100
s.render.fps=30;s.render.fps_base=1;s.render.use_sequencer=True
s.frame_start=1;s.frame_end=10125
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.sequencer_colorspace_settings.name='sRGB'
s.render.image_settings.file_format='PNG'
s.render.filepath='//exports/frame-'
s.render.use_compositing=False
t=bpy.data.texts.new('START HERE • Picture')
t.write('DIRECTION    /    SECTION ZERO\n\nThe first four units\n30 fps     05:37.500\n\nThis is the picture timeline.\nIt links four editable scenes.\nThe recordings are separate.\n\nChoose a marker and press F12\nto render a camera frame.\nOpen each file for keyframes,\ntext, lighting and models.\n\n')
f=1
for i,n in enumerate([1290,2782,4145,1908],1):
 p=root.parent/'unit-01/Atelier.blend' if i==1 else root/f'Picture-0{i}.blend'
 with bpy.data.libraries.load(str(p),link=True) as (src,dst):
  assert len(src.scenes)==1
  dst.scenes=list(src.scenes)
 scene=dst.scenes[0];assert scene.frame_end==n
 strip=ed.sequences.new_scene(f'0{i}   /   '+['Workshop','One number','The plane','The third number'][i-1],scene,1,f)
 strip.scene_input='CAMERA'
 strip.lock=i==1;strip.select=False;strip.color_tag=['COLOR_04','COLOR_05','COLOR_03','COLOR_02'][i-1]
 assert strip.frame_final_end==f+n
 s.timeline_markers.new('0%d'%i,frame=f)
 t.write(f'0{i}   {f}–{f+n-1}\n{p.name}\n\n')
 f+=n
assert f==10126 and not bpy.data.sounds
t.cursor_set(0,character=0)
s.frame_set(1)
for ar in bpy.context.screen.areas:
 if ar.type=='FILE_BROWSER':
  ar.type='TEXT_EDITOR';sp=ar.spaces.active;sp.text=t;sp.top=0
  sp.show_line_numbers=False;sp.show_word_wrap=True;sp.show_syntax_highlight=False
 elif ar.type=='SEQUENCE_EDITOR':
  sp=ar.spaces.active;sp.show_region_ui=False
  if sp.view_type=='SEQUENCER':
   sp.show_seconds=True
   with bpy.context.temp_override(area=ar,region=next(r for r in ar.regions if r.type=='WINDOW')):
    bpy.ops.sequencer.view_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('STARTS',[i.frame_final_start for i in ed.sequences])
