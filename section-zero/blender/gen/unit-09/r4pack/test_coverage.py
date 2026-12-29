"""Compare evaluated camera, projected boat and staged object states outside the R4 edit windows.

Run under Blender 4.3.2 with -- prior_scene revised_scene 406:1755,2161:2565.
This tests evaluated object channels. Full RGB comparisons are a separate test.
"""
import bpy,hashlib,sys,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

old,new,ranges=sys.argv[-3:]
with (Path(old)/'filmwork/unit9-final/Picture-09-GEN.blend').open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='d2afa8b705b00bd99eb718157212dc6722b25ecc9e77ac8fe3ad6626c18d5f88'
covered=set()
for pair in ranges.split(','):
    a,b=map(int,pair.split(':'))
    assert 1<=a<=b<=2700
    covered.update(range(a,b+1))
checks=sorted(set(range(1,2701))-covered)
assert checks

def state(root):
    p=Path(root).resolve()
    bpy.ops.wm.open_mainfile(filepath=str(p/'filmwork/unit9-final/Picture-09-GEN.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    c=s.camera
    original=json.loads((p/'filmwork/unit9-build/spec/entrance.json').read_text())['shared_scene']
    meaning=Vector(original['english_mean'])+Vector(original['transfer']['idea_offset_world'])
    def mat(ob):
        return [list(row) for row in ob.matrix_world]
    def stamp(o):
        data=o.data
        body=data.body if o.type=='FONT' else None
        keys=getattr(data,'shape_keys',None)
        channel=[key.value for key in keys.key_blocks] if keys else []
        return hashlib.sha256(repr((mat(o),tuple(o.color),body,channel)).encode()).digest()
    obs=[o for o in s.objects if o.type in ('FONT','MESH','CURVE')]
    result={}
    for i in checks:
        s.frame_set(i)
        pxy=list(world_to_camera_view(s,c,meaning))
        camera=(mat(c),pxy,c.data.lens,c.data.sensor_width,c.data.shift_x,c.data.shift_y)
        result[i]=(camera,{o.name:stamp(o) for o in obs if not o.hide_render and o.color[3]>.001})
    return result

def spans(frames):
    out=[]
    for f in sorted(frames):
        if not out or f!=out[-1][-1]+1:
            out.append([f,f])
        else:
            out[-1][-1]=f
    return out

x,y=state(old),state(new)
moved=[i for i in checks if x[i][0]!=y[i][0]]
diff={}
for i in checks:
    pri,now=x[i][1],y[i][1]
    for k in set(pri)|set(now):
        if pri.get(k)!=now.get(k):
            key='old-only' if k not in now else 'new-only' if k not in pri else 'different'
            diff.setdefault(key+' '+k,[]).append(i)
print('COVERAGE',json.dumps(dict(checked=len(checks),camera=spans(moved),channels={k:spans(v) for k,v in sorted(diff.items())})),flush=True)
if moved or diff:raise ValueError('Review all affected frames and update ranges before accepting')
