"""Verify projected clearance and stable registration before releasing this unit."""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as ndc
s=bpy.context.scene
def bounds(o):
 return [o.matrix_world@Vector(p) for p in o.bound_box]
def pixels(o):
 v=[ndc(s,s.camera,p) for p in bounds(o)]
 return min(p.x*1280 for p in v),max(p.x*1280 for p in v)
def get(name):return bpy.data.objects[name]
lead=s["lead_frames"]
s.frame_set(119+lead)
angle=get('B008 | closing hinge')
ref=get('Dictionary | lift or move this root')
def walk(ob):
 if ob.type in ('MESH','FONT','CURVE'):yield ob
 for child in ob.children:yield from walk(child)
def envelope(ob):
 l,r=zip(*(pixels(o) for o in walk(ob)))
 return min(l),max(r)
def right(ob):return max(v.x for o in walk(ob) for v in bounds(o))
for f in (119,355):
 s.frame_set(f+lead)
 left,right_edge=envelope(get('B001 | Numbers' if f==119 else 'B003 | First numbers'))
 book=envelope(ref)[1]
 crt=envelope(get('Workshop | CRT terminal and keyboard'))[0]
 assert min(left-book,crt-right_edge)>12
 print('ALIGN',f,left,right_edge,book,crt,left-book,crt-right_edge)
s.frame_set(1180+lead)
tray=bounds(get('B008 | Tray • fluted stoneware'))
mintray=min(p.x for p in tray)
gap=mintray-right(ref)
print('Tray / book gap',gap)
assert gap>.08
for f in (1,666,1107):
 s.frame_set(f+lead)
 assert get('B008 | Tray • drop').location.z>19.9
print('CHECKED')
