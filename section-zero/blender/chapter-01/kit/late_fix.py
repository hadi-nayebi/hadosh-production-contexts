"""B035 speedboat head tracking on the GEN shot."""

def constrain_head(scene):
    # Same Vector parent. The local X scale on Length is the physical end
    # of the unit shaft. Reading the sibling transform avoids a small
    # separation from interpolating two sets of Bezier handles in parallel.
    shaft = scene.objects['Length | speedboat']
    head = scene.objects['Head | speedboat']
    assert shaft.parent == head.parent == scene.objects['Vector | speedboat']
    name = 'B035 | Follow shaft during travel'
    c = head.constraints.get(name)
    if c is not None:
        assert c.type == 'TRANSFORM' and c.target == shaft
        return c
    c = head.constraints.new('TRANSFORM')
    c.name = name
    c.target = shaft
    c.target_space = c.owner_space = 'LOCAL'
    c.map_from = 'SCALE'
    c.map_to = 'LOCATION'
    c.map_to_x_from = 'X'
    c.from_min_x_scale = 0
    c.from_max_x_scale = 1
    c.to_min_x = 0
    c.to_max_x = 1
    c.to_min_y = c.to_max_y = c.to_min_z = c.to_max_z = 0
    c.mix_mode = 'REPLACE'
    c.use_motion_extrapolate = True
    for f, w in ((3703, 0), (3704, 1), (3849, 1), (3850, 0)):
        c.influence = w
        c.keyframe_insert('influence', frame=f)
    fc = head.animation_data.action.fcurves.find(c.path_from_id('influence'))
    for k in fc.keyframe_points:
        k.interpolation = 'CONSTANT'
    return c
