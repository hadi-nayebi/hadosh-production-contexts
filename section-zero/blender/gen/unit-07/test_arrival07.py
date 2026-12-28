"""Unit 7 entrance study with the preceding camera and two actual grid envelopes.

Evaluate the incoming 282 frames in Blender. This exercises the production
pose functions, transforms, grid timings and alpha curves. No production
scene or private recording is supplied, and no study output is retained.
"""
import ast
import json
import math
from math import sin,cos,radians
from pathlib import Path
from types import SimpleNamespace
import tempfile
import sys

import bpy
from mathutils import Vector as V, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kit'))
import grid_asset as ga
P=HERE/'filmwork'
LEAD=HERE/'assembly/lead-in/filmwork'
S=LEAD/'unit6-build/spec'
assert bpy.app.version==(4,3,2)


class B:
    @staticmethod
    def spec(root,name):
        return json.loads((Path(root)/(name+'.json')).read_bytes())


def helpers():
    tree=ast.parse((P/'fleet.py').read_text())
    names={'smooth','curve','keys','vec','orbit'}
    tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert {n.name for n in tree.body}==names
    exec(compile(tree,'fleet.py','exec'),globals())


helpers()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.resolution_x=1280
sc.render.resolution_y=720
sc.render.resolution_percentage=100
sc.render.fps=30
sc.frame_end=2346
spec=B.spec(S,'map')
O=V(spec['origin'])
d4=V(spec['direction']).normalized()
FAR=O-d4*spec['distance']
receiving=B.spec(P/'unit7-build/spec','entrance')
entry=receiving['next_entrance']
assert entry['frame']==2346 and (FAR-V(receiving['shared_scene']['origin'])).length<1e-5

# Only earlier frames use the outgoing fleet camera in entrance.json.
# Avoid the private scene loader at import time. Keep the entire pose code.
src=ast.parse((LEAD/'camera06.py').read_text())
src.body=[n for n in src.body if not (isinstance(n,ast.ImportFrom) and n.module=='fleet')
           and not (isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='E' for x in n.targets))]
module=globals().copy()
exec(compile(src,'camera06.py','exec'),module)
view=SimpleNamespace(**module)
target=FAR+view.H*view.Z
assert (target-Matrix(entry['grid']['world']).translation).length<1e-5
assert (target-V(receiving['shared_scene']['active']['house']['tip'])).length<1e-5


def object_at(name,data=None,p=(0,0,0)):
    ob=bpy.data.objects.new(name,data)
    sc.collection.objects.link(ob)
    ob.location=p
    ob.rotation_mode='QUATERNION'
    return ob


# Record a baseline for the same house path with only the revised turn disabled.
first,stop,lag=view.C['settle_turn']
view.C['settle_turn'][2]=0.
frames=range(2065,2347)
old={f:view.camera_pose(f) for f in frames}
view.C['settle_turn'][2]=lag
view.shot.cache_clear()
new={f:view.camera_pose(f) for f in frames}
for f in range(first,stop):
    t,g,roll=view.arrival(f)
    t1,g1,roll1=view.arrival(f+1)
    assert t1>t and g1>g and roll1>roll,(f,t,t1,g,g1)
old_travel=max((old[f][0]-old[f-1][0]).length for f in frames if f>2065)
new_travel=max((new[f][0]-new[f-1][0]).length for f in frames if f>2065)
assert new_travel<old_travel
for f in frames:
    if f<=first or f>=stop:
        a,b=old[f],new[f]
        assert (a[0]-b[0]).length<.000001 and abs(a[1].dot(b[1]))>.999999,(f,a,b)
cam=object_at('Incoming camera',bpy.data.cameras.new('Continuous lens'))
sc.camera=cam
cam.data.sensor_width=36
cam.data.clip_start=.0001
cam.data.clip_end=65
rot=[]
for f in frames:
    q=new[f][1].copy()
    if rot and q.dot(rot[-1][1])<0:q.negate()
    rot.append((f,q))
