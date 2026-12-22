"""Run in Blender against the saved Direction-06 scene, without changing the file."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from production import load,spans
spec=load();unit,first,last=list(spans(spec))[5]
s=bpy.context.scene
assert s.get('unit')==6 and s.camera and s.frame_end==unit['frames']
assert s.camera.data.lens==35 and len(s.timeline_markers)==unit['cues']
def at(name):return s.objects[name].matrix_world.translation.copy()
def end(name):
 ob=s.objects[name+' • head']
 return ob.matrix_world@Vector((0.,0.,1.))
def vec(name):return end(name)-at(name+' • shaft')
def screen(p):
 q=world_to_camera_view(s,s.camera,p)
 return Vector((1280*q.x,720*(1-q.y)))
s.frame_set(1)
for n,pos in [('houseboat',(670.6,553.8)),('cutter',(695,544.3))]:
 assert (screen(at('Pin | '+n))-Vector(pos)).length<.2
assert (screen(at('Distant | hearth'))-Vector((640,360))).length<.1
names=[o.name for o in s.objects if o.name.startswith('Pin | ')]
assert len(names)==13
widest=0
for f in [1,*range(652,902),*range(1330,1462),1550]:
 s.frame_set(f)
 pins=[at(n) for n in names]
 origin=at('Shaft | houseboat')
 v=[p-origin for p in pins]
 widest=max(widest,max(math.degrees(a.angle(b)) for a in v for b in v))
 if f==901:
  for n in ['Drum 1 engraved 07 price','Drum 2 engraved 10 capacity','Drum 3 engraved 13 time aboard']:
   assert s.objects[n].color[3]>.9
  assert (screen(at('Pin | cutter'))-screen(at('Pin | houseboat'))).length>220
print('Maximum separation in degrees',widest,flush=True)
assert widest<=5
s.frame_set(1550)
p=at('Pin | houseboat');m=end('Mean');o=at('Mean • shaft')
assert (m-at('Step • original • shaft')).length<1e-5
assert (sum((obj.matrix_world.translation for obj in s.objects if obj.name.startswith('Pin | ')),Vector())/13-m).length<1e-5
r=p-m
s.frame_set(1650)
w=vec('House mean').length
k=0;peak=0
for f in range(1650,2050):
 s.frame_set(f)
 u=vec('House mean');q=at('House mean • shaft')
 assert (at('Pin | houseboat')-p).length<1e-5
 assert (at('Step • original • shaft')-m).length<1e-5
 assert (end('Step • original')-p).length<.011
 h=screen(q+u)-screen(q)
 assert 0<h.x<-.45*h.y and h.y<0,(f,h)
 assert all(0<screen(k).x<1280 and 0<screen(k).y<720 for k in (q,q+u)),(f,screen(q))
 assert u.normalized().dot(r.normalized())>.99999
 if f<1760:
  peak=max(peak,abs(u.length-w))
  assert peak<.0001
 if f>1716:assert (q-o).length<.0001
 if f>=1760:
  assert u.length>=k-1e-5;k=u.length
s.frame_set(1950)
final_tip=end('House mean')
s.frame_set(2320)
print('Head visibility',s.objects['House mean • head'].color[3],'saved tip',final_tip,'visible point',at('House mean point'))
centroid=sum([at('Home pin %02d'%i) for i in range(12)],Vector())/12
assert (final_tip-at('House mean point')).length<.0001
assert (at('House mean point')-centroid).length<.0001
print('Verified incoming camera projection, both centroids, fixed step, 400 samples of the copy and extension. Peak translation length drift',peak)

radial=[(screen(at('Home pin %02d'%i))-screen(centroid)).length for i in range(12)]
assert max(radial)>3*min(radial)
assert (screen(at('Home pin 00'))-screen(at('Home pin 02'))).length<48
assert (screen(centroid)-Vector((640,360))).length<.1
print('Verified north-east displacement, uninterrupted copy, four-use reveal and adjacent cabin and cottage')
