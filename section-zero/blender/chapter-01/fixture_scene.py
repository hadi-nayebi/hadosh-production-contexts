"""A silent two-cue GEN project with procedural geometry and sparse ballistic keys."""
from pathlib import Path

import bpy
from mathutils import Vector
import build_unit as gen

REST = .8


def finish(name, color, bevel=0):
    obj = bpy.context.object
    obj.name = name
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    bsdf = material.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = .3
    obj.data.materials.append(material)
    if bevel:
        edge = obj.modifiers.new('Round edge', 'BEVEL')
        edge.width, edge.segments = bevel, 4
    else:
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def sets(scene, directory):
    settings = gen.spec(directory, 'sets')
    bpy.ops.mesh.primitive_plane_add(size=80)
    finish('Stage', settings['floor'])
    for name in ('key', 'rim'):
        light = settings[name]
        bpy.ops.object.light_add(type='AREA', location=light['location'])
        obj = bpy.context.object
        obj.name = name
        obj.data.energy = light['power']
        obj.data.size = light['size']
        obj.rotation_euler = (-obj.location).to_track_quat('-Z', 'Y').to_euler()
    return {'movers': {}}


def assets(scene, directory):
    for ball in gen.spec(directory, 'assets')['balls']:
        name = ball['name']
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.07, depth=.30)
        finish(name + ' base', gen.spec(directory, 'sets')['base'], .065)
        bpy.ops.mesh.primitive_torus_add(major_segments=96, major_radius=.85, minor_radius=.035)
        finish(name + ' rim', ball['color'])
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.5)
        finish(name, ball['color'])


def layout(scene, directory):
    for ball in gen.spec(directory, 'assets')['balls']:
        for suffix, z in ((' base', .15), (' rim', .30), ('', REST)):
            scene.objects[ball['name'] + suffix].location = (ball['x'], 0, z)


def camera(scene, directory):
    spec = gen.spec(directory, 'camera')
    bpy.ops.object.camera_add(location=spec['location'])
    cam = scene.camera = bpy.context.object
    cam.name = spec['object']
    cam.rotation_euler = (Vector(spec['aim']) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = spec['width']
    return cam


def generate(path, controls, exposure=None):
    directory = Path(path).parent.parent / 'spec'

    def hook(stage, scene, d):
        if stage != 'layout':
            return
        scene.render.resolution_x, scene.render.resolution_y = gen.spec(d, 'render')['resolution']
        anim = gen.spec(d, 'anim')
        for jump in anim['jumps']:
            a, b = jump['first'], jump['last']
            jump.setdefault('height', controls.get(jump.get('height_control')))
            # Free handles at thirds exactly encode z = rest + 4h t(1-t).
            dt, top = (b - a)/3, REST + 4*jump['height']/3
            keys = [gen.S.key(a, REST, 'BEZIER', (a-dt, REST), (a+dt, top)),
                    gen.S.key(b, REST, 'BEZIER', (b-dt, top), (b+dt, REST))]
            anim['channels'].append(dict(owner=jump['owner'], owner_kind='OBJECT',
                                         path='location', index=2, action=jump['owner'] + ' arc', keys=keys))

    def verify(scene, d):
        jumps = gen.spec(d, 'anim')['jumps']
        assert len(scene.timeline_markers) == len(jumps) == 2
        for f in range(scene.frame_start, scene.frame_end + 1):
            scene.frame_set(f)
            for jump in jumps:
                a, b = jump['first'], jump['last']
                t = min(1, max(0, (f - a)/(b - a)))
                expected = REST + 4 * t * (1-t) * jump['height']
                obj = scene.objects[jump['owner']]
                assert abs(obj.matrix_world.translation.z - expected) < 1e-5, (f, obj.name)
        return {'curves': len(jumps), 'frames_evaluated': scene.frame_end}

    return gen.generate(directory, hooks=hook,
                        stages=dict(sets=sets, assets=assets, layout=layout, camera=camera, verify=verify))
