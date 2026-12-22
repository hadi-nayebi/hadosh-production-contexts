"""A planar dissolve blends the group and its own shadows in one exposure."""
import bpy
def assemble(scene):
    # Both views share all meshes and materials. The second excludes only
    # the items dissolving now. Holds stay identical in both views.
    actors=[o for o in scene.objects if o.get('dissolves')]
    if not actors:return
    spans={}
    for obj in actors:
        events=list(obj['dissolves'])
        for a,b,on in zip(*[iter(events)]*3):
            for f in range(a+1,b):
                v=(a,b,on)
                if f in spans and spans[f]!=v:
                    raise ValueError(('Overlapping fades',obj.name,f,spans[f],v))
                spans[f]=v
    layers=scene.view_layers
    live=layers[0]
    behind=layers.new('Under the prints')
    members=bpy.data.collections.new('Printed surfaces')
    under=bpy.data.collections.new('Dissolve | linked surfaces')
    for folder in [members,under]:scene.collection.children.link(folder)
    live.layer_collection.children[under.name].exclude=True
    behind.layer_collection.children[members.name].exclude=True
    for obj in actors:
        for c in list(obj.users_collection):c.objects.unlink(obj)
        members.objects.link(obj)
        linked=obj.copy()
        linked.name='Clear plate | '+obj.name
        linked['background']=True
        under.objects.link(linked)
        if obj.animation_data and obj.animation_data.action:
            linked.animation_data.action=obj.animation_data.action.copy()
            for fc in list(linked.animation_data.action.fcurves):
                if fc.data_path in ('hide_render','hide_viewport'):
                    linked.animation_data.action.fcurves.remove(fc)
        # Hide the copy during each fade and while the original is absent.
        vis=[]
        events=list(obj['dissolves'])
        for a,b,on in zip(*[iter(events)]*3):
            vis.extend([(b-1,True),(b,False)] if on else [(a,False),(a+1,True)])
        for f,v in sorted(vis):
            for k in ('hide_render','hide_viewport'):
                setattr(linked,k,v)
                linked.keyframe_insert(k,frame=f)
    scene.use_nodes=True
    scene.render.use_compositing=True
    tree=scene.node_tree
    tree.nodes.clear()
    plate=tree.nodes.new('CompositorNodeRLayers')
    plate.location=(-400,60);plate.layer=live.name
    clean=tree.nodes.new('CompositorNodeRLayers')
    clean.location=(-400,-290);clean.layer=behind.name
    mix=tree.nodes.new('CompositorNodeMixRGB');mix.label='The prints leave the scale'
    out=tree.nodes.new('CompositorNodeComposite');out.location=(230,0)
    tree.links.new(plate.outputs['Image'],mix.inputs[1])
    tree.links.new(clean.outputs['Image'],mix.inputs[2])
    tree.links.new(mix.outputs[0],out.inputs['Image'])
    socket=mix.inputs[0]
    for f in sorted({t for i in spans for t in (i-1,i,i+1)}):
        v=0.
        if f in spans:
            a,b,on=spans[f]
            t=(f-a)/(b-a)
            v=t*t*(3.-2.*t)
            if on:v=1.-v
        socket.default_value=v
        socket.keyframe_insert('default_value',frame=f)
    print('Dissolving',len(actors),'meshes at',len(spans),'local frames')
