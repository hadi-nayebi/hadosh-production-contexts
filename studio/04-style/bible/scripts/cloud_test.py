"""cloud TD pass: build test. One cell (or the seed) under the bible's dusk light, rendered from the views the film needs.
usage: python3.13 cloud_test.py OUT --layout bank --view face|below|under|top|seed [--res 960 540] [--gens 3] [--fillet 1]
"""
import sys, os, math, time, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import blib
import cloud2

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--layout', default='bank')
ap.add_argument('--view', default='face')
ap.add_argument('--res', type=int, nargs=2, default=(960, 540))
ap.add_argument('--gens', type=int, default=3)
ap.add_argument('--fillet', type=int, default=1)
ap.add_argument('--voxel', type=float, default=0.0)
ap.add_argument('--spp', type=int, default=16)
ap.add_argument('--volume', action='store_true')
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])

sc = blib.new_scene('cloudtest', 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, 'paint', spp=a.spp)
blib.sky_world(blib.SKY_DUSK_W, blib.SKY_DUSK_E, light_k=0.0, west=(-0.86, -0.38))
look = blib.LOOK_DUSK
W = 800.0
base = 600.0
t0 = time.time()
gens = cloud2.GENS[:a.gens]
masses = cloud2.cell_masses(0.0, 0.0, base, W, a.layout if a.view != 'seed' else 'seed')
heads = cloud2.grow(masses, base, gens=gens)
pools = [(-150.0, 20.0, 120.0), (160.0, -30.0, 100.0)] if a.view in ('under', 'below') else []
ob = cloud2.cloud_mesh('cloud', heads, base, voxel=a.voxel or None, fillet=a.fillet, pools=pools)
t_build = time.time()-t0
if a.volume:
    # volume test: the same heads as a density grid rendered by Principled Volume
    ob.hide_render = True
    me = bpy.data.meshes.new('vpts'); hd = np.array([h[:4] for h in heads])
    me.from_pydata([tuple(p) for p in hd[:, :3]], [], [])
    at = me.attributes.new('r', 'FLOAT', 'POINT'); at.data.foreach_set('value', hd[:, 3].astype(np.float32))
    vo = bpy.data.objects.new('vol', me); sc.collection.objects.link(vo)
    ng = bpy.data.node_groups.new('vol', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi = ng.nodes.new('NodeGroupInput'); go = ng.nodes.new('NodeGroupOutput')
    mp = ng.nodes.new('GeometryNodeMeshToPoints'); na = ng.nodes.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'r'
    pv = ng.nodes.new('GeometryNodePointsToVolume')
    ng.links.new(gi.outputs[0], mp.inputs['Mesh']); ng.links.new(na.outputs[0], mp.inputs['Radius'])
    ng.links.new(mp.outputs[0], pv.inputs['Points'])
    na2 = ng.nodes.new('GeometryNodeInputNamedAttribute'); na2.data_type = 'FLOAT'; na2.inputs['Name'].default_value = 'r'
    ng.links.new(na2.outputs[0], pv.inputs['Radius'])
    try:
        pv.inputs['Voxel Size'].default_value = ob['voxel']*1.5
    except Exception:
        pass
    sv = ng.nodes.new('GeometryNodeSetMaterial')
    ng.links.new(pv.outputs[0], sv.inputs['Geometry']); ng.links.new(sv.outputs[0], go.inputs[0])
    mv = bpy.data.materials.new('vol'); mv.use_nodes = True
    nt = mv.node_tree; nt.nodes.clear()
    pvn = nt.nodes.new('ShaderNodeVolumePrincipled'); pvn.inputs['Density'].default_value = 0.08
    pvn.inputs['Color'].default_value = (0.95, 0.88, 0.86, 1)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(pvn.outputs[0], o.inputs['Volume'])
    sv.inputs['Material'].default_value = mv
    mod = vo.modifiers.new('v', 'NODES'); mod.node_group = ng
    blib.key_lamp(look, strength=4.0, angle_deg=10.0)
    sc.cycles.volume_bounces = 1
    sc.cycles.max_bounces = 4
else:
    ob.data.materials.append(cloud2.mat_cloud2('cloud', look, glow=(0.35 if a.view == 'seed' else 0.0)))
zc = base + 0.5*(ob.bound_box[1][2] if False else 300.0)
if a.view == 'face':      # side-on, from the street-level far bank: 3 km away, looking up 6 deg
    blib.camera((-250.0, -2800.0, 60.0), (0.0, 0.0, 720.0), focal=35.0)
elif a.view == 'contre':  # contre-jour: the camera faces the afterglow (west-south-west)
    blib.camera((2500.0, 1300.0, 80.0), (0.0, 0.0, 720.0), focal=35.0)
elif a.view == 'below':   # three-quarter from below
    blib.camera((700.0, -1300.0, 20.0), (0.0, 0.0, 640.0), focal=28.0)
elif a.view == 'under':   # the underside from the street, straight up-ish
    blib.camera((80.0, -420.0, 2.0), (0.0, 40.0, 600.0), focal=20.0)
elif a.view == 'top':     # from above the deck
    blib.camera((500.0, -1500.0, 1700.0), (0.0, 0.0, 700.0), focal=35.0)
elif a.view == 'seed':
    blib.camera((900.0, -2400.0, 520.0), (0.0, 0.0, 700.0), focal=35.0)
cold, warm = blib.render(a.out, 'cloud_'+a.view, twice=False)
st = dict(view=a.view, layout=a.layout, heads=len(heads), levels=[sum(1 for h in heads if h[4] == k) for k in range(4)],
          verts=len(ob.data.vertices), voxel=round(ob['voxel'], 2), build_s=round(t_build, 2), render_s=round(cold, 2),
          cpu_quiet_s=round(blib.LAST_CPU[0], 2), volume=a.volume, res=a.res)
print('STATS', json.dumps(st), flush=True)
json.dump(st, open(a.out.replace('.png', '.json'), 'w'))
