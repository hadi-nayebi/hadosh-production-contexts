"""Blender, Picture-04.blend. Check all word, axis and number plates before the dolly."""
import bpy, itertools
from mathutils import Vector
s=bpy.context.scene
assert s['unit']==4
selected={'B036 | Speedboat coordinates','B035 | Speedboat coordinates','B036 | Speed heading',
          'Tag | EARLIER','Tag | RECENT','Tag | SIZE','Ink | smaller'}
targets={o.name:[a for a in (o,*o.children_recursive) if a.type in {'MESH','FONT','CURVE'}]
         for o in s.objects if o.name.startswith('Word | ') or o.name in selected}
assert len(targets)==20

def rectangle(objects,view):
    points=[]
    for o in objects:
        if o.type not in {"MESH","FONT","CURVE"}:continue
        if o.get('background') or o.hide_render or o.matrix_world.to_scale().length_squared<1e-6:continue
        matrix=view@o.matrix_world
        for p in o.bound_box:
            q=matrix@Vector((*p,1))
            points.append((640*(1+q.x/q.w),360*(1-q.y/q.w)))
    if points:
        x,y=zip(*points)
        if max(x)-min(x)>=2 and max(y)-min(y)>=2:
            return min(x),max(x),min(y),max(y)

pairs=0
near=(1e6,)
for f in range(1,1789):
    s.frame_set(f)
    view=s.camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720)@s.camera.matrix_world.normalized().inverted()
    boxes={name:r for name,obs in targets.items() if (r:=rectangle(obs,view))}
    names={n[7:] for n in boxes if n.startswith('Word | ')}
    if 20<=f<=564:assert names=={'houseboat','speedboat'},(f,names)
    if 623<=f<=901:assert len(names)==13,(f,names)
    for name,r in boxes.items():
        assert min(r[0],r[2],1280-r[1],720-r[3])>=2,(f,name,r)
    for (first,a),(second,b) in itertools.combinations(boxes.items(),2):
        gap=max(a[0]-b[1],b[0]-a[1],a[2]-b[3],b[2]-a[3])
        near=min(near,(gap,f,first,second))
        assert gap>=3,(f,first,second,gap)
        pairs+=1
print('Pairs checked',pairs,'Closest gap in pixels, frame, names',near)

# During the origin wave and hand-off the word passes the grid and axis.
# Keep the face nearer the camera than the forward end of the grid.
name=bpy.data.objects['Word | houseboat']
for f in range(150,265):
    s.frame_set(f)
    depth=-(s.camera.matrix_world.normalized().inverted()@name.matrix_world.translation).z
    assert depth < 3.92,(f,depth)
    if 218<=f<=256:
        view=s.camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720)@s.camera.matrix_world.normalized().inverted()
        r=rectangle(targets[name.name],view)
        tip=bpy.data.objects['Map pin | houseboat']
        pin=rectangle([tip,*tip.children_recursive],view)
        assert r and pin and r[2]>pin[3]+8,(f,r,pin)
print('Houseboat name clears the moving pin and sits in front of the grid.')
