"""Isolated 720p projection study using the production camera, font and label rig.

Only the settled transport interval is exercised here. The full proof in
storycheck07 uses the actual upstream scene, carried tips and recorded timing.
"""
import ast
from bisect import bisect_right
import hashlib
import json
import math
from math import cos, pi, radians, sin
from pathlib import Path
import sys
import tempfile
import bpy
from mathutils import Matrix, Quaternion, Vector as V

DIR=Path(__file__).resolve().parent
P=DIR/'filmwork'
S=P/'unit7-build/spec'
sys.path.insert(0,str(P))
from clock07 import retime, shot_frame
from purposecheck07 import inspect_purpose
assert bpy.app.version==(4,3,2)


class B:
    @staticmethod
    def spec(folder,name):
        return json.loads((Path(folder)/(name+'.json')).read_bytes())


def definitions(name,names):
    # Isolate functions from builder modules that open the preceding scene
    # at module level. Never replace the production libraries or their pins.
    path=P/(name+'.py')
    tree=ast.parse(path.read_text())
    tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    assert set(names.split())=={n.name for n in tree.body}
    exec(compile(tree,str(path),'exec'),globals())


def add(o,group):
    sc.collection.objects.link(o)
    return o


definitions('fleet','ob solid empty keys curve vec smooth visible')
definitions('build07','time point rot interp screen ease label fade values')
definitions('houses07','D6 ts')
definitions('concepts07','avg factor place length_fraction shortstep full heading origin swing loc2 tag')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.resolution_x=1280
sc.render.resolution_y=720
sc.render.resolution_percentage=100
sc.render.fps=30
sc.frame_end=3160
F=lambda t:max(1,round(t*30)+1)
end=2620
cam=solid(add(bpy.data.objects.new('Camera',bpy.data.cameras.new('Lens')),''),(1,1,1,1))
sc.camera=cam
cam.data.sensor_width=36
cam.data.clip_start=.0005
cam.data.clip_end=80
font=DIR.parents[1]/'opening/fonts/Lora_700Bold.ttf'
assert hashlib.sha256(font.read_bytes()).hexdigest()=='7d74015e950c2fb66519c7295b8155621d22200ae2ca2a4c6b43ce3c490cac87'
fontcache={'Lora':bpy.data.fonts.load(str(font))}
tags=[]
mesh=add(bpy.data.objects.new('Mean • shaft',bpy.data.meshes.new('Material holder')),'')
mesh.data.materials.append(bpy.data.materials.new('Ink'))
revision=B.spec(S,'revision')
e=B.spec(S,'entrance')
spec=B.spec(S,'map')
hub=e['shared_scene']
Q=Matrix(e['next_entrance']['world']).to_quaternion()
base=V(hub['origin'])
house=V(hub['active']['house']['tip'])
R=hub['radius']
exec((P/'orbit07.py').read_text(),globals())
K=orbitdata
b0=V(hub['active']['boat']['tip'])
boats={k:V(p)-b0 for k,p in hub['boat_examples'].items()}
ideas={k:V(p) for k,p in spec['illustration'].items()}
dev={**ideas,'transport':boats['carrack'],'patrol':boats['cutter'],
     'sport':avg([boats[n] for n in spec['groups']['sport']])}
directions={k:v.normalized() for k,v in dev.items()}
cuts={k:(ts(g['start']+j*.10),ts(g['settle']-.088*(len(g['rays'])-1-j)))
      for g in K['families'].values() for j,k in enumerate(g['rays'])}
assert all(ts(75.94)<cuts[k][0] for k in directions)
targets=directions
grow={}
point('Hub | common',base)
point('Hub | house map',house)
for k in ('wood','transport'):
    point('Carried tip | '+k,base+directions[k]*R)
samples={f:pose(time(f)) for f in range(1200,end+1)}
for f in range(1200,end):
    if samples[f][1].dot(samples[f+1][1])<0:samples[f+1][1].negate()
