"""Check a render for a moved object, a restored hold and a crossed camera near plane.
Run in Blender with --factory-startup, --background and --python-exit-code 1.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bpy
import studio
import fast
from mathutils import Vector

s=studio.reset()
s.render.resolution_x,s.render.resolution_y=320,180
s.camera.location=(0,0,4)
s.camera.rotation_euler=(0,0,0)
s.camera.data.clip_start=.1
ink=studio.mat('Ink','#253342')
face=studio.emit('Face','#EECA84')
s.frame_set(1)
a=studio.box('Tile',(0,0,.12),(1.4,.42,.05),ink,.024)
word=studio.text('Word','SIZE',(0,0,.027),.34,face,parent=a,bevel=0)
blank=bytes([251,234,210])*(320*180)
r=fast.Renderer(s,[a,word],blank)
bpy.context.view_layer.update()
start=r.render()
assert start!=blank and len(start)==len(blank)
a.location.x=.7
bpy.context.view_layer.update()
move=r.render()
assert move!=start and move!=blank
a.location.x=0
bpy.context.view_layer.update()
assert r.render()==start
a.scale=(1e-5,)*3
bpy.context.view_layer.update()
assert r.render()==blank
a.scale=(1,)*3
a.location.z=3.92
a.rotation_euler.y=.7
bpy.context.view_layer.update()
near=r.render()
assert near!=blank and len(near)==len(blank)
r.close()
print('Geometry, hold, disappearance and near clip pass.')

# Texture and type must disappear together, including their shadows.
a.rotation_euler.y=0
a.location=(0,0,.12)
a.scale=(1,1,1)
for obj in (a,word):obj['dissolves']=[1,31,0]
bpy.context.view_layer.update()
r=fast.Renderer(s,[a,word],blank)
def exposure(t):
 for obj in (a,word):obj.color[3]=t
 bpy.context.view_layer.update()
 return r.render()
full,half,none=map(exposure,(1.,.5,0.))
assert full!=half and half!=none and none==blank
assert all(min(x,z)<=y<=max(x,z) for x,y,z in zip(full,half,none))
assert exposure(1.)==full
r.close()
print('Dissolve, clearance of lettering, shadow and return passed.')
