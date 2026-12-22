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
# Inspect the saved camera, independent of the builder and its easing.
samples=[]
for f in range(1333,1646):
 s.frame_set(f)
 q=screen(m);tip=screen(p)
 samples.append(((tip-q).length,tip,q,(s.camera.matrix_world.translation-m).length))
width=[z[0] for z in samples]
speed=max((b[1]-a[1]).length for a,b in zip(samples,samples[1:]))
print('Local step in pixels',min(width),max(width),'peak houseboat motion in pixels per frame',speed,flush=True)
assert min(width)>319 and max(width)<380 and speed<5
assert max(z[3] for z in samples)<=samples[0][3]*1.01
assert all(0<a[1].x<1280 and 0<a[1].y<720 for a in samples)
assert max(z[3] for z in samples[140:])-min(z[3] for z in samples[140:])<.0001
k=0;on_screen=0;remaining=(m-o).length
for f in range(1646,2050):
 s.frame_set(f)
 u=vec('House mean');q=at('House mean • shaft')
 assert (at('Pin | houseboat')-p).length<1e-5
 assert (at('Step • original • shaft')-m).length<1e-5
 assert (end('Step • original')-p).length<.011
 h=screen(q+u)-screen(q)
 assert 0<h.x<-.45*h.y and h.y<0,(f,h)
 assert all(0<screen(k).x<1280 and 0<screen(k).y<720 for k in (q,q+u)),(f,screen(q))
 assert u.normalized().dot(r.normalized())>.99999
 gap=(q-o).length
 assert gap<=remaining+.00001
 assert u.length>=k-1e-5 and h.length>=on_screen-.012,(f,h.length,on_screen)
 if 1654<=f<=1820:
  assert gap<remaining and u.length>k,(f,gap,remaining,u.length,k)
 if f>=1830:assert gap<.0001
 remaining=gap;k=u.length;on_screen=h.length
 if f in (1646,1711,1741,1771,1801,1830):
  print('frame',f,'distance remaining',round(gap,6),'length',round(k,6),'pixels',round(h.length,2),flush=True)
assert k>13*r.length and on_screen>450
s.frame_set(1950)
final_tip=end('House mean')
s.frame_set(2320)
print('Head visibility',s.objects['House mean • head'].color[3],'saved tip',final_tip,'visible point',at('House mean point'))
centroid=sum([at('Home pin %02d'%i) for i in range(12)],Vector())/12
assert (final_tip-at('House mean point')).length<.0001
assert (at('House mean point')-centroid).length<.0001
print('Verified incoming camera projection, both centroids, fixed step, coupled travel and growth.')

radial=[(screen(at('Home pin %02d'%i))-screen(centroid)).length for i in range(12)]
assert max(radial)>3*min(radial)
assert (screen(at('Home pin 00'))-screen(at('Home pin 02'))).length<48
assert (screen(centroid)-Vector((640,360))).length<.1
print('Verified north-east displacement, uninterrupted copy, four-use reveal and adjacent cabin and cottage')
