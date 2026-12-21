"""Blender 4.3.2 builder. Start from ../unit-01/Atelier.blend."""
import sys,os,json,bpy,importlib
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
import stage
u=int(os.environ['UNIT'])
cue=json.loads((R/'sound'/f'u{u}.json').read_text())
s=stage.workshop()
s.frame_end=cue['frames'];s.name=['','','02 • One number','03 • Plane and direction','04 • A third number'][u]
s['unit']=u;s['preceding frames']=[0,0,1290,4072,8217][u]
objs=set(bpy.data.objects)
importlib.import_module({2:'revision',3:'transition',4:'spatial'}[u]).build(s)
if u in (2,4):
 import dissolve
 dissolve.assemble(s)
new=set(bpy.data.objects)-objs
for o in new:o['lesson']=u
guide=bpy.data.texts.new('START HERE • Direction')
guide.write(s.name+'   /   30 fps   /   1–'+str(s.frame_end)+'\n\n')
guide.write('Press Shift + Left Arrow to rewind. Use F12 for camera lighting.\nThe marker list gives the local frame of every cue. Select a named\nobject or its parent to adjust one event in the Dope Sheet.\n\n')
for row in cue['beats']:
 s.timeline_markers.new(row['id'],frame=row['start'])
 guide.write('%s    %d–%d\n%s\n'%(row['id'],row['start'],row['end'],row['text']))
 guide.write('   '.join('%d %s'%(f,w) for f,w in row['words'])+'\n\n')
s.frame_set({2:753,3:2060,4:730}[u])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(R/f'Picture-0{u}.blend'),compress=True)
print("FRESH",u,len(new))
