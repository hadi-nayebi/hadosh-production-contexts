"""U2-VERIFY-COMP-LINKS: close check_dump.py's 10 UNPROVEN items by reading FIX1 in Blender.

Run (admitted session only, reference opened read-only, never saved):
  blender -b unit2-ravi-v1/work/project/opening/Picture-02-FIX1.blend -t 1 \
      --python-exit-code 1 -P unit2-build/verify_comp_links.py -- \
      unit2-build/dump/fix1-acceptance.json \
      unit2-build/dump/fix1-comp-verify.json unit2-build/proof/u2-verify-comp-links.json

Pass (job U2-VERIFY-COMP-LINKS): exactly 1 Composite, 1 Mix, 2 Render Layers; link set
exactly 3 (ViewLayer RLayers -> Mix Image 1, Under the prints RLayers -> Mix Image 2,
Mix -> Composite Image); Mix Fac socket unlinked; no node muted; each Render Layers
.scene is this scene; Fac == 0 on every frame outside the acceptance intervals;
ViewLayer excludes 'Dissolve | linked surfaces', Under the prints excludes
'Printed surfaces'; both view layers' .use and scene.use_nodes True, render.
use_compositing True and render.use_single_layer False on every frame 1-2748, each
read AFTER scene.frame_set(f) so drivers/handlers/Python from any owner are included.
Proof JSON is written before the assert, so a FAIL still leaves its evidence.
"""
import bpy, json, math, os, sys

argv = sys.argv[sys.argv.index('--') + 1:]
accept_path, out_paths = argv[0], argv[1:]
accept = json.load(open(accept_path))
intervals = [tuple(iv) for iv in accept['out_of_dump_fac_change_intervals']]
inside = set()
for a, b in intervals:
    inside.update(range(a, b + 1))

scene = bpy.context.scene
fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg)
    return cond

tree = scene.node_tree
nodes = list(tree.nodes) if tree else []
by_type = {}
for n in nodes:
    by_type.setdefault(n.bl_idname, []).append(n)
counts = {t: len(v) for t, v in sorted(by_type.items())}
check(counts == {'CompositorNodeComposite': 1, 'CompositorNodeMixRGB': 1,
                 'CompositorNodeRLayers': 2}, 'node counts %r' % counts)
mix = by_type.get('CompositorNodeMixRGB', [None])[0]
comp = by_type.get('CompositorNodeComposite', [None])[0]
rlayers = by_type.get('CompositorNodeRLayers', [])
rl_by_layer = {n.layer: n for n in rlayers}
check(sorted(rl_by_layer) == ['Under the prints', 'ViewLayer'],
      'RLayers layers %r' % sorted(rl_by_layer))

links = [{'from_node': l.from_node.name, 'from_socket': l.from_socket.name,
          'to_node': l.to_node.name, 'to_socket': l.to_socket.name,
          'to_socket_index': list(l.to_node.inputs).index(l.to_socket)}
         for l in (tree.links if tree else [])]
def link_ok(from_node, to_node, to_idx):
    return any(l['from_node'] == from_node.name and l['to_node'] == to_node.name
               and l['to_socket_index'] == to_idx for l in links)
if mix and comp and len(rl_by_layer) == 2:
    check(len(links) == 3, 'link count %d != 3: %r' % (len(links), links))
    check(link_ok(rl_by_layer['ViewLayer'], mix, 1), 'ViewLayer RLayers -> Mix inputs[1] missing')
    check(link_ok(rl_by_layer['Under the prints'], mix, 2),
          'Under the prints RLayers -> Mix inputs[2] missing')
    check(link_ok(mix, comp, 0), 'Mix -> Composite inputs[0] missing')
    check(not mix.inputs[0].is_linked, 'Mix Fac socket is linked')
for n in nodes:
    check(not n.mute, 'node %r muted' % n.name)
for n in rlayers:
    check(n.scene == scene, 'RLayers %r scene %r != %r' % (n.name, n.scene, scene))

def excludes(layer):
    out = {}
    def walk(lc, path):
        out[path] = {'exclude': bool(lc.exclude), 'hide_viewport': bool(lc.hide_viewport)}
        for c in lc.children:
            walk(c, path + '/' + c.name)
    for c in layer.layer_collection.children:
        walk(c, c.name)
    return out

