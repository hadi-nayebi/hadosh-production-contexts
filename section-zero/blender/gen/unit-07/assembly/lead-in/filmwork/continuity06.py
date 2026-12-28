"""Export the two occupied concept slots and the flat house map from the evaluated film."""
from pathlib import Path
import bpy, hashlib, json
from mathutils import Vector
p=Path(__file__).resolve().parent
src=p/'unit6-build'
sc=bpy.context.scene
assert sc['unit']==6 and sc.frame_end==2346
spec=json.loads((src/'spec/map.json').read_text())
hub=json.loads((p/'concept-space.json').read_text())
assert hashlib.sha256((p/'sources/Concepts.blend').read_bytes()).hexdigest()==hub['meshes_sha256']
assert len(set(hub['slots']))==13
def mat(m):
    return [list(row) for row in m]
def point(key):
    return sc.objects[key].matrix_world.translation.copy()
def camera():
    cam=sc.camera
    return dict(world=mat(cam.matrix_world),lens=cam.data.lens,sensor_width=cam.data.sensor_width,
                shift=[cam.data.shift_x,cam.data.shift_y])
def grid(parent):
    ob,=[o for o in sc.objects if 'world_size' in o and o.parent==sc.objects[parent] and not o.hide_render]
    return dict(name=ob.name,world=mat(ob.matrix_world),size=ob['world_size'])
for child in sc.view_layers[0].layer_collection.children:
    child.exclude=False
sc.frame_set(1961)
o=point('Hub | common')
radius=hub['radius']
rays={}
for name,base,tip in [('boat','Mean • shaft','Hub | local'),('house','House mean • shaft','Tip | copy')]:
    d=point(tip)-o
    assert (point(base)-o).length<1.e-5 and abs(d.length-radius)<1.e-5
    rays[name]=dict(unit_vector=list(d.normalized()),tip=list(point(tip)))
samples={k:list(point('Tip | '+k)) for k in spec['fleet']}
assert len(samples)==13
avg=sum((Vector(t) for t in samples.values()),Vector())/13
assert (avg-point('Hub | local')).length<1e-5
shared=dict(frame=sc.frame_current,origin=list(o),radius=radius,active=rays,
            reserved=[k for k in hub['slots'] if k not in rays],
            camera=camera(),grid=grid('Hub | common guide'),boat_examples=samples)
sc.frame_set(sc.frame_end)
plane=sc.objects['Hub | house map'].matrix_world.copy()
assert (plane.translation-Vector(rays['house']['tip'])).length<1.e-5
assert (plane.col[2].xyz.normalized()-sc.camera.matrix_world.col[2].xyz.normalized()).length<1.e-5
homes=[]
for i,xy in enumerate(spec['home_spread']):
    label='Home %02d'%i
    pos=point('Tip | '+label)
    assert (plane@Vector((*xy,0.))-pos).length<1.e-5
    homes.append(dict(id=label,word=sc.objects['Tip | '+label]['word'],xy=xy,tip=list(pos),drawing=mat(sc.objects[label+' | building'].matrix_world)))
assert len(homes)==12 and not spec['house_grid']['z_axis']
end=dict(frame=sc.frame_current,axes=['era','size'],camera=camera(),world=mat(plane),
         grid=grid('Hub | house map'),homes=homes)
out={'shared_scene':shared,'next_entrance':end,'profiles_sha256':hub['meshes_sha256']}
(src/'continuity.json').write_text(json.dumps(out,indent=2)+'\n')
print('EXPORTED',len(rays),len(shared['reserved']),len(homes))
