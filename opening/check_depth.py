"""blender -b Picture-04.blend -t 2 --python-exit-code 1 -P check_depth.py -- [--record] baseline.json

Record the approved picture once. Omit --record to compare the revision with it.
Measures projected silhouette at the shaft midpoint before raster sampling.
"""
import bpy, sys, json
from pathlib import Path
from mathutils import Vector
args = sys.argv[sys.argv.index('--')+1:]
record = '--record' in args
path = Path(args[-1])
if record:
    assert not path.exists(), 'Reference exists'
    ref = {}
else:
    ref = json.loads(path.read_text())
s = bpy.context.scene
assert s['unit'] == 4 and s.render.fps == 30
names = sorted(o.name.split(' | ')[1] for o in s.objects if o.name.startswith('Shaft | '))
assert len(names) == 13 and {'houseboat','cutter'} <= set(names)
O = s.objects
W,H = s.render.resolution_x, s.render.resolution_y
def project(point):
    q = vp @ point.to_4d()
    assert q.w > 0
    return Vector((W*q.x/q.w/2, H*q.y/q.w/2))
def measure(k):
    shaft = O['Shaft | '+k].evaluated_get(graph)
    M = shaft.matrix_world
    mesh = shaft.data
    # Each longitudinal edge of the real cylindrical mesh meets its local midplane.
    ring = []
    for edge in mesh.edges:
        a,b = [mesh.vertices[i].co for i in edge.vertices]
        if a.z*b.z<0:
            ring.append(M @ a.lerp(b, a.z/(a.z-b.z)))
    assert len(ring) >= 8, (k,len(ring))
    base = M @ Vector((0,0,-.5))
    end = M @ Vector((0,0,.5))
    axis = (end-base).normalized()
    tangent = (project(end)-project(base)).normalized()
    normal = Vector((-tangent.y, tangent.x))
    transverse = [normal.dot(project(q)) for q in ring]
    width = max(transverse)-min(transverse)
    radius = sum((p-M.translation).length for p in ring)/len(ring)
    head = O['Head | '+k].children[0].evaluated_get(graph)
    apex = max((head.matrix_world @ p.co for p in head.data.vertices),key=axis.dot)
    tip = O['Map pin | '+k].evaluated_get(graph).matrix_world.translation
    geom = [float(x) for v in (base,end,axis,apex,tip) for x in v]
    return dict(geometry=geom, dot=axis.dot(to_eye), radius=radius, px=width)
hold = {}
drift = 0.
for f in range(655,902):
    s.frame_set(f)
    graph = bpy.context.evaluated_depsgraph_get()
    camera = s.camera.evaluated_get(graph)
    inv = camera.matrix_world.normalized()
    to_eye = inv.to_3x3().col[2].normalized()
    vp = camera.calc_matrix_camera(graph,x=W,y=H) @ inv.inverted()
    for k in names:
        m = measure(k)
        if f==655:
            hold[k] = m
            if record:
                assert abs(m['radius']-.009)<.000001,(k,m)
                ref[k] = m
        b = ref[k]
        drift = max(drift, max(abs(x-y) for x,y in zip(m['geometry'],b['geometry'])))
        assert drift<.00001, (k,f,drift)
        assert abs(m['px']-hold[k]['px'])<.001 and abs(m['dot']-hold[k]['dot'])<1.e-5,(k,f,m)
        if not record:
            assert (m['radius']-.009)*m['dot']>0 and (m['px']-b['px'])*m['dot']>0,(k,f,m,b)
        if f in (724,875):
            print('%d %-11s  dot %+.3f  radius %.5f  %.3f -> %.3f px  %+.1f%%' %
                  (f,k,m['dot'],m['radius'],b['px'],m['px'],100*(m['px']/b['px']-1)))
if record:
    path.write_text(json.dumps(ref,indent=2))
print('Verified 13 shafts x 247 frames. Largest absolute component drift for shaft, axis, head tip or pin',drift)