source=range(1201,end,2)
vec(cam,'location',[(f,samples[f][0]) for f in source],'LINEAR')
vec(cam,'rotation_quaternion',[(f,samples[f][1]) for f in source],'LINEAR')
for k,i in [('lens',2),('shift_x',0),('shift_y',1)]:
    keys(cam.data,k,0,[(f,samples[f][2] if k=='lens' else samples[f][3][i]) for f in source],'LINEAR')
for k,dx,dy,a in K['purpose_labels']:
    tag(k,dx,dy,a,ts(75.94),col=(1.,.7,.5),title='intro '+k)
retime(bpy.data.actions)
with tempfile.TemporaryDirectory() as temp:
    path=str(Path(temp)/'projection.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path,use_scripts=False)
    scene=bpy.context.scene
    inspect_purpose(scene)
    # Run the same film entry point on two disposable projection frames. No
    # upstream scene, sound or production pin is ever read or written here.
    import os
    import shutil
    import subprocess
    import framecheck07 as checks
    sandbox=Path(temp)/'two frames'
    holder=sandbox/'filmwork'
    takes=sandbox/'audio-work'
    testspec=holder/'unit7-build/spec'
    theater=holder/'unit7-build/Picture-07-GEN.blend'
    for d in (testspec,takes,holder/'sources'):
        d.mkdir(parents=True)
    for name in ('review07','render07','framecheck07','proof07','cadence07','clock07',
                 'orbit07','build07','concepts07'):
        shutil.copyfile(P/(name+'.py'),holder/(name+'.py'))
    for name in ('orbit.json','revision.json'):
        shutil.copyfile(S/name,testspec/name)
    # Placeholders test only the cache's input dependencies.
    for name in ('cues07.json','Unit-07.wav'):
        (takes/name).write_bytes(b'fixture')
    dummy=holder/'sources/fleet06.blend'
    dummy.write_bytes(b'fixture')
    (testspec/'pins.json').write_text(json.dumps(
        dict(filmwork={},rig={'sources/fleet06.blend':checks.sha(dummy)})))
    scene['grid_done']=3160
    scene.render.engine='CYCLES'
    scene['edit_identity']=json.dumps(checks.edit(holder),sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(theater),copy=True)
    frames=sandbox/'frames'
    def attempt(task='render',reason=None):
        cmd=['python3','review07.py',task,'--frames',str(frames),'--start','2158','--end','2159',
             '--out',str(sandbox/'not-a-movie.mp4')]
        env=dict(os.environ,BLENDER=bpy.app.binary_path,THREADS='2',SIZE='100',SAMPLES='1')
        result=subprocess.run(cmd,cwd=holder,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if reason:
            assert result.returncode and reason in result.stdout,result.stdout[-5200:]
        else:
            assert not result.returncode,result.stdout[-5200:]
    attempt()
    one,two=frames/'02158.png',frames/'02159.png'
    stamp=checks.sha(frames/'render-inputs.json')
    assert checks.intact(one,2158,stamp) and checks.intact(two,2159,stamp)
    before=one.stat().st_mtime_ns
    attempt()
    assert before==one.stat().st_mtime_ns
    two.write_bytes(one.read_bytes()+b'wrong frame')
    attempt('encode','unverified renders')
    attempt()
    assert before==one.stat().st_mtime_ns and checks.intact(two,2159,stamp)
    (testspec/'orbit.json').write_text('{}')
    attempt(reason='Different source scene')
    print('CACHE07 reopened two frames, repaired one and rejected a mismatched orbit',flush=True)
    # The old placement must actually fail this same gate.
    _,dx,dy,_=next(r for r in K['purpose_labels'] if r[0]=='transport')
    root=scene.objects['Text position | intro transport']
    root.delta_location=((-121-dx)*.000012,(26+dy)*.000012,0)
    try:
        inspect_purpose(scene)
    except AssertionError as error:
        assert error.args[0][0]=='transport nearer to a different tip',error
        print('PURPOSE07 detected previous ambiguous placement',error,flush=True)
    else:
        raise AssertionError('previous offset unexpectedly passed')
