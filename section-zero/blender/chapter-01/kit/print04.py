"""Unit 4 B040. The viewfinder, the shutter and the photograph are separate rigs."""
from pathlib import Path
import hashlib

FRAME = 697
PHOTO = 'B040 | Photograph'
PAPER = ('Photo | Full frame', 'Photo | paper', 'Photo | rim')
BLADES = ('Shutter blade', 'Shutter blade.001')
FINDER = ('Viewfinder corner', 'Viewfinder corner.001', 'Viewfinder corner.002',
          'Viewfinder corner.003', '02 | enamel', 'Ink | 02')
# Flat free handles from v5-final, before the viewfinder's 25-frame bake.
FINDER_KEYS = ((681, .00001, 676, 686), (696, 1., 691, 697.6666870117188),
               (701, 1., 699.3333129882812, 701.3333129882812),
               (702, .00001, 701.6666870117188, 702.3333129882812))


def _visibility(ob, first, last):
    """Exclude collapsed geometry from Cycles outside its entrance and exit."""
    for f, hidden in ((1, True), (first, False), (last + 1, True)):
        ob.hide_render = hidden
        ob.keyframe_insert('hide_render', frame=f)
    fc = ob.animation_data.action.fcurves.find('hide_render')
    for k in fc.keyframe_points:
        k.interpolation = 'CONSTANT'


def _sparse_finder(scene):
    finder = scene.objects['B040']
    scene.frame_set(FRAME)
    held = finder.matrix_world.copy()
    assert finder.parent is None and not finder.constraints
    action = finder.animation_data.action
    assert action.users == 1
    for c in list(action.fcurves):
        if c.data_path in ('location','rotation_euler','rotation_quaternion','scale'):
            action.fcurves.remove(c)
    finder.location, rotation, _ = held.decompose()
    finder.rotation_mode = 'XYZ'
    finder.rotation_euler = rotation.to_euler('XYZ')
    for i in range(3):
        fc = action.fcurves.new('scale', index=i)
        fc.keyframe_points.add(len(FINDER_KEYS))
        for k,(f,value,l,r) in zip(fc.keyframe_points,FINDER_KEYS):
            k.co = f,value
            k.interpolation = 'BEZIER'
            k.handle_left_type = k.handle_right_type = 'FREE'
            k.handle_left, k.handle_right = (l,value),(r,value)
        fc.update()


def apply(scene, exposure=None):
    """Run after the v7 camera and map changes. Supply a checked PNG for a rebuild."""
    before = scene.frame_current
    o = scene.objects
    # In both v5-final and v7 the paper is already world-held, with its
    # authored scale keys. The baked group 'B040' comprises optics only.
    paper = o[PHOTO]
    assert paper.parent is None and not paper.constraints
    assert set(PAPER) == {v.name for v in paper.children_recursive}
    for axis in range(3):
        fc = paper.animation_data.action.fcurves.find('scale', index=axis)
        assert [k.co[0] for k in fc.keyframe_points] == [707,719,778,792]
    _sparse_finder(scene)
    for root,a,b in (('B040',682,701), ('Flash',696,707), (PHOTO,708,791)):
        for ob in [o[root], *o[root].children_recursive]:
            _visibility(ob,a,b)
    scene['B040 shutter frame'] = FRAME
    scene['B040 print hold'] = 749
    if exposure is not None:
        bind(scene, exposure)
    scene.frame_set(before)
    return verify(scene, dense=False)


def bind(scene, path):
    """Replace only the paper's image. Keep material settings, UVs and paper meshes."""
    import bpy
    src = Path(path).resolve()
    sha = hashlib.sha256(src.read_bytes()).hexdigest()
    mat = scene.objects['Photo | Full frame'].material_slots[0].material
    assert mat.users == 1 and mat.library is None
    node = mat.node_tree.nodes['Exposure']
    old = node.image
    if old and old.packed_file and hashlib.sha256(old.packed_file.data).hexdigest() == sha:
        image = old
    else:
        image = bpy.data.images.load(str(src),check_existing=False)
        assert tuple(image.size)==(1280,720)
        image.name = 'B040 | GEN at frame 697'
        image.colorspace_settings.name = 'sRGB'
        image.pack()
        assert image.packed_file and bytes(image.packed_file.data) == src.read_bytes()
        # A rebuild can still be open on the v7 source when this runs.
        # Blender remaps this relative path on Save As to the new unit folder.
        image.filepath = bpy.path.relpath(str(src)) if bpy.data.filepath else '//' + src.name
        node.image = image
    scene['unit4_exposure'] = image.name
    scene['B040 exposure sha256'] = sha
    return image


def bounds(scene, name):
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    o = scene.objects[name]
    p = [world_to_camera_view(scene,scene.camera,o.matrix_world @ Vector(v)) for v in o.bound_box]
    return tuple(fn(q[i] for q in p) for i in (0,1,2) for fn in (min,max))


def verify(scene, dense=True, exposure=None):
    """Test the actual world geometry and all four edges of the printed photograph."""
    before = scene.frame_current
    o = scene.objects
    root = o[PHOTO]
    assert root.parent is None and not root.constraints
    assert not any(c.data_path in {'location','rotation_quaternion','rotation_euler'}
                   for c in root.animation_data.action.fcurves)
    if exposure is not None:
        image = o[PAPER[0]].material_slots[0].material.node_tree.nodes['Exposure'].image
        assert image.name == scene['unit4_exposure'] and image.packed_file
        assert tuple(image.size) == (1280,720)
        assert bytes(image.packed_file.data) == Path(exposure).read_bytes()
        assert hashlib.sha256(image.packed_file.data).hexdigest() == scene['B040 exposure sha256']
    scene.frame_set(FRAME)
    assert all(not o[name].hide_render and o[name].visible_camera for name in FINDER)
    assert all(o[name].hide_render for name in PAPER)
    for name in FINDER:
        x,X,y,Y,z,Z = bounds(scene,name)
        assert 0 < x < X < 1 and 0 < y < Y < 1 and z > 0,(name,x,X,y,Y)
    for f in (FRAME,FRAME+1):
        scene.frame_set(f)
        for name in BLADES:
            x,X,y,Y,z,Z = bounds(scene,name)
            assert (y<1 and Y>0) == (f==FRAME+1),(f,name,y,Y)
    scene.frame_set(749)
    hold = root.matrix_world.translation.copy()
    edges,gap = 10000.,10000.
    frames = range(707,793) if dense else (707,708,719,749,778,791,792)
    for f in frames:
        scene.frame_set(f)
        assert (hold-root.matrix_world.translation).length<1.e-6
        assert all(o[name].hide_render == (f==707 or f==792) for name in PAPER)
        if f==707 or f==792: continue
        x,X,y,Y,z,Z = bounds(scene,'Photo | rim')
        assert 0 < x < X < 1 and 0 < y < Y < 1 and z>0,(f,x,X,y,Y)
        edges = min(edges,1280*x,1280*(1-X),720*y,720*(1-Y))
        for boat in ('kayak','canoe','longship'):
            n = 'Rim | ' + boat
            if n in o and not o[n].hide_render:
                a,A,b,B,_,_ = bounds(scene,n)
                gap = min(gap,max((a-X)*1280,(x-A)*1280,(y-B)*720,(b-Y)*720))
    assert edges>5 and gap>4,(edges,gap)
    scene.frame_set(before)
    return {'frame':FRAME,'first_blade':FRAME+1,'paper_frames_checked':len(frames)-2,
            'outer_clearance_px':round(edges,3),'card_clearance_px':round(gap,3)}
