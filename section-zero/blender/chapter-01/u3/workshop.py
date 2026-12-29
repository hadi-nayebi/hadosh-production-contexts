"""Unit 3 trim, map rise, lettering, pin clearance and brass photograph stand."""
import bpy, math
import grid_asset as G
from mathutils import Vector, Euler
import late_fix, shutter
def _optics(scene, layout):
    """The linked props cannot contain the generated camera.
    Restore ONLY the viewfinder and shutter using editable child constraints.
    The print itself stays on the set and is never a child of the camera.
    """
    from mathutils import Matrix
    for name in ('B033', 'Flash'):
        root = scene.objects[name]
        if root.parent == scene.camera:
            continue
        if root.parent is not None:
            root.parent = None
        root.location = layout[name]['loc']
        root.rotation_mode = 'XYZ'
        root.rotation_euler = layout[name]['rot_euler']
        c = root.constraints.get('Optics | Camera')
        if c is None:
            c = root.constraints.new('CHILD_OF')
            c.name = 'Optics | Camera'
        c.target = scene.camera
        c.inverse_matrix = Matrix.Identity(4)
        # An identity inverse places the optical geometry in camera space,
        # preserving the authored distances and keyed viewfinder/flash scale.
        if hasattr(c, 'set_inverse_pending'):
            c.set_inverse_pending = False


def _flight_ink(scene, cue):
    """Reproduce the short ink change retained in the approved SIZE flight."""
    slot = scene.objects[cue['object']].material_slots[0]
    # Many inlays share this library material. Localize only this label's slot.
    material = slot.material.copy()
    material.name = 'B021 | SIZE flight ink'
    slot.link = 'OBJECT'
    slot.material = material
    first, last = cue['first'], cue['last']
    for name in ('Body', 'Bounce'):
        color = material.node_tree.nodes[name].inputs[0]
        original = tuple(color.default_value)
        assert not color.is_linked and len(original) == 4
        ink = (*cue['rgb'], original[3])
        for frame, value in ((first-1, original), (first, ink), (last+1, original)):
            color.default_value = value
            for index in range(3):
                color.keyframe_insert('default_value', frame=frame, index=index)
    for curve in material.node_tree.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = 'CONSTANT'


