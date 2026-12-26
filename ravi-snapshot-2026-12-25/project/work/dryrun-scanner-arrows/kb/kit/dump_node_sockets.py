#!/usr/bin/env python3
"""Dump real Blender node socket tables to kit/node_sockets.json.

SYS-FAKE-BPY-FIDELITY: the table kit/check_fake_bpy.py compares fake-bpy
socket models against. Generated from real Blender, never hand-typed.

Run ONLY in a Ravi-admitted Blender session (slot order; after RENDER-U2
preview admission), e.g.:
  SZ_ADMITTED=SYS-FAKE-BPY-FIDELITY flock -w 60 render-slot/blender.lock \
    ~/workspace/tools/blender-4.3.2/blender -b --factory-startup -t 1 \
    --python-exit-code 1 -P kit/dump_node_sockets.py
Refuses without SZ_ADMITTED. Creates each enumerated node type once, in its
primary tree (Shader* in a material, Geometry*/Function* in a geometry node
group, Compositor* in the scene compositor), at DEFAULT property state, and
records inputs/outputs (name, identifier, type) in order. Node types whose
sockets depend on a property (Mix data_type, Math/VectorMath operation,
StoreNamedAttribute data_type/domain, TrimCurve mode, group interface) are
recorded at default; check_fake_bpy.py states that boundary.

Also probes compositor type 'MIX' candidates (kit/fades.py reads it, no kit
code creates it): whichever candidate Blender accepts is recorded under
'probed' so COMPOSITOR_TYPE_MAP can be completed from evidence.
"""
import json
import os
import sys

if not os.environ.get('SZ_ADMITTED'):
    raise SystemExit('REFUSED: dump_node_sockets runs only in a Ravi-admitted '
                     'Blender session (set SZ_ADMITTED=<job id>)')

import bpy  # noqa: E402

KIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KIT)
import check_fake_bpy as C  # noqa: E402


def sockets(node, direction):
    return [dict(name=s.name, identifier=s.identifier, type=s.type)
            for s in getattr(node, direction)]


def main():
    created, problems = C.created_node_types()
    models, _ = C.fake_models()
    want = sorted(created | {m['node_type'] for m in models})
    assert not problems, problems

    mat = bpy.data.materials.new('sz_socket_dump')
    mat.use_nodes = True
    shader_tree = mat.node_tree
    geo_tree = bpy.data.node_groups.new('sz_socket_dump_geo', 'GeometryNodeTree')
    scene = bpy.context.scene
    scene.use_nodes = True
    comp_tree = scene.node_tree

    def tree_for(ntype):
        if ntype.startswith('Compositor'):
            return comp_tree
        if ntype.startswith(('Geometry', 'Function', 'NodeGroup')):
            return geo_tree
        return shader_tree

    nodes = {}
    for ntype in want:
        node = tree_for(ntype).nodes.new(ntype)
        nodes[ntype] = dict(inputs=sockets(node, 'inputs'),
                            outputs=sockets(node, 'outputs'))

    probed = {}
    for cand in ('CompositorNodeMix', 'CompositorNodeMixRGB'):
        try:
            node = comp_tree.nodes.new(cand)
            probed[cand] = dict(type=node.type,
                                inputs=sockets(node, 'inputs'),
                                outputs=sockets(node, 'outputs'))
        except Exception as e:  # candidate does not exist in this Blender
            probed[cand] = dict(error=str(e))

    table = dict(blender_version=bpy.app.version_string,
                  generated_by='kit/dump_node_sockets.py',
                  admitted_as=os.environ['SZ_ADMITTED'],
                  nodes=nodes, probed=probed)
    out = os.path.join(KIT, 'node_sockets.json')
    tmp = out + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(table, f, indent=1, sort_keys=True)
    os.replace(tmp, out)
    print('NODE SOCKETS DUMPED %d types, Blender %s -> %s'
          % (len(nodes), bpy.app.version_string, out))
    for cand, rec in probed.items():
        print('  probed %s: %s' % (cand, rec.get('type', rec.get('error'))))


main()
