"""Unit 4 layers for the shared Chapter 1 GEN builder.

The workshop, dictionary, plane meshes and grid come from linked assets. The
unit contributes geometry, shader definitions, layout, native curve tracks and
a few derived motions. The only generated texture is the B040 clean exposure.
"""
import hashlib
import json
import math
import os
import runpy
import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent
UNIT = ROOT / 'unit4-build'
SPEC = UNIT / 'spec'
ASSETS = UNIT / 'assets'
sys.path.insert(0, str(ROOT / 'kit'))
import build_unit as gen
import arrow_tips
import grid_asset as grid
import print04

GRID = 'Origin grid | Size, history and speed'
PAPER = 'Photo | Full frame'
GLYPH = 'CRT | ? · 1563 • face'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def spec(name):
    return read(SPEC / (name + '.json'))


def load_ids(filename, selections, clean=False):
    """Only link named asset data. A scene, action or image in either prop bank is an error."""
    with bpy.data.libraries.load(str(filename), link=True) as (src, dst):
        if clean:
            assert not (src.scenes or src.objects or src.cameras or src.images or src.actions), filename
        for kind, names in selections.items():
            absent = set(names).difference(getattr(src, kind))
            if absent:
                raise ValueError(f'{filename.name} lacks {kind}: {sorted(absent)}')
            setattr(dst, kind, sorted(set(names)))
    return {kind: {x.name: x for x in getattr(dst, kind)} for kind in selections}


def assign(owner, fields):
    for name, value in fields.items():
        setattr(owner, name, value)


def lanes(owner, rows):
    """Install real F-curves. Preserve free Bezier handles and discrete holds."""
    for row in rows:
        path, i = row['path'], row['index']
        curve = gen.fcurve(owner, path, i, owner.name + ' | motion')
        keys = row['keys']
        points = curve.keyframe_points
        points.clear()
        points.add(len(keys))
        for p, k in zip(points, keys):
            p.co = k[:2]
            p.interpolation = {'L': 'LINEAR', 'B': 'BEZIER', 'C': 'CONSTANT'}[k[2]]
            if k[2] == 'B':
                p.handle_left_type = p.handle_right_type = 'FREE'
                p.handle_left = k[3:5]
                p.handle_right = k[5:7]
        curve.update()
        for p, k in zip(points, keys):
            if k[2] == 'B':
                p.handle_left, p.handle_right = k[3:5], k[5:7]
        curve.update_autoflags(owner)


def close_crt(objects, names):
    for n in names:
        o = objects[n]
        for field in ('hide_render', 'hide_viewport'):
            lanes(o, [dict(path=field, index=0, keys=[[1949, 0, 'C'], [1950, 1, 'C']])])


def withdraw_cards(scene, names, start, end):
    """Scale all 13 labels together while retaining the original arrows."""
    if not (1603 < start < end < 1950):
        raise ValueError('Expected a label exit between register contact and screen crossing')
    scene.frame_set(start)
    for n in names:
        card = scene.objects[n]
        initial = card.scale.copy()
        assert min(initial) > 0.01
        for f in range(start, end + 1):
            t = (f - start) / (end - start)
            card.scale = initial * (1 - t*t*(3-2*t))
            card.keyframe_insert('scale', frame=f)
        for fc in card.animation_data.action.fcurves:
            if fc.data_path == 'scale':
                for pt in fc.keyframe_points:
                    if pt.co.x >= start:
                        pt.interpolation = 'LINEAR'
        for ch in card.children_recursive:
            if ch.type not in ('MESH', 'FONT', 'CURVE'):
                continue
            for field in ('hide_viewport', 'hide_render'):
                # Excluded clear plates do not evaluate automatically in this view layer.
                # Their original channels are still visible through the penultimate frame.
                setattr(ch, field, False)
                ch.keyframe_insert(field, frame=end-1)
                setattr(ch, field, True)
                ch.keyframe_insert(field, frame=end)
                for pt in ch.animation_data.action.fcurves.find(field).keyframe_points:
                    if pt.co.x >= end-1:
                        pt.interpolation = 'CONSTANT'
    scene['R5 | Map exit'] = json.dumps([start, end, names])
    scene.frame_set(1)