def install(sc,adjust,layout):
    s=sc
    O=s.objects
    _optics(s,layout["objects"])
    late_fix.constrain_head(s)
    shutter.seat(s)
    s.frame_set(1)
    # Match the three exact letter sizes in the last picture of Unit 2.
    for name,size in adjust['ordinal_ink'].items():
        ob=sc.objects['Ink | '+name]
        if ob.data.library or ob.data.users>1: ob.data=ob.data.copy()
        ob.data.size *= size / 0.22452829778194427
    _flight_ink(sc, adjust['flight_ink'])
    # Preserve the grid's linked geometry. Use the workshop ink on the light tray.
    grid=sc.objects['Origin grid | Grid • size and history']
    md=grid.modifiers[G.MOD_WIDTH]
    mk=G._ident(md.node_group, 'Material')
    mat=md[mk].copy();mat.name='Workshop | teal grid ink'
    nt=mat.node_tree
    em=next(x for x in nt.nodes if x.type=='EMISSION')
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
    mix.inputs[2].default_value=adjust['grid_ink']
    nt.links.new(em.inputs[0].links[0].from_socket,mix.inputs[1]); nt.links.new(mix.outputs[0],em.inputs[0])
    md[mk]=mat
    md[G._ident(md.node_group,'Floor px')]=adjust['grid_floor']
    # Keep the axis name clear of the brass spindle during the low angle shot.
    tag=sc.objects['Tag | EARLIER']
    for frame,x in adjust['earlier']:
        tag.location.x=x
        tag.keyframe_insert('location',index=0,frame=frame)
    spindle=O['Origin grid | Grid • size and history | z spindle']
    # The approved cut retains GEN's opening pose, then switches to the
    # horizontal plane. The unrevealed spindle has zero alpha at frame 1,
    # but excluding its collection still changes Cycles light sampling.
    for path in ('hide_render', 'hide_viewport'):
        for frame, hidden in ((1, False), (2, True)):
            setattr(spindle, path, hidden)
            spindle.keyframe_insert(path, frame=frame)
        for key in spindle.animation_data.action.fcurves.find(path).keyframe_points:
            key.interpolation = 'CONSTANT'
    # Delay the plane's drawing until we reach the workshop viewing angle.
    grid=O['Origin grid | Grid • size and history']
    for fc in grid.animation_data.action.fcurves:
        if fc.data_path in ['["grid_alpha"]','["grid_reveal"]']:
            for k in fc.keyframe_points:
                if k.co.x < 200:
                    k.co.x+=adjust['grid_delay'];k.handle_left.x+=adjust['grid_delay'];k.handle_right.x+=adjust['grid_delay']
            fc.update()
    # Retain the rail timing but shorten its last arc from 33.2 degrees to 4.2.
    controller=O['Camera rig | controller']
    dolly=controller.animation_data.action.fcurves.find('["dolly"]')
    start=dolly.evaluate(1304)
    for k in dolly.keyframe_points:
        if k.co.x<=1304:continue
        for h in [k.co,k.handle_left,k.handle_right]:h.y=start+(h.y-start)*(adjust['last_dolly_percent']-start)/(100.-start)
    dolly.update()
    def offset(name,delta=(0,0,0),tilt=0,scale=1,begin=None,end=None):
        o=O[name]
        assert o.rotation_mode=='XYZ', (name,o.rotation_mode)
        if begin:
            for channel in ('delta_location','delta_rotation_euler','delta_scale'):
                o.keyframe_insert(channel,frame=begin)
        o.delta_location+=Vector(delta)
        o.delta_rotation_euler.x+=math.radians(tilt)
        o.delta_scale=tuple(v*scale for v in o.delta_scale)
        if begin:
            for channel in ('delta_location','delta_rotation_euler','delta_scale'):
                o.keyframe_insert(channel,frame=end)
    for name,dy in [('Tag | EARLIER',.20),('Tag | RECENT',-.22),('Tag | SIZE',.065),('Ink | smaller',-.135)]:
        offset(name,((-.245 if name=='Ink | smaller' else .161 if name=='Tag | SIZE' else 0),dy+(.01 if name=='Tag | RECENT' else 0),.073 if name!='Tag | RECENT' else .117),37,1,1304,1375)
    # Keep both model silhouettes clear of the heads as they appear.
    for name in ['Model | runabout','Model | yacht.002']:
        offset(name,(0,0,.081),0,.92,1304,1375)
    for name in ['B022 | Stud.007','B022 | Stud.008']:
        o=O[name]
        for channel in ('delta_scale','delta_location'):o.keyframe_insert(channel,frame=1304)
        o.delta_scale.z=1.56
        o.delta_location.z=.04
        for channel in ('delta_scale','delta_location'):o.keyframe_insert(channel,frame=1375)
    for boat in ['canoe','kayak']:
        offset('Caption | '+boat,(0,.041,.143),28,.95)

    # Raise the name plaques and stagger their rows on the shallower plane.
    row=adjust['plaques']
    for name,delta in row.items():offset('Word | '+name,delta,29.5,.94)
    # Keep the two close points visually distinct from the hovercraft.
    offset('B034 | houseboat',(.092,-.018,.0))
    offset('B034 | speedboat',(-.049,0,.0))
    offset('B035 | Speedboat coordinates',(.004,-.142,.058),29.5,.86)
    # Stand the actual shutter print on a brass holder alongside the book.
    photo=O['B033 | Photograph']
    photo.rotation_mode='QUATERNION'
    photo.rotation_quaternion=Euler(tuple(math.radians(v)for v in (51,0,18)),'XYZ').to_quaternion()
    photo.location=(-1.940,.094,.947)
    photo.delta_scale=(.91,)*3
    s.frame_set(3011)
    brass=bpy.data.materials.new('B033 | Antique brass')
    brass.diffuse_color=(.54,.268,.068,1)
    brass.use_nodes=True
    bs=brass.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=brass.diffuse_color
    bs.inputs['Metallic'].default_value=.72
    bs.inputs['Roughness'].default_value=.32
    x,y=-1.867,-.117
    for title,r,z0,z1 in [('Foot',.12,.09,.123),('Upright',.015,.12,.702),('Clip',.032,.654,.715)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=z1-z0,location=(x,y,.5*(z0+z1)))
        stand=bpy.context.object
        stand.name='B033 | Print '+title
        stand.data.materials.append(brass)
        be=stand.modifiers.new('Rounded edge','BEVEL')
        be.width=.005;be.segments=2
        # Keep the base on the tray throughout the quick appearance.
        for f,fac in [(2976,.0001),(2988,1.),(3035,1.),(3047,.0001)]:
            stand.scale=(fac,)*3; stand.keyframe_insert('scale',frame=f)
            stand.location.z=.09+(.5*(z0+z1)-.09)*fac
            stand.keyframe_insert('location',index=2,frame=f)
        for f,v in [(1,True),(2977,False),(3047,True)]:
            stand.hide_render=v;stand.keyframe_insert('hide_render',frame=f)

    s.frame_set(1)
