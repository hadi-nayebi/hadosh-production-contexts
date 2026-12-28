"""Build the R3 word tree with the existing Direction Blender kit.

Read-only graph test, CPython 3.10+:
    python tree_r3.py --check
Standalone editable collection, Blender 4.3:
    blender -b --factory-startup --python-exit-code 1 -P tree_r3.py -- --save Word-Sphere-R3.blend

Shot integration (no scene reset on import):
    import tree_r3 as tr
    graph = tr.solve(radius=L)
    tree = tr.build(graph, parent=world)
    tree.highlight(['boat','house'])
    # After reopening: tree = tr.Tree.from_root(bpy.data.objects['Word Sphere | Common origin'])

Common-origin coordinates are the R2 survey. The saved native curves and
the reference graph remain appendable together. Local return arcs describe
the drawing only. Word coordinates retain their original radial convention.
"""
from __future__ import annotations
import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / 'kit'
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))
import word_sphere as ws


def solve(radius=ws.RADIUS, path=None):
    data = json.loads(Path(path or HERE / 'tree_data.json').read_text(encoding='utf8'))
    if data['schema'] != 'Hadosh.Atlas.R3' or not math.isfinite(radius) or radius <= 0:
        raise ValueError('Expected the R3 atlas and a positive radius')
    ratio = radius / data['radius']
    scale = lambda p: [x * ratio for x in p]
    graph = ws._base(data, radius)
    nodes = graph['nodes']
    assert nodes.keys() == data['nodes'].keys()
    for k, record in nodes.items():
        row = data['nodes'][k]
        assert row['parent'] == record['parent'] and row['count'] == record['word_count']
        assert row['level'] == record['level'] and row['role'] == record['trunk']
        point = scale(row['xyz'])
        # Exact pole alignment is part of the R2 survey contract.
        if k == 'word:boat':
            point = [float(radius), 0., 0.]
        record.update(xyz=point, featured=bool(row.get('featured')),
                      direction=list(ws.unit(point)) if k != 'origin' else list(ws.ZERO))
        if 'address' in row:
            record['address'] = row['address']
        if 'control' in row:
            record['control'] = [scale(p) for p in row['control']]
        if row.get('axes'):
            record['axes'] = row['axes']
            record['frame'] = row['frame']
            record['projection'] = {key: scale(v) for key, v in row['projection'].items()}
    graph['selected_route'] = ws.route(graph, 'boat')
    graph['boat_landmark'] = nodes[ws.BOAT_LOCAL]['xyz']
    graph['geometry_sha256'] = ws._signature(nodes)
    graph['pruned'] = [dict(s, points=[scale(p) for p in s['points']], radius=s['radius']*ratio)
                       for s in data['spurs']]
    graph['pruned_signature'] = ws._signature(graph['pruned'])
    graph['drawing'] = data['schema']
    return graph


def maps(graph):
    """Local-origin IDs in chart order, with their disjoint axis triples."""
    pairs = ((k, r['axes']) for k, r in graph['nodes'].items() if 'axes' in r)
    return dict(sorted(pairs, key=lambda pair: pair[1][0]))


def _cubic(points, count):
    a, b, c, d = points
    samples = []
    for j in range(count+1):
        t = j / count
        left, middle, right = ws.mix(a,b,t), ws.mix(b,c,t), ws.mix(c,d,t)
        samples.append(ws.mix(ws.mix(left,middle,t), ws.mix(middle,right,t), t))
    return samples


def edge_points(graph, key, *, trim=False, steps=32):
    """Displayed path in original survey units, including any local reversal."""
    row = graph['nodes'][key]
    if 'control' not in row:
        return ws.edge_points(graph, key, steps=steps, trim=trim, physical=True)
    a = graph['nodes'][row['parent']]['xyz']
    b = row['xyz']
    path = _cubic([a, *row['control'], b], steps)
    if trim and row['level'] == 5:
        # Keep the final tangent radial. Only clip the very last section
        # of the curve, even for a branch doubling back near its origin.
        height = ws.head_scale(graph, key)[1]
        cap = ws.sub(b, ws.mul(row['direction'], .84*height))
        while len(path) > 2 and ws.length(ws.sub(b, path[-2])) < .92*height:
            path.pop()
        path[-1] = cap
    return path


def path_points(graph, word):
    path = []
    for k in ws.physical_route(graph, word)[1:]:
        segment = edge_points(graph, k)
        path.extend(segment[1:] if path else segment)
    return path


def _local_fan_volume(rays):
    # Largest signed parallelepiped volume in any three distinct ray choices.
    from itertools import combinations
    return max(abs(
        x[0]*(y[1]*z[2]-y[2]*z[1]) -
        x[1]*(y[0]*z[2]-y[2]*z[0]) +
        x[2]*(y[0]*z[1]-y[1]*z[0])
    ) for x,y,z in combinations(rays,3))


