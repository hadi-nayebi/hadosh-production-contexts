"""Render helpers for the character sheets: append a character from its .blend, lights, cameras, Cycles settings."""
import os
import sys
import math
import time
import numpy as np
import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cmat
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BLEND = os.environ.get('P3_BLEND_OUT') or os.path.join(ROOT, 'blend')
TMP = os.path.join(ROOT, 'tmp')


def new_scene(res=(960, 540), spp=24, engine='CYCLES', denoise=False, world='#5E5478', world_str=0.35):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = engine
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    if engine == 'CYCLES':
        cy = sc.cycles
        cy.device = 'CPU'
        cy.samples = spp
        cy.use_adaptive_sampling = True
        cy.adaptive_threshold = 0.02
        cy.adaptive_min_samples = max(8, spp // 4)
        cy.use_denoising = denoise
        if denoise:
            cy.denoiser = 'OPENIMAGEDENOISE'
        cy.max_bounces = 4
        cy.diffuse_bounces = 1
        cy.glossy_bounces = 1
        cy.transmission_bounces = 2
        cy.transparent_max_bounces = 4
        cy.sample_clamp_indirect = 2.0
        cy.use_light_tree = True
        cy.caustics_reflective = False
        cy.caustics_refractive = False
        sc.render.threads_mode = 'FIXED'
        sc.render.threads = 4
    if engine.startswith('BLENDER_EEVEE'):
        sc.eevee.taa_render_samples = spp
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy' if 'AgX - Punchy' in [l for l in ('AgX - Punchy',)] else 'None'
    w = bpy.data.worlds.new('W')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = cmat.lin(world)
    bg.inputs['Strength'].default_value = world_str
    sc.world = w
    return sc


def append_char(name, offset=(0, 0, 0), rot_z=0.0):
    path = os.path.join(BLEND, name + '.blend')
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = ['CH_' + name]
    coll = dst.collections[0]
    bpy.context.scene.collection.children.link(coll)
    rig = bpy.data.objects[name + '_rig']
    rig.location = offset
    rig.rotation_euler = (0, 0, math.radians(rot_z))
    bpy.context.view_layer.update()
    return rig, coll


def area_light(name, loc, target, power, col, size=1.0, spread=180):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = power
    ld.color = cmat.lin(col)[:3]
    ld.size = size
    ld.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.visible_camera = False
    look_at(ob, target)
    return ob


def point_light(name, loc, power, col, radius=0.05):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = power; ld.color = cmat.lin(col)[:3]; ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def look_at(ob, target, roll=0.0):
    d = Vector(target) - Vector(ob.location)
    q = d.to_track_quat('-Z', 'Y')
    ob.rotation_euler = q.to_euler()
    if roll:
        ob.rotation_euler.rotate_axis('Z', math.radians(roll))


def camera(loc, target, lens=50, name='Cam', ortho=None, sensor=36):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    cd.clip_start = 0.01
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, target)
    bpy.context.scene.camera = ob
    return ob


def studio_lights(center=(0, 0, 1.2), scale=1.0, key_power=260, fill_power=90, rim_power=220):
    """Warm motivated key (lamp, camera right above), cool lilac fill (camera left), warm-peach rim from behind."""
    c = Vector(center)
    key = area_light('key', c + Vector((-1.6, -2.0, 1.3)) * scale, c, key_power * scale ** 2, '#FFC48A', size=0.9 * scale)
    fill = area_light('fill', c + Vector((2.2, -1.6, 0.2)) * scale, c, fill_power * scale ** 2, '#9C8FD0', size=2.0 * scale)
    rim = area_light('rim', c + Vector((0.8, 2.2, 1.2)) * scale, c, rim_power * scale ** 2, '#FFB39A', size=0.8 * scale)
    return key, fill, rim


def floor(z=0.0, col='#4A3F5E', size=30):
    me = bpy.data.meshes.new('floor')
    s = size / 2
    me.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [[0, 1, 2, 3]])
    ob = bpy.data.objects.new('floor', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(cmat.flat_material('floor', col, rough=0.9, spec=0.1))
    return ob


def backdrop(col='#4E4466', y=3.0, z0=0.0, size=30):
    me = bpy.data.meshes.new('bd')
    s = size / 2
    me.from_pydata([(-s, y, z0), (s, y, z0), (s, y, z0 + size), (-s, y, z0 + size)], [], [[0, 1, 2, 3]])
    ob = bpy.data.objects.new('backdrop', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(cmat.flat_material('bd', col, rough=0.95, spec=0.05))
    return ob


def render(path, label=''):
    t0 = time.time()
    sc = bpy.context.scene
    sc.render.filepath = path
    sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    print(f'RENDER {os.path.basename(path)} {dt:.1f}s {label}', flush=True)
    return dt


def head_world(rig):
    pb = rig.pose.bones['head']
    return rig.matrix_world @ pb.head, rig.matrix_world @ pb.tail
