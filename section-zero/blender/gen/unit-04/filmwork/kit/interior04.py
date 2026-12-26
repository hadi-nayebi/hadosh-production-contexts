"""B048. Travel into the terminal and meet the Unit 5 camera on the amber point.

The amber mesh, world color ramps and exact entry transform come from Unit 5
frame 1. A stationary backing inside the CRT carries the night sky shader.
No camera child, projected photograph or external texture is used here.
"""
import json
import math
from pathlib import Path
import bpy
from mathutils import Euler, Matrix, Vector


def _ramp(nodes, stops, name):
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.name = name
    ramp.color_ramp.interpolation = "LINEAR"
    els = ramp.color_ramp.elements
    els.remove(els[1])
    for i, row in enumerate(stops):
        el = els.new(row[0]) if i else els[0]
        el.position, el.color = row[0], row[1:]
    return ramp


def _key(socket, frame, value):
    socket.default_value = value
    socket.keyframe_insert("default_value", frame=frame)


def _backing(card, ref, distances):
    # Preserve the shared front-glass shader through 1949. The new material
    # reuses the two Unit 5 world ramps, with the incoming glass color in 1950.
    old = card.active_material.node_tree.nodes["Color Ramp"].color_ramp
    old_colors = [[p.position, *p.color] for p in old.elements]
    mat = bpy.data.materials.new("B048 | CRT interior and amber afterglow")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    nodes, link = tree.nodes, tree.links.new
    window = nodes.new("ShaderNodeTexCoord")
    def vec(op, source, offset=None):
        node = nodes.new("ShaderNodeVectorMath")
        node.operation = op
        link(source, node.inputs[0])
        if offset is not None:
            node.inputs[1].default_value = offset
        return node
    sky_metric = vec("DISTANCE", window.outputs["Window"], ref["center"])
    sky = _ramp(nodes, ref["background"], "Unit 5 | Midnight")
    link(sky_metric.outputs["Value"], sky.inputs[0])
    center = vec("SUBTRACT", window.outputs["Window"], (.5,.5,0))
    radius = vec("MULTIPLY", center.outputs[0], (16/9,1,0))
    dist = vec("LENGTH", radius.outputs[0])
    # Match the projected scale of the glass as the camera approaches.
    def grow(name, stops, scale):
        metric = nodes.new("ShaderNodeMath")
        metric.operation = "MULTIPLY"
        link(dist.outputs["Value"], metric.inputs[0])
        for frame, depth in distances.items():
            _key(metric.inputs[1], frame, depth*scale)
        ramp = _ramp(nodes, stops, name)
        link(metric.outputs[0], ramp.inputs[0])
        return metric, ramp
    a, front = grow("Unit 4 | Phosphor", old_colors, (9/16)*ref["sensor"]/ref["lens"])
    b, halo = grow("Unit 5 | Amber", ref["glow"], 1/distances[1961])
    add = nodes.new("ShaderNodeMixRGB")
    add.blend_type = "ADD"
    add.inputs[0].default_value = ref["factor"]
    link(sky.outputs[0], add.inputs[1])
    link(halo.outputs[0], add.inputs[2])
    blend = nodes.new("ShaderNodeMixRGB")
    blend.name = "From screen to interior"
    link(front.outputs[0], blend.inputs[1])
    link(add.outputs[0], blend.inputs[2])
    _key(blend.inputs[0], 1950, 0.)
    _key(blend.inputs[0], 1961, 1.)
    emission = nodes.new("ShaderNodeEmission")
    link(blend.outputs[0], emission.inputs[0])
    out = nodes.new("ShaderNodeOutputMaterial")
    link(emission.outputs[0], out.inputs[0])
    for i, group in enumerate(((window,), (center,), (radius,), (dist,sky_metric),
            (a,b,sky), (front,halo), (add,), (blend,), (emission,), (out,))):
        for j,node in enumerate(group):
            node.location = ((i-7)*295, 310*j)
    card.material_slots[0].link = "OBJECT"
    card.material_slots[0].material = mat
    return old_colors[0][1:]