layer_info = {}
for vl in scene.view_layers:
    ex = excludes(vl)
    layer_info[vl.name] = {'use': bool(vl.use), 'collections': ex,
                           'excluded': sorted(k for k, v in ex.items() if v['exclude'])}
check(layer_info.get('ViewLayer', {}).get('collections', {})
      .get('Dissolve | linked surfaces', {}).get('exclude') is True,
      'ViewLayer does not exclude Dissolve | linked surfaces')
check(layer_info.get('Under the prints', {}).get('collections', {})
      .get('Printed surfaces', {}).get('exclude') is True,
      'Under the prints does not exclude Printed surfaces')
check(layer_info.get('ViewLayer', {}).get('collections', {})
      .get('Printed surfaces', {}).get('exclude') is False,
      'ViewLayer excludes Printed surfaces')
check(layer_info.get('Under the prints', {}).get('collections', {})
      .get('Dissolve | linked surfaces', {}).get('exclude') is False,
      'Under the prints excludes Dissolve | linked surfaces')

fac = []
bad = {'fac_nonzero_outside': [], 'fac_nonfinite': [], 'layer_use': [],
       'use_nodes': [], 'use_compositing': [], 'use_single_layer': [],
       'muted': [], 'fac_linked': [], 'link_count': []}
for f in range(1, 2749):
    scene.frame_set(f)
    v = float(mix.inputs[0].default_value) if mix else float('nan')
    fac.append(v)
    if not math.isfinite(v):
        bad['fac_nonfinite'].append(f)
    elif f not in inside and v != 0.0:
        bad['fac_nonzero_outside'].append([f, v])
    if not all(vl.use for vl in scene.view_layers):
        bad['layer_use'].append(f)
    if not scene.use_nodes:
        bad['use_nodes'].append(f)
    if not scene.render.use_compositing:
        bad['use_compositing'].append(f)
    if scene.render.use_single_layer:
        bad['use_single_layer'].append(f)
    if any(n.mute for n in tree.nodes):
        bad['muted'].append(f)
    if mix and mix.inputs[0].is_linked:
        bad['fac_linked'].append(f)
    if len(tree.links) != 3:
        bad['link_count'].append(f)
for k, v in bad.items():
    check(not v, '%s on %d frames, first %r' % (k, len(v), v[:5]))

proof = {
    'job': 'U2-VERIFY-COMP-LINKS',
    'file': bpy.data.filepath,
    'scene': scene.name,
    'scenes': [s.name for s in bpy.data.scenes],
    'frame_range': [scene.frame_start, scene.frame_end],
    'nodes': [{'name': n.name, 'bl_idname': n.bl_idname, 'mute': bool(n.mute)} for n in nodes],
    'node_counts': counts,
    'links': links,
    'mix': {'name': mix.name if mix else None,
            'blend_type': getattr(mix, 'blend_type', None),
            'use_alpha': getattr(mix, 'use_alpha', None),
            'fac_linked': bool(mix.inputs[0].is_linked) if mix else None},
    'rlayers': [{'name': n.name, 'layer': n.layer,
                 'scene': n.scene.name if n.scene else None,
                 'scene_is_this_scene': n.scene == scene} for n in rlayers],
    'view_layers': layer_info,
    'acceptance_intervals': intervals,
    'fac_per_frame': fac,
    'fac_max': max(fac), 'fac_nonzero_frames': sum(1 for v in fac if v != 0.0),
    'bad': {k: v[:20] for k, v in bad.items()},
    'bad_counts': {k: len(v) for k, v in bad.items()},
    'fails': fails,
    'verdict': 'PASS' if not fails else 'FAIL',
}
for p in out_paths:
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with open(p, 'w') as fh:
        json.dump(proof, fh, indent=1)
    print('VERIFY-COMP-LINKS wrote', p, flush=True)
print('VERIFY-COMP-LINKS %s nodes=%r links=%d fac_max=%r fac_nonzero=%d fails=%r'
      % (proof['verdict'], counts, len(links), proof['fac_max'],
         proof['fac_nonzero_frames'], fails), flush=True)
assert not fails, fails