def validate(graph):
    """Check the R2 coordinates first, then the independently editable curves."""
    summary = ws.validate(graph)
    nodes = graph['nodes']
    assert graph['pruned_signature'] == ws._signature(graph['pruned'])
    axes = [n for triple in maps(graph).values() for n in triple]
    assert axes == list(range(1,52))
    assert sum(nodes[k]['featured'] for k in graph['index'].values()) == 313
    assert len(nodes) == 648 and nodes['word:house']['address'] == 14
    assert len(ws.physical_route(graph,'boat')) == 6
    starts = {k: [] for k, r in nodes.items() if 0 < r['level'] < 5}
    reversals = 0
    radius = graph['radius']
    for k, r in nodes.items():
        if k == 'origin':
            continue
        parent = ws.physical_route(graph,k)[-2]
        pts = edge_points(graph,k)
        assert math.dist(pts[0], nodes[parent]['xyz']) < radius*1e-8
        assert math.dist(pts[-1], r['xyz']) < radius*1e-8
        assert max(map(ws.length,pts)) <= radius*1.00000001
        if parent != 'origin':
            starts[parent].append(ws.unit(ws.sub(pts[1],pts[0])))
        reversals += int(any(ws.length(b) < ws.length(a)-radius*3e-7
                             for a,b in zip(pts,pts[1:])))
        if 'axes' in r:
            assert _local_fan_volume([ws.unit(p) for p in r['projection'].values()]) > .04
            for child, coeff in r['projection'].items():
                point = [r['xyz'][j] + sum(x*axis[j] for x,axis in zip(coeff,r['frame']))
                         for j in range(3)]
                assert math.dist(point,nodes[child]['xyz']) < 1e-8*radius
    joints = {}
    for twig in graph['pruned']:
        branch, order, fork = twig['key'], twig['order'], twig['fork']
        pts = _cubic(twig['points'],12)
        if order == 0:
            assert math.dist(pts[0],nodes[branch]['xyz']) < radius*1e-8
            starts[branch].append(ws.unit(ws.sub(pts[1],pts[0])))
        else:
            assert min(math.dist(pts[0],p) for p in joints[(branch,fork,order-1)]) < radius*1e-8
        joints.setdefault((branch,fork,order),[]).append(pts[-1])
        assert max(map(ws.length,pts)) < radius
    for k, rays in starts.items():
        radial = [ws.dot(v,nodes[k]['direction']) for v in rays]
        assert min(radial) < -.05 and max(radial) > .05, k
        assert _local_fan_volume(rays) > .035, k
    assert reversals >= 150
    summary.update(named_origins=len(starts), chart_axes=len(axes), featured=313,
                   pruned_segments=len(graph['pruned']), reversals=reversals)
    return summary


class Tree(ws.WordSphere):
    """Reusable native collection. Auxiliary branches carry no word IDs."""

    def __init__(self, graph, parent=None, profiles=None, name='Word Sphere'):
        super().__init__(graph, parent=parent, profiles=profiles, name=name)
        self.spurs = []
        self.root['drawing'] = graph['drawing']
        self.root['featured_word_count'] = 313
        self.root['axis_count'] = 51
        self.root['pruned_segments'] = len(graph['pruned'])
        for k, curve in self.edges.items():
            r = graph['nodes'][k]
            scale = 1. if r['featured'] else .57
            curve['featured'] = r['featured']
            curve.data.bevel_depth *= scale
            if r['level'] == 5:
                tip = self.heads[r['label'].casefold()]
                tip['featured'] = r['featured']
                tip.scale.x *= scale
                tip.scale.y *= scale
            if 'axes' in r:
                self.joints[k]['chart_axes'] = r['axes']
            if 'control' not in r:
                continue
            # Replace only the centerline of this native spline. The rig,
            # object, taper profile, ink material and pivot all survive.
            points = edge_points(graph, k, trim=True)
            base = self.nodes[r['parent']]
            splines = curve.data.splines
            splines.clear()
            shape = splines.new('POLY')
            shape.points.add(len(points)-1)
            shape.points.foreach_set('co', [x for q in points for x in (*ws.sub(q,base),1.)])
            taper = []
            for j in range(len(points)):
                t = j/(len(points)-1)
                taper.append(1.-(1.-.85/1.14)*t*t*(3.-2.*t))
            shape.points.foreach_set('radius',taper)
        for j, branch in enumerate(graph['pruned']):
            key = branch['key']
            record = graph['nodes'][key]
            group = self.groups[record['trunk']]
            base = self.nodes[key]
            path = [ws.sub(p,base) for p in _cubic(branch['points'],12)]
            radius = branch['radius']
            order = branch['order']
            data = ws._curve('WS trimmed spline %04d' % j, path, radius,
                             radius*(.79 if order==0 else .055), self.material)
            color = ws.rgb(ws._shade(record),.72)
            ob = ws._new('WS trimmed fork %04d' % j, data, self.joints[key],
                         group, ws.ZERO, color)
            ob['pruned'] = True
            ob['twig_order'] = order
            ob['twig_index'] = j
            ob['twig_parent'] = key
            ob['featured'] = False
            self.spurs.append((key, ob))

    @classmethod
    def from_root(cls, root):
        tree = super().from_root(root)
        pairs = [(o['twig_parent'],o) for o in tree.collection.all_objects if o.get('pruned')]
        tree.spurs = sorted(pairs,key=lambda item:item[1]['twig_index'])
        if len(tree.spurs) != len(tree.graph['pruned']):
            raise ValueError('Pruned family attachments changed')
        return tree

    def elements(self):
        yield from super().elements()
        yield from self.spurs

    def path(self, word):
        return path_points(self.graph, word)


