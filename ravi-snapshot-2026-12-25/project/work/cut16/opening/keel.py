"""Cross-dissolve between two complete Blender views. Each has its own shadows."""
import bpy

FIRST, LAST = 126, 146

def compose(scene, prints, hulls):
    # Keep one editable, fully evaluable viewport for both representations.
    scene.view_layers[0].use = False
    printed = scene.view_layers.new('Paper profile')
    solid = scene.view_layers.new('Solid hull')
    for role, items, excluded in [('paper', prints, solid), ('hull', hulls, printed)]:
        part = bpy.data.collections.new('B021 | '+role)
        scene.collection.children.link(part)
        for root in items:
            for ob in root.children_recursive:
                if ob.type not in {'MESH', 'CURVE', 'FONT'}: continue
                ob['crossfade_view'] = role
                for c in list(ob.users_collection): c.objects.unlink(ob)
                part.objects.link(ob)
        excluded.layer_collection.children[part.name].exclude = True
    scene.use_nodes = True
    scene.render.use_compositing = True
    tree = scene.node_tree
    tree.nodes.clear()
    mix = tree.nodes.new('CompositorNodeMixRGB')
    mix.name = 'Crossfade'
    mix.label = 'B021 | Paper to hull'
    for i, view in enumerate((printed, solid)):
        source = tree.nodes.new('CompositorNodeRLayers')
        source.layer = view.name
        source.location = (-360, 110-354*i)
        tree.links.new(source.outputs['Image'], mix.inputs[i+1])
    out = tree.nodes.new('CompositorNodeComposite')
    out.location = (250,0)
    tree.links.new(mix.outputs[0], out.inputs['Image'])
    # Horizontal Bezier tangents at one third of the interval are smoothstep.
    socket = mix.inputs[0]
    for f, v in [(FIRST,0.), (LAST,1.)]:
        socket.default_value = v
        socket.keyframe_insert('default_value', frame=f)
    fc = next(c for c in tree.animation_data.action.fcurves if 'Crossfade' in c.data_path)
    for pt in fc.keyframe_points:
        pt.handle_left_type = pt.handle_right_type = 'FREE'
        pt.handle_left = (pt.co.x-(LAST-FIRST)/3, pt.co.y)
        pt.handle_right = (pt.co.x+(LAST-FIRST)/3, pt.co.y)