def raise_label(obj, clearance):
    """Independent spring-free lift over the speedboat's inherited path."""
    for axis, amount in enumerate((0.06, 0., clearance)):
        grid._key_fc(obj, 'location', axis,
                     [(1, 0.), (40, amount), (240, amount), (310, 0.)], 'BEZIER')


def lock_register(objects, slot):
    objects['B046 | FOURTH underline'].location.x = slot
    value = objects['B046 | A fourth value']
    value.location.x = slot - objects['Ink | ?'].location.x
    objects['Ink | ,.005'].location.x = 0.804 - value.location.x


def capture(scene, dest, frame):
    """B040 sees the scene at the instant of exposure, outside the review pose map."""
    scene.frame_set(frame)
    r, c = scene.render, scene.cycles
    overrides = [(r, dict(resolution_percentage=100, filepath=str(dest), use_border=False,
                          use_sequencer=False, use_persistent_data=False)),
                 (c, dict(samples=8, use_adaptive_sampling=False, use_denoising=False)),
                 (r.image_settings, dict(file_format='PNG', color_mode='RGB', color_depth='8'))]
    overrides.extend((layer, dict(samples=0)) for layer in scene.view_layers if layer.use)
    masks = (*print04.FINDER, *print04.BLADES, *print04.PAPER)
    overrides.extend((scene.objects[n], dict(visible_camera=False, visible_shadow=False)) for n in masks)
    before = [(obj, {k: getattr(obj, k) for k in changes}) for obj, changes in overrides]
    try:
        for obj, changes in overrides:
            assign(obj, changes)
        bpy.context.view_layer.update()
        assert bpy.ops.render.render(write_still=True) == {'FINISHED'}
        assert dest.read_bytes()[-8:-4] == b'IEND'
    finally:
        for obj, values in before:
            assign(obj, values)
        scene.frame_set(1)