def build(graph=None, parent=None, profiles=None, name='Word Sphere'):
    graph = solve() if graph is None else graph
    return Tree(graph,parent=parent,profiles=profiles,name=name)


def verify_native(tree):
    """Check all branch centerlines, tip apexes and reloadable coordinates."""
    result = ws.verify_native(tree)
    assert len(tree.spurs) == len(tree.graph['pruned'])
    worst = 0.
    for k, o in tree.edges.items():
        if 'control' not in tree.graph['nodes'][k]:
            continue
        base = tree.nodes[o.parent['sphere_id']]
        ideal = edge_points(tree.graph,k,trim=True)
        points = o.data.splines[0].points
        assert len(points) == len(ideal)
        for q, target in zip(points,ideal):
            worst = max(worst,math.dist([x+y for x,y in zip(q.co.xyz,base)],target))
    for j, (k,o) in enumerate(tree.spurs):
        assert o.parent == tree.joints[k]
        target = tree.graph['pruned'][j]
        assert o['twig_index'] == j and target['key'] == k
        pts = o.data.splines[0].points
        assert len(pts) == 13
        for p,q in zip(pts,_cubic(target['points'],12)):
            worst = max(worst,math.dist([x+y for x,y in zip(p.co.xyz,tree.nodes[k])],q))
    if worst > 2.e-4:
        raise ValueError('Changed native centerlines: '+str(worst))
    result['spline_error'] = worst
    return result


def standalone(dest, still=None):
    import bpy
    from mathutils import Vector
    for path in (dest,still):
        if path and (path.exists() or not path.parent.is_dir()):
            raise FileExistsError('Choose a new path in an existing directory: '+str(path))
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Start a fresh Blender process with -b --factory-startup')
    if dest.suffix.lower() != '.blend' or (still and still.suffix.lower() != '.png'):
        raise ValueError('Expected a .blend scene and optional .png proof')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    graph = solve()
    print('Atlas coordinates',validate(graph))
    asset = build(graph)
    print('Before save',verify_native(asset))
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new('Atlas | black')
    scene.world.color = (0.,0.,0.)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 12
    scene.cycles.max_bounces = 1
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 1440
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.film_transparent = False
    scene.view_settings.view_transform = 'Standard'
    data = bpy.data.cameras.new('Outside | survey')
    data.type = 'ORTHO'
    data.ortho_scale = 2.17*graph['radius']
    data.clip_end = 250.
    cam = bpy.data.objects.new('Outside | survey',data)
    scene.collection.objects.link(cam)
    cam.location = Vector((.04,0.,1.)).normalized()*95.
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = (-cam.location).to_track_quat('-Z','Y')
    scene.camera = cam
    root_name = asset.root.name
    # All reference coordinates are already an embedded Text datablock.
    # The camera lives outside the appendable collection.
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True)
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False)
    saved = Tree.from_root(bpy.data.objects[root_name])
    assert not bpy.data.libraries
    assert validate(saved.graph) == validate(graph)
    print('After reopening',verify_native(saved))
    if still:
        # The white selection is made after reopening, leaving a clean,
        # neutral, reusable base tree in the saved scene.
        saved.highlight(['boat'],name='Boat | proof',color=(2.,2.,2.,1.),thickness=1.14)
        scene = bpy.context.scene
        scene.render.filepath = str(still)
        bpy.ops.render.render(write_still=True)
        if not still.is_file() or still.stat().st_size < 1000:
            raise RuntimeError('Missing standalone tree proof')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--save',type=Path)
    parser.add_argument('--still',type=Path)
    argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    args = parser.parse_args(argv)
    if args.save:
        standalone(args.save.resolve(),args.still.resolve() if args.still else None)
    elif args.still:
        parser.error('--still requires --save')
    else:
        print(json.dumps(validate(solve()),indent=2))