vec(cam,'location',[(f,new[f][0]) for f in frames])
vec(cam,'rotation_quaternion',rot)
keys(cam.data,'lens',0,[(f,view.shot(f)[2]*36/1280) for f in frames])
keys(cam.data,'shift_x',0,[(f,(640-view.shot(f)[3].x)/1280) for f in frames])
keys(cam.data,'shift_y',0,[(f,(view.shot(f)[3].y-360)/1280) for f in frames])


def grid(key,point):
    data=spec[key]
    begin,last=data['window']
    fade=data.get('exit',24)
    name=data['name']
    ob=object_at(name,p=point)
    event=ga.Occurrence(name,key,point,1.,appear=begin,leave=last+1+(fade if last>=2346 else 0),
                        open_len=data['open'],exit_len=fade,z_axis=data['z_axis'],level=data.get('level',1.))
    ob['grid_alpha']=0.
    ob['window']=[begin,last]
    ob['full_window']=list(event.window())
    ga._key_fc(ob,'["grid_alpha"]',0,event.alpha_keys(),'BEZIER')
    return ob


shared=grid('common_grid',FAR)
local=grid('house_grid',target)
local.rotation_quaternion=view.landing.copy()
# Execute the real handoff from the upstream build, including the fade cutoff.
build=(LEAD/'build06.py').read_text()
i=build.index("hold=view.C['settle_turn'][0]")
j=build.index("sc['unit_revision']",i)
exec(compile(build[i:j],'build06.py','exec'),globals())
common_name,local_name=shared.name,local.name
with tempfile.TemporaryDirectory() as root:
    path=str(Path(root)/'incoming.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path,use_scripts=False)
    sc=bpy.context.scene
    cam=sc.camera
    shared,local=(sc.objects[n] for n in (common_name,local_name))
    steps=[]
    projected=[]
    overlap=[]
    visible=[[],[]]
    prev=None
    def pixel(p):
        a=world_to_camera_view(sc,cam,p)
        assert a.z>0
        return V((a.x*1280,(1-a.y)*720))
    for f in frames:
        sc.frame_set(f)
        q=cam.matrix_world.to_quaternion()
        if prev is not None:
            delta=prev.rotation_difference(q).angle
            steps.append((math.degrees(min(delta,math.tau-delta)),f))
        prev=q
        projected.append(pixel(target))
        a,b=shared['grid_alpha'],local['grid_alpha']
        if a>.00001 and b>.00001:overlap.append(f)
        if a>=spec['common_grid']['min_visible_alpha']:visible[0].append(f)
        if b>.00001:visible[1].append(f)
        if f>=2252:
            assert (projected[-1]-V((640,360))).length<.02,(f,projected[-1])
    origin=projected[0]
    errors=[(p-origin.lerp(V((640,360)),smooth((f-2065)/187))).length for f,p in zip(frames,projected)]
    reference=Matrix(entry['camera']['world'])
    residual=max(abs(cam.matrix_world[i][j]-reference[i][j]) for i in range(4) for j in range(4))
    old_peak=max(math.degrees(old[f-1][1].rotation_difference(old[f][1]).angle) for f in frames if f>2065)
    print('LAND07 turn before and after',old_peak,max(steps),'house path error px',max(errors),
          'camera difference',residual,'grid handoff',visible[0][-1],visible[1][0],'overlap',len(overlap),flush=True)
    print('LAND07 peak movement before and after',old_travel,new_travel,flush=True)
    assert max(steps)[0]<1.28 and max(steps)[0]<old_peak
    assert not overlap and visible[0][-1]<visible[1][0] and 2205 in visible[1]
    assert max(errors)<.03
    assert residual<.00004 and abs(cam.data.lens-entry['camera']['lens'])<.0001
    assert abs(cam.data.shift_x)+abs(cam.data.shift_y)<.000001
    assert abs(local.matrix_world.to_quaternion().dot(Matrix(entry['grid']['world']).to_quaternion()))>.999999
