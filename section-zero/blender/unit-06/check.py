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
s.frame_set(1550)
p=at('Pin | houseboat');m=end('Mean');o=at('Mean • shaft')
assert (m-at('Step • original • shaft')).length<1e-5
assert (sum((obj.matrix_world.translation for obj in s.objects if obj.name.startswith('Pin | ')),Vector())/13-m).length<1e-5
r=p-m
s.frame_set(1572)
w=vec('House mean').length
k=0;peak=0
for f in range(1572,1940):
 s.frame_set(f)
 u=vec('House mean');q=at('House mean • shaft')
 assert (at('Pin | houseboat')-p).length<1e-5
 assert (at('Step • original • shaft')-m).length<1e-5
 assert (end('Step • original')-p).length<.011
 assert u.normalized().dot(r.normalized())>.99999
 if f<1695:
  peak=max(peak,abs(u.length-w))
  assert peak<.0001
 if f>1635:assert (q-o).length<.0001
 if f>=1695:
  assert u.length>=k-1e-5;k=u.length
s.frame_set(1905)
final_tip=end('House mean')
s.frame_set(2200)
print('Head visibility',s.objects['House mean • head'].color[3],'saved tip',final_tip,'visible point',at('House mean point'))
centroid=sum([at('Home pin %02d'%i) for i in range(12)],Vector())/12
assert (final_tip-at('House mean point')).length<.0001
assert (at('House mean point')-centroid).length<.0001
print('Verified incoming camera projection, both centroids, fixed step, 368 samples of the copy and extension. Peak translation length drift',peak)