def _sphere(scene, hub, ref, start):
    mesh = bpy.data.meshes.new("B048 | Unit 5 phosphor")
    mesh.from_pydata(ref["vertices"], [], ref["faces"])
    mesh.update()
    ball = bpy.data.objects.new("Amber • CRT phosphor", mesh)
    scene.collection.objects.link(ball)
    ball.parent = hub
    ball.matrix_basis = Matrix(ref["local"]).inverted() @ Matrix(ref["amber"])
    mat = bpy.data.materials.new("B048 | Amber point")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    info = tree.nodes.new("ShaderNodeObjectInfo")
    emit = tree.nodes.new("ShaderNodeEmission")
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    info.location, emit.location, out.location = (-480,0),(-240,0),(0,0)
    tree.links.new(info.outputs["Color"], emit.inputs["Color"])
    tree.links.new(emit.outputs[0], out.inputs["Surface"])
    mesh.materials.append(mat)
    for frame, col in ((1950,start),(1961,ref["rgba"])):
        ball.color = col
        ball.keyframe_insert("color", frame=frame)
    for frame, hidden in ((1949,True),(1950,False)):
        ball.hide_render = ball.hide_viewport = hidden
        ball.keyframe_insert("hide_render", frame=frame)
        ball.keyframe_insert("hide_viewport", frame=frame)
    return ball


def _approach(scene, target, hub):
    cam = scene.camera
    assert not cam.parent and not cam.constraints and cam.rotation_mode == "XYZ"
    scene.frame_set(1950)
    start = cam.matrix_world.copy()
    rot0, rot1 = start.to_euler("XYZ"), target.to_euler("XYZ")
    # Work in the film frame. Vary the elevation and azimuth without rolling.
    local0, local1 = (m.to_3x3().transposed() @ (m.translation - hub)
                      for m in (start,target))
    assert abs(rot0.y) < 1.e-5 and abs(rot1.y) < 1.e-5
    keys, distances = {}, {}
    for f in range(1950,1963):
        t = min(1., (f-1950)/11.)
        mix = t*t*(3 - 2*t)
        rot = Euler([a + mix*(b-a) for a,b in zip(rot0,rot1)], "XYZ")
        bias = local0.lerp(local1, mix)
        # Match the incoming closing speed and ease toward Unit 5's dolly.
        bias.z = ((1-mix)*local0.z + mix*local1.z -
                  11*t*(1-t)*(.075*(1-t)-.044*t))
        loc = hub + rot.to_matrix() @ bias
        if f >= 1961:
            rot, loc = rot1, target.translation
        distances[f] = bias.z
        keys[f] = {"location": loc, "rotation_euler": rot}
    curves = cam.animation_data.action.fcurves
    for path in ("location","rotation_euler"):
        for i in range(3):
            curve = curves.find(path, index=i)
            pts = {int(p.co.x):p for p in curve.keyframe_points if 1950 <= p.co.x <= 1962}
            for f in range(1950,1963):
                pt = pts[f]
                pt.interpolation = "LINEAR"
                if f > 1950:
                    pt.co.y = keys[f][path][i]
            curve.update()
    return start, distances


def apply(scene, assets_path):
    ref = json.loads((Path(assets_path)/"CRT-05.json").read_text())
    assert ref["unit"] == 5 and ref["frame"] == 1
    cam = scene.camera
    assert cam.data.lens == ref["lens"] and cam.data.sensor_width == ref["sensor"]
    assert "Hub | local" not in scene.objects and "Amber • CRT phosphor" not in scene.objects
    keep = scene.frame_current
    target = Matrix(ref["camera"])
    hub = bpy.data.objects.new("Hub | local", None)
    hub.empty_display_size = .018
    scene.collection.objects.link(hub)
    hub.matrix_world = Matrix(ref["local"])
    start, distances = _approach(scene, target, hub.matrix_world.translation)
    # Leave the workshop focus rack intact, then use the incoming pinhole lens.
    if cam.data.dof.use_dof:
        for frame, enabled in ((1949, True), (1950, False)):
            cam.data.dof.use_dof = enabled
            cam.data.keyframe_insert("dof.use_dof", frame=frame)
    card = scene.objects["B048 | Interior"]
    # The backing is fixed slightly behind the amber sphere. Its normal
    # bisects the approaching camera rays, covering the full frame throughout.
    normal = (start.col[2].xyz + target.col[2].xyz).normalized()
    rot = normal.to_track_quat("Z","Y").to_matrix() @ Matrix.Rotation(-math.pi/2,3,"X")
    card.parent = None
    card.matrix_parent_inverse.identity()
    card.matrix_world = Matrix.LocRotScale(hub.matrix_world.translation - .06*normal,
                                              rot, Vector((2.6,1.,2.6)))
    color = _backing(card, ref, distances)
    ball = _sphere(scene, hub, ref, color)
    scene["CRT reference"] = ref["scene_sha256"]
    scene.frame_set(1961)
    assert not ball.hide_render and not card.hide_render and not cam.data.dof.use_dof
    assert max(abs(a-b) for r,t in zip(cam.matrix_world,target) for a,b in zip(r,t)) < 1e-6
    assert (ball.matrix_world.translation - Matrix(ref["amber"]).translation).length < 1e-6
    scene.frame_set(keep)
    print("B048 matched camera and amber center at 1961–1962")