class MapLayers:
    def __init__(self, out, controls, exposure):
        self.out = out
        self.control = controls
        self.reusable = exposure
        self.mats, self.objs = {}, {}
        self.rig = spec('rig')
        self.look = spec('look')
        self.assets_data = spec('assets')

    def sets(self, scene, directory):
        """Local placements reference linked meshes, curves and lights."""
        templates = spec('sets')
        for scope, names in templates['objects'].items():
            shared = [n for n, lib in self.look['from_library'].items() if lib == scope]
            bank = load_ids(ROOT / templates['libraries'][scope],
                            {'objects': names, 'materials': shared})
            self.mats.update(bank['materials'])
            for n in names:
                ob = bank['objects'][n].copy()
                ob.animation_data_clear()
                ob.name = n
                assert ob.name == n and ob.library is None
                self.objs[n] = ob
        scene.cycles.light_sampling_threshold = 0.
        scene.cycles.use_light_tree = False
        scene.render.use_compositing = scene.render.use_persistent_data = False
        scene.render.filepath = '//exports/04/'

    def assets(self, scene, directory):
        a = self.assets_data
        geo = load_ids(ASSETS / 'geometry.blend',
                       {kind: [n for attr, n in a['geometry'].values() if attr == kind]
                        for kind in ('meshes', 'curves')}, clean=True)
        groups = a['collections']
        for i, g in enumerate(groups):
            coll = scene.collection
            if i:
                coll = bpy.data.collections.new(g['name'])
                scene.collection.children.link(coll)
            for name in g['members']:
                if name not in self.objs:
                    data = None
                    if name in a['geometry']:
                        kind, datablock = a['geometry'][name]
                        data = geo[kind][datablock]
                    elif name == self.rig['camera']:
                        data = bpy.data.cameras.new(self.rig['optics'])
                    elif name == GRID:
                        data = bpy.data.meshes.new(GRID + ' base')
                    self.objs[name] = bpy.data.objects.new(name, data)
                coll.objects.link(self.objs[name])
            if g['excluded']:
                bpy.context.view_layer.layer_collection.children[g['name']].exclude = True
        for ob, mods in a['modifiers'].items():
            for name, kind, properties in mods:
                assign(self.objs[ob].modifiers.new(name, kind), properties)
        assert not any(img.packed_file for img in bpy.data.images)

    def layout(self, scene, directory):
        layout = spec('layout')
        for name, o in self.objs.items():
            p = layout.get(name, {}).copy()
            if 'parent' in p:
                o.parent = self.objs.get(p.pop('parent'))
            elif o.parent:
                o.parent = self.objs[o.parent.name]
            if 'parent_inverse' in p:
                o.matrix_parent_inverse = Matrix(p.pop('parent_inverse'))
            if 'cue' in p:
                o['cue'] = p.pop('cue')
            assign(o, p)
        for n, specifications in self.assets_data['constraints'].items():
            for label, kind, target, fields in specifications:
                c = self.objs[n].constraints.new(kind)
                c.name = label
                c.target = self.objs[target]
                assign(c, fields)
        lock_register(self.objs, self.control['register_slot'])
        bpy.context.view_layer.update()

    def animation(self, scene, directory):
        for source in ('motion', 'labels', 'vectors'):
            for name, track in spec(source).items():
                if name.startswith(GRID):
                    continue
                if name == 'B037 | Suspended XY':
                    for row in track:
                        if row['path'] == 'location' and row['index'] == 2:
                            for key in row['keys']:
                                key[1] += (self.control['lift_height'] - 1.3) * (key[1] - .04) / 1.26
                lanes(self.objs[name], track)
        lanes(self.objs['B037 | Suspended XY'], [
            dict(path='location', index=i, keys=[[128, 0., 'L'], [190, 0., 'L']]) for i in (0, 1)])
        raise_label(self.objs['Word | speedboat • lift'], self.control['lift_clearance'])
        close_crt(self.objs, self.rig['crt_shell'])
        withdraw_cards(scene, self.rig['exit_cards'], self.control['exit_start'], self.control['exit_end'])

    def appearance(self, scene, directory):
        data = self.look
        bank = load_ids(ASSETS / 'surfaces.blend', {'materials': data['local']}, clean=True)
        # Copy only materials whose animation, coordinates or exposure belong to the shot.
        pigment = spec('pigment')
        local = set(pigment) | set(data['object_coordinates']) | {data['slots'][PAPER]['0']}
        for name, mat in bank['materials'].items():
            self.mats[name] = mat.copy() if name in local else mat
        for name, coord in data['object_coordinates'].items():
            for node, obj in coord.items():
                self.mats[name].node_tree.nodes[node].object = self.objs[obj]
        for name, slots in data['slots'].items():
            for idx, key in slots.items():
                slot = self.objs[name].material_slots[int(idx)]
                slot.link = 'OBJECT'
                slot.material = self.mats[key]
        for name, track in pigment.items():
            lanes(self.mats[name].node_tree, track)

    def camera(self, scene, directory):
        rig = self.rig
        scene.camera = cam = self.objs[rig['camera']]
        cam.data.lens = rig['lens']
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = rig['aperture']
        cam.data.dof.focus_distance = 10.
        shot = spec('camera')[cam.name]
        for row in shot:
            if row['path'] == 'rotation_euler' and row['index'] == 0:
                for key in row['keys']:
                    f = key[0]
                    t = max(0., min(1., (f-6)/91., (1921-f)/78.))
                    key[1] += math.radians(18.-self.control['camera_pitch']) * t*t*(3-2*t)
        lanes(cam, shot)
        lanes(cam.data, spec('optics')[rig['optics']])
        scene.frame_set(1)
        origin = self.objs['Hub | tray']
        instance = grid.Occurrence('Size, history and speed', 'tray', rig['seam']['tray'],
                                   rig['grid_size'], -60, 1862, open_len=32, exit_len=17,
                                   env='workshop', reason='Lift with suspended plane')
        assets = grid.link_asset(str(ROOT / 'kit/assets/grid.blend'))
        built = grid.place(instance, origin, assets, cam, bpy.data.collections['Origin grid'])
        md = built['grid'].modifiers[grid.MOD_WIDTH]
        md[grid._ident(md.node_group, 'Floor px')] = rig['grid_floor']
        md[grid._ident(md.node_group, 'Material')] = self.mats['Teal ink to suspended grid']
        grid_tracks = spec('motion')
        for obj in [built['grid'], *built['z']]:
            obj.animation_data.action = None
            lanes(obj, grid_tracks[obj.name])
        scene.frame_set(1)
        runpy.run_path(str(UNIT / 'flight.py'))['apply'](scene, self.control['arc_top'])
        return cam

    def verify(self, scene, directory):
        # Fail on unresolved objects or an imported old picture before exposing the printable map.
        assert len(scene.objects) == len(self.objs) == 1400
        arrow_tips.install(scene, 4, self.objs)
        assert len(scene.objects) == len(self.objs) == 1374
        assert not [i for i in bpy.data.images if i.packed_file]
        assert not any(o.is_missing or getattr(o.data, 'is_missing', False) for o in scene.objects)
        assert not [o for o in scene.objects if o.type == 'MESH' and o.name.startswith(
            ('Filament | ', 'Connection | ', 'Leader thread | ', 'Leader | '))]
        expected = read(ASSETS / 'entry.json')
        contact = []
        for f in [1, 46, 697, 1603, 1949, 1950, 1961, 1962]:
            scene.frame_set(f)
            if f == 1:
                assert (scene.objects['Hub | tray'].matrix_world.translation -
                        Vector(self.rig['seam']['tray'])).length < 1e-5
            if f == 697:
                pitch = math.degrees(math.asin(scene.camera.matrix_world.col[2].z))
                assert abs(pitch - self.control['camera_pitch']) < .0001
            if f in (46, 1603):
                actor, target = (('CRT | 0 · 7 • face','Ink | 0') if f == 46 else (GLYPH,'Ink | ?'))
                a, b = scene.objects[actor], scene.objects[target]
                error = (a.matrix_world.translation - b.matrix_world.translation).length
                contact.append(error)
                assert error < .0001 and a.hide_render and not b.hide_render, (f, error)
            if f in (1949, 1950):
                assert all(scene.objects[n].hide_render == (f == 1950) for n in self.rig['crt_shell'])
            if f >= 1961:
                for name, target in ((scene.camera.name,'camera'),('Hub | local','local')):
                    assert max(abs(x-y) for a,b in zip(scene.objects[name].matrix_world, expected[target])
                               for x,y in zip(a,b)) < 1e-5
        scene.frame_set(1)
        dst = self.out.with_name('B040.png')
        tmp = dst.with_name('B040.part.png')
        if self.reusable is None:
            capture(scene, tmp, self.control['shutter'])
            os.replace(tmp, dst)
        elif Path(self.reusable).resolve() != dst:
            shutil.copyfile(self.reusable, tmp)
            os.replace(tmp, dst)
        im = print04.bind(scene, dst)
        im.filepath = '//' + dst.name
        im.name = 'B040 | Current map'
        scene['unit4_exposure'] = im.name
        scene['B040 shutter frame'] = self.control['shutter']
        assert bytes(im.packed_file.data) == dst.read_bytes()
        return {'objects':len(self.objs), 'registration':contact,
                'exposure_sha256':hashlib.sha256(dst.read_bytes()).hexdigest()}


def generate(out_path, controls=None, exposure=None):
    out = Path(out_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    values = read(UNIT / 'controls.json')
    if controls:
        if set(controls) - set(values):
            raise ValueError(f'Unknown Unit 4 controls: {set(controls) - set(values)}')
        values.update(controls)
    for name in ('exit_start', 'exit_end', 'shutter'):
        if int(values[name]) != values[name]:
            raise ValueError(f'{name} requires an integral frame')
        values[name] = int(values[name])
    if not 1 <= values['shutter'] < 708:
        raise ValueError('B040 must be exposed before the print appears')
    layer = MapLayers(out, values, exposure)
    stages = {method:getattr(layer, method) for method in (
        'sets','assets','layout','animation','appearance','camera','verify')}
    scene = gen.generate(SPEC, stages=stages)
    scene['controls'] = json.dumps(values, sort_keys=True)
    bpy.context.preferences.filepaths.save_version = 0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=True) == {'FINISHED'}
    return scene
