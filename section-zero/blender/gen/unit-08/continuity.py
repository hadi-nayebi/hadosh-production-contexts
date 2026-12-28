"""Read the final evaluated Unit 8 pose for the B083 entrance.

From the directory containing this script, open the consolidated file in
Blender 4.3.2. Keep --python-exit-code before -P so failures stop the build.

    blender -b --factory-startup --disable-autoexec -t 2 <scene.blend> \
        --python-exit-code 1 -P continuity.py -- --write

Replace --write with --verify to check an existing exit.json. An optional
--output selects a different JSON file. Neither mode saves or renders a scene.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


TOL = 1e-4  # World units, matching the shared film frame.


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def matrix(m):
    return [list(row) for row in m]


def only(nodes, kind):
    selected = [n for n in nodes if n.type == kind]
    require(len(selected) == 1, 'Expected one ' + kind)
    return selected[0]


def linked(socket, source_type, name=None):
    require(len(socket.links) == 1, 'Missing shader link')
    link = socket.links[0]
    require(link.from_node.type == source_type and
            (not name or link.from_socket.name == name), 'Unexpected shader source')
    return link.from_node


def style(scene, objects):
    """Read the live shader chain. Fail on a different chain instead of guessing."""
    world = scene.world
    background = linked(only(world.node_tree.nodes, 'OUTPUT_WORLD').inputs['Surface'], 'BACKGROUND')
    ramp = linked(background.inputs['Color'], 'VALTORGB')
    distance = linked(ramp.inputs[0], 'VECT_MATH', 'Value')
    require(distance.operation == 'DISTANCE', 'World gradient changed')
    linked(distance.inputs[0], 'TEX_COORD', 'Window')
    require(not distance.inputs[1].is_linked and not background.inputs['Strength'].is_linked,
            'World inputs now require additional evaluation')
    lights = [o for o in objects.values() if o.type == 'LIGHT' and not o.hide_render]
    require(not lights, 'The emissive stage now has additional lights')
    nodes = scene.node_tree.nodes
    switch = linked(only(nodes, 'COMPOSITE').inputs[0], 'SWITCH')
    require(not switch.check, 'The detail insert must be closed at exit')
    glare = linked(switch.inputs[0], 'GLARE')
    linked(glare.inputs[0], 'R_LAYERS')
    view = scene.view_settings
    return dict(engine=scene.render.engine, lights=[], color_space='scene linear RGBA',
                view_transform=view.view_transform, look=view.look, exposure=view.exposure,
                gamma=view.gamma, display=scene.display_settings.display_device,
                film_transparent=scene.render.film_transparent,
                world=dict(coordinates='Window', operation=distance.operation,
                           center=list(distance.inputs[1].default_value),
                           strength=background.inputs['Strength'].default_value,
                           interpolation=ramp.color_ramp.interpolation,
                           stops=[[v.position, list(v.color)] for v in ramp.color_ramp.elements]),
                compositor=dict(enabled=scene.render.use_compositing,
                                glare=glare.glare_type, threshold=glare.threshold,
                                quality=glare.quality, size=glare.size, mix=glare.mix,
                                detail_insert=switch.check))


def object_shader(material):
    surface = only(material.node_tree.nodes, 'OUTPUT_MATERIAL').inputs['Surface']
    mix = linked(surface, 'MIX_SHADER')
    linked(mix.inputs[0], 'OBJECT_INFO', 'Alpha')
    clear = linked(mix.inputs[1], 'BSDF_TRANSPARENT')
    emission = linked(mix.inputs[2], 'EMISSION')
    linked(emission.inputs['Color'], 'OBJECT_INFO', 'Color')
    require(not emission.inputs['Strength'].is_linked, 'Expected constant emission strength')
    return dict(factor='Object Info.Alpha', first='Transparent BSDF',
                transmission=list(clear.inputs['Color'].default_value),
                second='Emission', color='Object Info.Color',
                strength=emission.inputs['Strength'].default_value)


def language_grid(scene, objects, distant, recorded):
    """Read the evaluated GN inputs. The dashed meshes themselves have identity poses."""
    name = 'Origin grid | Language space'
    grid = objects[name]
    library = grid.modifiers['Grid screen width'].node_group.library
    require(library and not library.is_missing, 'Missing linked grid library')
    origin = grid.matrix_world.translation
    size = grid['world_size']
    require((origin-distant).length < TOL and size > 0 and
            max(abs(x-size) for x in grid.matrix_world.to_scale()) < TOL,
            'Detached or rescaled language grid')
    require(grid['env'] == 'computer' and grid['grid_alpha'] > 0 and
            grid['grid_reveal'] > 0, 'Missing computer grid at cut')

    def occurrence(obj, modifier, group):
        md = obj.modifiers[modifier]
        nt = md.node_group
        require(obj.get('grid_asset') and obj.visible_camera and not obj.hide_render and
                md.show_render and nt.name == group and nt.library == library and
                len(obj.data.vertices) > 0, 'Missing grid geometry '+obj.name)
        values = {}
        for socket in nt.interface.items_tree:
            if getattr(socket, 'in_out', None) != 'INPUT' or socket.name == 'Geometry':
                continue
            value = md[socket.identifier]
            if socket.name in ('Grid','Material'):
                require(value.library == library, 'Unlinked grid input '+socket.name)
            values[socket.name] = value.name if isinstance(value,bpy.types.ID) else value
        require(values['Camera'] == scene.camera.name and
                abs(values['Lens']-scene.camera.data.lens) < TOL and
                abs(values['Sensor']-scene.camera.data.sensor_width) < TOL,
                'Wrong grid camera '+obj.name)
        recorded.add(obj.name)
        return dict(name=obj.name, world=matrix(obj.matrix_world), rgba=list(obj.color),
                    grid_alpha=obj['grid_alpha'], node_group=nt.name, inputs=values)

    sheet = occurrence(grid, 'Grid screen width', 'GridAsset | screen width')
    sheet.update(library_sha256=digest(bpy.path.abspath(library.filepath)),
                 origin=list(origin), world_size=size, grid_reveal=grid['grid_reveal'],
                 grid_base_line=grid['grid_base_line'], grid_base_principal=grid['grid_base_principal'],
                 hub=grid.parent.name, hub_world=matrix(grid.parent.matrix_world), rulers={})
    z = grid.matrix_world.to_3x3().col[2].normalized()
    for sign, key in ((1,'z+'),(-1,'z-')):
        ruler = objects[name+' | '+key+' ruler']
        row = occurrence(ruler, 'Screen dash', 'SZ Screen Dash')
        inputs = row['inputs']
        a = objects[inputs['Start']].matrix_world.translation
        b = objects[inputs['End']].matrix_world.translation
        require(inputs['End'] == name+' | '+key+' end' and (a-origin).length < TOL and
                ((b-a).normalized()-sign*z).length < TOL and inputs['Radius'] > 0 and
                abs(row['grid_alpha']-grid['grid_alpha']) < TOL, 'Detached ruler '+key)
        row.update(start=list(a), end=list(b), z_weight=ruler['z_weight'])
        sheet['rulers'][key] = row
    return sheet


def world_label(objects, name, word, shader, projection, width, height, recorded):
    """World transforms are authoritative. Pixel boxes use a top-left origin."""
    text = objects['Text | '+name]
    data = text.data
    label = dict(body=word, size=data.size, align=[data.align_x,data.align_y],
                 font=Path(data.font.filepath).name, font_sha256=digest(bpy.path.abspath(data.font.filepath)))
    anchor = objects.get('Tag | '+name)
    if anchor is not None:
        label['anchor'] = list(anchor.matrix_world.translation)
        label['pixel_size'] = anchor.get('pixel_size')
    for layer in ('Text','Shade'):
        obj = objects[layer+' | '+name]
        require(obj.type == 'FONT' and obj.data.body == word and obj.data.font == data.font and
                not obj.hide_render and obj.visible_camera and obj.color[3] > 0 and
                obj.active_material == shader, 'Wrong label or underprint '+obj.name)
        corners = [projection @ obj.matrix_world @ Vector((*v,1)) for v in obj.bound_box]
        require(all(p.w > 0 for p in corners), 'Label behind camera '+obj.name)
        x = [(1+p.x/p.w)*width/2 for p in corners]
        y = [(1-p.y/p.w)*height/2 for p in corners]
        require(0 <= min(x) < max(x) <= width and 0 <= min(y) < max(y) <= height,
                'Clipped label '+obj.name)
        recorded.add(obj.name)
        label[layer] = dict(name=obj.name, world=matrix(obj.matrix_world), rgba=list(obj.color),
                            dimensions=list(obj.dimensions), bbox_px=[min(x),min(y),max(x),max(y)],
                            resolution_u=obj.data.resolution_u, size=obj.data.size, offset=obj.data.offset,
                            align=[obj.data.align_x,obj.data.align_y])
    return label


def camera_at(scene, frame):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    cam = scene.camera.evaluated_get(dg)
    return cam.matrix_world.copy(), cam.data.lens, cam.data.shift_x, cam.data.shift_y


def camera_exit(scene):
    last = scene.frame_end
    pose, lens, x, y = camera_at(scene, last)
    first = last
    previous = camera_at(scene, last-1)
    for f in range(last-1, scene.frame_start-1, -1):
        m, l, sx, sy = camera_at(scene, f)
        err = max(abs(m[i][j]-pose[i][j]) for i in range(4) for j in range(4))
        if max(err, abs(l-lens), abs(sx-x), abs(sy-y)) > 1e-6:
            break
        first = f
    scene.frame_set(last)
    dg = bpy.context.evaluated_depsgraph_get()
    cam = scene.camera.evaluated_get(dg)
    data = cam.data
    target = scene.objects['Aim • focus rail'].evaluated_get(dg).matrix_world.translation
    optical = pose.normalized()
    forward = -optical.to_3x3().col[2]
    require((forward-(target-pose.translation).normalized()).length < TOL, 'Camera aim drift')
    return dict(world=matrix(pose), optical_world=matrix(optical), position=list(pose.translation),
                forward=list(forward), aim=list(target), type=data.type, lens=lens,
                sensor_width=data.sensor_width, sensor_height=data.sensor_height,
                sensor_fit=data.sensor_fit, shift=[x,y], clip=[data.clip_start,data.clip_end],
                dof=data.dof.use_dof, hold_from=first, hold_frames=last-first+1,
                last_frame_delta=list(pose.translation-previous[0].translation),
                previous_world=matrix(previous[0]), previous_lens=previous[1])


def export(scene):
    require(bpy.data.filepath and len(bpy.data.scenes) == 1, 'Open the consolidated scene')
    render = scene.render
    fps = render.fps / render.fps_base
    require(fps == 30 and scene.frame_start == 1 and scene.frame_end > 1, 'Invalid frame range')
    require(scene.timeline_markers.get('B082.8'), 'Missing final beat')
    # Sample before retaining any evaluated references, which frame_set invalidates.
    camera = camera_exit(scene)
    dg = bpy.context.evaluated_depsgraph_get()
    objects = {o.name:o.evaluated_get(dg) for o in scene.objects}
    hub = objects['Hub | common'].matrix_world.translation
    sphere = objects['ATLAS • Concept sphere']
    scale = sphere.matrix_world.to_scale()
    radius = scale.x
    require((sphere.matrix_world.translation-hub).length < TOL and min(scale) > 0
            and max(scale)-min(scale) < TOL, 'Common origin or radius drift')
    distant = objects['Origin | apparent to distant'].matrix_world.translation
    require((distant-hub).length > radius, 'Missing distant origin')
    lamp = objects.get('Warm origin',objects['Lantern | 0'])
    shader = lamp.active_material
    visual = style(scene, objects)
    visual['vector_shader'] = object_shader(shader)
    library = lamp.data.library
    require(library and not library.is_missing, 'Missing shared profiles')
    library_hash = digest(bpy.path.abspath(library.filepath))
    profiles = set()

    def part(obj):
        require(not obj.hide_render and obj.visible_camera and obj.data.library == library
                and obj.active_material == shader, 'Changed profile or visibility for '+obj.name)
        profiles.add(obj.name)
        return dict(world=matrix(obj.matrix_world), rgba=list(obj.color))

    def dot(obj, point):
        require((obj.matrix_world.translation-point).length < TOL, 'Detached marker')
        return dict(**part(obj), radius=obj.dimensions.x/2)

    def arrow(name, expected=None):
        shaft = objects[name+' · shaft']
        head = objects[name+' · head']
        # Both linked profiles span local Z = 0..1. The head's upper ring
        # has a nonzero radius, so use the cap center rather than a vertex.
        for obj in (shaft, head):
            zs = [v.co.z for v in obj.data.vertices]
            require(abs(min(zs)) < 1e-6 and abs(max(zs)-1) < 1e-6, 'Unexpected axial profile')
        tail = shaft.matrix_world.translation
        tip = head.matrix_world @ Vector((0,0,1))
        require((tail-distant).length < TOL, 'Detached shaft '+name)
        require(expected is None or (tip-expected).length < TOL, 'Detached head '+name)
        delta = tip-tail
        direction = delta.normalized()
        require(delta.length > 0 and all((obj.matrix_world.to_3x3().col[2].normalized()-direction).length
                < TOL for obj in (shaft,head)), 'Misaligned arrow '+name)
        return dict(tail=list(tail), tip=list(tip), vector=list(delta), length=delta.length,
                    unit_vector=list(direction), shaft=part(shaft), head=part(head))

    ids = sorted(o['concept_id'] for o in objects.values() if 'concept_id' in o)
    require(len(ids) == len(set(ids)) == 13 and 'boat' in ids, 'Expected 13 stable concept IDs')
    active = {}
    total = Vector((0,0,0))
    for name in ids:
        point = objects['Tip | '+name].matrix_world.translation
        total += point
        offset = point-hub
        require(abs(offset.length-radius) < .001*radius, 'Off-shell tip '+name)
        # The original R6 convention uses the sphere center for unit_vector.
        # The visible arrow now starts at the separately measured distant origin.
        active[name] = dict(tip=list(point), unit_vector=list(offset.normalized()),
                            arrow=arrow('Concept | '+name,point),
                            marker=dot(objects['Opal | '+name],point))
    mean = total/len(ids)
    mean_anchor = objects['Arithmetic mean of 13'].matrix_world.translation
    require((mean-mean_anchor).length < TOL, 'Incorrect arithmetic mean')
    languages = {'English':arrow('English • mean',mean)}
    others = sorted(n.removesuffix(' · shaft') for n in objects
                    if n.startswith('Language ') and n.endswith(' · shaft'))
    require(not others and list(languages)==['English'], 'Only English is visible at B083')
    cam = scene.camera.evaluated_get(dg)
    w,h = render.resolution_x,render.resolution_y
    project = cam.calc_matrix_camera(dg,x=w,y=h,scale_x=render.pixel_aspect_x,
                                     scale_y=render.pixel_aspect_y) @ cam.matrix_world.normalized().inverted()
    labels = {word:world_label(objects,name,word,shader,project,w,h,profiles)
              for name,word in [('English','English'),('common origin','common origin')]}
    grid = language_grid(scene,objects,distant,profiles)
    marker = dict(name=lamp.name, **dot(lamp,distant))
    glow = []
    for i in range(6):
        obj = objects['Lantern | '+str(i)]
        glow.append(dict(name=obj.name, **dot(obj,distant)))
    drawn = {name for name,o in objects.items() if o.type in {'MESH','CURVE','FONT'}
             and not o.hide_render and o.visible_camera}
    require(drawn == profiles, 'Final drawable mismatch '+str(sorted(drawn ^ profiles)))
    shot = dict(frame=scene.frame_end, origin=list(hub), radius=radius, active=active,
                distant_origin=list(distant), distant_marker=marker, camera=camera,
                english_mean=list(mean_anchor), languages=languages, label=labels['English'],
                labels=labels, grid=grid, glow=glow,
                transfer=dict(id='boat', source_language='English', next_beat='B083',
                  status='Still attached. Take the idea from the English tip in Unit 9.',
                  idea_offset_world=list(Vector(active['boat']['tip'])-mean)))
    return dict(schema='direction.concept-exit.v2', from_beat='B082.8', to_beat='B083',
                entrance_provisional=bool(scene['entrance_provisional']), approved=False,
                conventions='World XYZ, Z up. Row-major matrices act on column vectors. '
                'Use optical_world without inherited camera scale. Lens and sensors in mm. '
                'Active tips use the common hub. Arrow vectors use the actual distant tail. '
                'Pixel boxes use the unscaled render size, origin upper left. '
                'label aliases labels.English. Use labels once for the two names.',
                scene_sha256=digest(bpy.data.filepath), profiles_sha256=library_hash,
                blender=bpy.app.version_string, fps=fps,
                resolution=[render.resolution_x,render.resolution_y,render.resolution_percentage],
                pixel_aspect=[render.pixel_aspect_x,render.pixel_aspect_y],
                shared_scene=shot, style=visual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--write',action='store_true')
    modes.add_argument('--verify',action='store_true')
    parser.add_argument('--output',type=Path,default=Path(__file__).with_name('exit.json'))
    opts = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    require(opts.output.suffix.lower() == '.json', 'Use a JSON destination')
    data = export(bpy.context.scene)
    payload = json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False)+'\n'
    if opts.write:
        opts.output.write_text(payload,encoding='utf-8')
    else:
        expected = json.loads(opts.output.read_text(encoding='utf-8'))
        require(expected == data, 'Exit differs from the evaluated scene. Check the source revision.')
    shot = data['shared_scene']
    print('B083', 'written' if opts.write else 'verified', shot['frame'], 'camera hold',
          shot['camera']['hold_frames'], 'frames,',len(shot['active']),'concepts,',
          len(shot['languages']),'languages, scene',data['scene_sha256'])


if __name__ == '__main__':
    main()
