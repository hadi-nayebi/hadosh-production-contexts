"""Read back the saved scene in Blender 4.3.2. Validate delivery-critical motion and framing."""
import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector,Matrix
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'kit'))
import print04,lift04
s=bpy.context.scene
O=s.objects
def matrixerror(a,b):
    return max(abs(x-y) for r,q in zip(a,b) for x,y in zip(r,q))
assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,1962,30,1.)
assert all(l.filepath.startswith('//') and not l.is_missing for l in bpy.data.libraries)
print("Fonts",[(f.name,f.filepath)for f in bpy.data.fonts if f.users],flush=True)
assert all(f.filepath=='<builtin>' or f.packed_file or (f.filepath.startswith('//') and Path(bpy.path.abspath(f.filepath)).is_file()) for f in bpy.data.fonts if f.users)
assert not [o.name for o in O if o.is_missing]
s.frame_set(1)
start=json.loads((base/'start04.json').read_text())
proof={'opening_camera_error':matrixerror(s.camera.matrix_world,start['camera']),
       'opening_position_error':max((O[n].matrix_world.translation-Vector(v)).length for n,v in start['opening'].items())}
assert max(proof.values())<.0001,proof
assert (O['Hub | tray'].matrix_world.translation-Vector(start['hub'])).length<.00001
assert s.camera.data.lens==start['lens'] and s.camera.data.sensor_width==start['sensor']
roots=[o.name[9:] for o in O if o.name.startswith('Vector | ')]
assert len(roots)==13,roots
errs=[]
for boat,aim in start['apices'].items():
    cone=next(c for c in O['Head | '+boat].children if c.type=='MESH')
    pt=max((cone.matrix_world @ v.co for v in cone.data.vertices),key=lambda p:(p-Vector(start['hub'])).length_squared)
    errs.append((pt-Vector(aim)).length)
assert len(errs)==12 and max(errs)<.00001,errs
print('APICES',len(errs),max(errs),flush=True)
def box(name):
    a,b,c,d,z,Z=print04.bounds(s,name)
    assert z>0
    return (1280*a,1280*b,720*c,720*d)
def gap(a,b):
    return max(b[0]-a[1],a[0]-b[1],b[2]-a[3],a[2]-b[3])
def finite(o):
    return all(math.isfinite(x) for r in o.matrix_world for x in r)
def close(f,obs):
    assert all(finite(obj) for obj in obs), ('non-finite',f)
elevations=[]
minima={'coordinate':1e6,'speed_model':1e6,'patrol':1e6,'trireme':1e6,'label_margins':1e6,'map_gaps':1e6}
def check(key,val,f):
    if val<minima[key]: minima[key]=round(val,3)
    assert val>0,(key,val,f)
def margins(b):
    return min(b[0],1280-b[1],b[2],720-b[3])
checked=0
frames=set(range(1,1963,5))|set(range(120,330))|set(range(982,1294))|{97,697,749,1842,1950,1962}
for f in sorted(frames):
    s.frame_set(f)
    hub=O['Hub | tray'].matrix_world.translation
    close(f,[s.camera,O['B043 | Patrol course'],O['Connection | Patrol']])
    if f in {1,97,697,1000,1186,1281,1961,1962}: close(f,O)
    for boat in roots:
        root,shaft,head,pin=[O[k+' | '+boat] for k in ('Vector','Shaft','Head','Map pin')]
        close(f,[root,shaft,head,pin])
        assert (root.matrix_world.translation-hub).length<.00001,(f,boat)
        a,b=lift04._ends(shaft)
        assert min((a-hub).length,(b-hub).length)<.0001,(f,boat,'shaft')
        checked+=1
    if 97<=f<=1842:
        angle=math.degrees(math.asin(s.camera.matrix_world.col[2].z))
        elevations.append(angle)
        assert 5<=angle<=10,(angle,f)
    if 9<=f<=527:
        card=box('Rim | speedboat')
        check('coordinate',gap(card,box('Coordinates | ink.001')),f)
        for tag in (card,box('Rim | houseboat')):
            check('label_margins',margins(tag),f)
        if 213<=f<=514:
            check('speed_model',gap(card,box('Fleet | Speedboat')),f)
    if 633<=f<=1842:
        cards=[box('Rim | '+name) for name in roots]
        for i,a in enumerate(cards):
            check('label_margins',margins(a),f)
            for b in cards[:i]:check('map_gaps',gap(a,b),f)
    if 983<=f<=1289:
        cutter=box('Fleet | Cutter')
        check('patrol',gap(cutter,box('Rim | cutter')),f)
        check('trireme',gap(cutter,box('Rim | trireme')),f)
proof.update(samples=len(frames),shafts=checked,pixel_clearance=minima,angle=[min(elevations),max(elevations)])
print('MAP',proof,flush=True)
ref=json.loads((base/'unit4-build/assets/CRT-05.json').read_text())
for f in (1961,1962):
    s.frame_set(f)
    assert not s.camera.data.dof.use_dof
    assert matrixerror(s.camera.matrix_world,ref['camera'])<1e-6
    assert matrixerror(O['Hub | local'].matrix_world,ref['local'])<1e-6
    assert (O['Amber • CRT phosphor'].matrix_world.translation-Matrix(ref['amber']).translation).length<1e-6
proof['cutter']=lift04.verify(s)
proof['print']=print04.verify(s,exposure=base/'unit4-build/B040-exposure.png')
print('UNIT4 CHECK',json.dumps(proof,sort_keys=True),flush=True)
